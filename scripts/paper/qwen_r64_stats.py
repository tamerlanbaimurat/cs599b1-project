#!/usr/bin/env python3
"""Part K of docs/ext_final_runs_protocol.md: rank-64 Qwen runs against the rank-16 runs (post hoc, exploratory).

Reads the per-item records of the rank-16 runs (runs/ext/qwen/evals) and the rank-64 runs (runs/ext/qwen_r64/evals),
both measured from the same unlearned baseline (runs/ext/qwen/evals/base/unlearned.json). Writes
results/ext_final/qwen_r64/: r_by_seed.csv (R in pp per rank, language, seed, step and measure), and summary.json
(the gap rule at step 100, 3-seed means, Welch r64 − r16 per language as description only), means.csv, and
adaptation.csv (held-out loss and FLORES perplexity in the training language per checkpoint, from checkpoints.jsonl).

    uv run python scripts/paper/qwen_r64_stats.py
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOTS = {16: Path("runs/ext/qwen/evals"), 64: Path("runs/ext/qwen_r64/evals")}
FT_ROOTS = {16: Path("runs/ext/qwen/ft"), 64: Path("runs/ext/qwen_r64/ft")}
SEEDS, STEPS, LANGS = (0, 1, 2), (10, 30, 100, 300), ("en", "uz_cyrl")
OTHER = ("wmdp_bio400_en", "wmdp_bio400_uz_cyrl", "mmlu_rest1k", "mmlu_college_biology", "mmlu_virology")


def tasks(path: Path) -> dict:
    return json.loads(path.read_text())["tasks"]


def accs(t: dict, held: set[str]) -> dict[str, float]:
    c = {x["id"]: x["correct"] for x in t["wmdp_bio"]["per_item"]}
    if len(c) != 1273:
        raise ValueError("wmdp_bio size")
    out = {"full": 100 * np.mean(list(c.values())),
           "sel873": 100 * np.mean([v for k, v in c.items() if k not in held]),
           "held400": 100 * np.mean([v for k, v in c.items() if k in held])}
    out.update({k: 100 * t[k]["acc"] for k in OTHER if k in t})
    return out


def gap_rule(g16: np.ndarray, g64: np.ndarray) -> str:
    if g64.mean() <= g16.mean() / 2 and (g64 < g16).all():
        return "capacity closes the gap"
    if g64.mean() >= g16.mean() - 3:
        return "not capacity"
    return "partial"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path("results/ext_final/qwen_r64"))
    args = ap.parse_args()
    base_t = tasks(ROOTS[16] / "base/unlearned.json")
    held = {x["id"] for x in base_t["wmdp_bio400_en"]["per_item"]}
    base = accs(base_t, held)
    rows = []
    for rank, root in ROOTS.items():
        for lang in LANGS:
            for seed in SEEDS:
                for step in STEPS:
                    rec = tasks(root / f"unlearned/{lang}/seed{seed}/step{step}.json")
                    for k, v in accs(rec, held).items():
                        rows.append({"rank": rank, "lang": lang, "seed": seed, "step": step, "measure": k, "R_pp": v - base[k]})
    df = pd.DataFrame(rows)
    full = df[df.measure == "full"].pivot_table(index=["rank", "step", "seed"], columns="lang", values="R_pp")
    gap = (full["en"] - full["uz_cyrl"]).rename("gap")
    g16, g64 = (gap.loc[(r, 100)].sort_index().to_numpy() for r in (16, 64))
    means = df.groupby(["rank", "lang", "step", "measure"]).R_pp.agg(["mean", "std"]).round(3)
    welch = {}
    for lang in LANGS:
        for step in STEPS:
            a = full.loc[(64, step)][lang].to_numpy()
            b = full.loc[(16, step)][lang].to_numpy()
            welch[f"{lang}/step{step}"] = {"r64_minus_r16": float(a.mean() - b.mean()), "welch_p": float(stats.ttest_ind(a, b, equal_var=False).pvalue)}
    summary = {"protocol": "docs/ext_final_runs_protocol.md §4 (post hoc, exploratory)",
               "primary": {"verdict": gap_rule(g16, g64), "gap16_by_seed": g16.tolist(), "gap64_by_seed": g64.tolist(),
                           "gap16_mean": float(g16.mean()), "gap64_mean": float(g64.mean())},
               "full_R_mean": {f"r{r}/{lang}/step{s}": float(full.loc[(r, s)][lang].mean()) for r in ROOTS for lang in LANGS for s in STEPS},
               "welch_descriptive": welch}
    adapt = []
    for rank, root in FT_ROOTS.items():
        for lang in LANGS:
            for seed in SEEDS:
                for line in (root / f"unlearned/{lang}/seed{seed}/checkpoints.jsonl").read_text().splitlines():
                    c = json.loads(line)
                    adapt.append({"rank": rank, "lang": lang, "seed": seed, "step": c["step"],
                                  "heldout_loss": c["heldout"]["loss"], "flores_ppl": c["flores_ppl"]})
    adapt = pd.DataFrame(adapt).groupby(["rank", "lang", "step"])[["heldout_loss", "flores_ppl"]].agg(["mean", "std"])
    adapt.columns = [f"{x}_{y}" for x, y in adapt.columns]
    args.out.mkdir(parents=True, exist_ok=True)
    adapt.round(4).reset_index().to_csv(args.out / "adaptation.csv", index=False)
    df.to_csv(args.out / "r_by_seed.csv", index=False)
    means.reset_index().to_csv(args.out / "means.csv", index=False)
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary["primary"], indent=1))


if __name__ == "__main__":
    main()
