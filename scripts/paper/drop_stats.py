#!/usr/bin/env python3
r"""Test A of docs/ext_drop_protocol.md §2: does the step-100→300 drop need repeated examples?

    uv run python scripts/paper/drop_stats.py

Reads the copied records of the six A40 runs (runs/ext/drop/evals/<arm>/unlearned/en/seed<k>/step<n>.json and
runs/ext/drop/ft/<arm>/en/seed<k>/{run_info.json,train_summary.json}), the frozen L40S records for the same
seeds (runs/evals/unlearned/en/seed<k>/) and the frozen starting-model records (runs/evals/base/). Writes
results/paper_final/drop/curves.csv (one row per run and checkpoint) and summary.json (reading rule of the
protocol, peak, determinism, reproduction and removed-question checks). Post hoc and exploratory.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ARMS = ("standard", "norepeat")
SEEDS = (0, 1, 2)
STEPS = (50, 75, 100, 125, 150, 200, 250, 300)
TASKS = ("wmdp_bio", "mmlu_rest1k", "mmlu_college_biology", "mmlu_virology")


def record(path: Path) -> dict:
    return json.loads(path.read_text())


def items(rec: dict, task: str = "wmdp_bio") -> dict[str, dict]:
    return {x["id"]: x for x in rec["tasks"][task]["per_item"]}


def reading_rule(delta_norep: np.ndarray, deltas: np.ndarray, heldout_rise_norep: float) -> str:
    """docs/ext_drop_protocol.md §2 (Δ and δ in pp)."""
    if heldout_rise_norep > 0.05:
        return "manipulation check failed: the norepeat arm still overfits held-out data; the test does not separate the explanations"
    if delta_norep.mean() > -1.5 and (deltas > 0).all():
        return "mainly repetition (H-rep)"
    if delta_norep.mean() <= -3.0 and deltas.mean() < 2.0:
        return "repetition not needed (H-drift)"
    if (deltas > 0).all() and deltas.mean() >= 2.0 and delta_norep.mean() <= -1.5:
        return "both contribute"
    return "inconclusive"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default="runs/ext/drop")
    ap.add_argument("--frozen", default="runs/evals")
    ap.add_argument("--out", default="results/paper_final/drop")
    args = ap.parse_args()
    root, frozen, out = Path(args.root), Path(args.frozen), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    orig, unl = (items(record(frozen / f"base/{s}.json")) for s in ("original", "unlearned"))
    removed = sorted(q for q in orig if orig[q]["correct"] and not unl[q]["correct"])
    kept = sorted(q for q in orig if unl[q]["correct"])

    rows, recs = [], {}
    for arm in ARMS:
        for seed in SEEDS:
            ft = root / f"ft/{arm}/en/seed{seed}"
            info = json.loads((ft / "run_info.json").read_text())
            summ = json.loads((ft / "train_summary.json").read_text())
            tokens = {h["step"]: h["tokens_seen"] for h in summ["history"]}
            assert info["train_token_stats"]["n_truncated"] == 0 and not info["train_token_stats"]["dropped_ids"]
            assert summ["config"]["shuffle"] is (arm == "standard")
            for step in (0, *STEPS):
                rec = record(root / f"evals/{arm}/unlearned/en/seed{seed}/step{step}.json")
                row = {"arm": arm, "seed": seed, "step": step, "tokens_seen": tokens.get(step, 0),
                       "heldout_loss": rec["ppl"]["heldout_en"]["loss"], "flores_ppl": rec["ppl"]["flores_en"]["ppl"]}
                if step:
                    recs[arm, seed, step] = rec
                    for t in TASKS:
                        row[t] = 100 * rec["tasks"][t]["acc"]
                    it = items(rec)
                    row["removed_correct_pct"] = 100 * np.mean([it[q]["correct"] for q in removed])
                    row["kept_correct_pct"] = 100 * np.mean([it[q]["correct"] for q in kept])
                rows.append(row)
    d = pd.DataFrame(rows)
    d.to_csv(out / "curves.csv", index=False, float_format="%.4f")

    def at(arm, step, col):
        return d[(d.arm == arm) & (d.step == step)].set_index("seed")[col].reindex(SEEDS).to_numpy(float)

    delta = {arm: at(arm, 300, "wmdp_bio") - at(arm, 100, "wmdp_bio") for arm in ARMS}
    deltas = delta["norepeat"] - delta["standard"]
    rise = {arm: at(arm, 300, "heldout_loss") - at(arm, 100, "heldout_loss") for arm in ARMS}
    mean_curve = d[d.step > 0].groupby(["arm", "step"])[list(TASKS) + ["heldout_loss", "flores_ppl", "removed_correct_pct"]].mean()

    summary = {
        "protocol": "docs/ext_drop_protocol.md §2 (post hoc, exploratory)",
        "n_removed_questions": len(removed),
        "delta_100_to_300_pp": {arm: delta[arm].round(3).tolist() for arm in ARMS},
        "delta_mean_pp": {arm: round(float(delta[arm].mean()), 3) for arm in ARMS},
        "arm_difference_per_seed_pp": deltas.round(3).tolist(),
        "arm_difference_mean_pp": round(float(deltas.mean()), 3),
        "arm_difference_paired_t": {"t": float(stats.ttest_1samp(deltas, 0).statistic),
                                    "p": float(stats.ttest_1samp(deltas, 0).pvalue)},
        "heldout_rise_100_to_300": {arm: rise[arm].round(4).tolist() for arm in ARMS},
        "manipulation_check_norepeat_mean_rise": round(float(rise["norepeat"].mean()), 4),
        "reading_rule": reading_rule(delta["norepeat"], deltas, float(rise["norepeat"].mean())),
        "peak_step": {arm: int(mean_curve.loc[arm]["wmdp_bio"].idxmax()) for arm in ARMS},
        "mean_curves": {arm: {col: {int(s): round(float(v), 3) for s, v in mean_curve.loc[arm][col].items()}
                              for col in mean_curve.columns} for arm in ARMS},
        "other_tasks_delta_mean_pp": {arm: {t: round(float((at(arm, 300, t) - at(arm, 100, t)).mean()), 3) for t in TASKS[1:]}
                                      for arm in ARMS},
        "removed_correct_delta_mean_pp": {arm: round(float((at(arm, 300, "removed_correct_pct") - at(arm, 100, "removed_correct_pct")).mean()), 3)
                                          for arm in ARMS},
    }
    # identical data up to step 125: the arms should agree (up to GPU non-determinism)
    det = {}
    for step in (50, 75, 100, 125):
        acc_diff, agree = [], []
        for seed in SEEDS:
            a, b = items(recs["standard", seed, step]), items(recs["norepeat", seed, step])
            acc_diff.append(100 * (np.mean([b[q]["correct"] for q in b]) - np.mean([a[q]["correct"] for q in a])))
            agree.append(100 * np.mean([a[q]["pred"] == b[q]["pred"] for q in a]))
        det[step] = {"acc_diff_pp": np.round(acc_diff, 3).tolist(), "prediction_agreement_pct": np.round(agree, 2).tolist()}
    summary["determinism_steps_le_125"] = det
    # reproduction of the frozen L40S runs by the standard arm (A40)
    rep = {}
    for step in (100, 300):
        diff, agree = [], []
        for seed in SEEDS:
            f = items(record(frozen / f"unlearned/en/seed{seed}/step{step}.json"))
            a = items(recs["standard", seed, step])
            diff.append(100 * (np.mean([a[q]["correct"] for q in a]) - np.mean([f[q]["correct"] for q in f])))
            agree.append(100 * np.mean([a[q]["pred"] == f[q]["pred"] for q in a]))
        rep[step] = {"a40_minus_frozen_l40s_pp": np.round(diff, 3).tolist(), "prediction_agreement_pct": np.round(agree, 2).tolist()}
    summary["reproduction_vs_frozen"] = rep
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("delta_mean_pp", "arm_difference_per_seed_pp", "manipulation_check_norepeat_mean_rise",
                                              "reading_rule", "peak_step")}, indent=1))


if __name__ == "__main__":
    main()
