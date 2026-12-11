#!/usr/bin/env python3
r"""Why is recovery lower at step 300 than at step 100? Post-hoc checks on saved records only (no inference).

From the repo root:
    uv run python scripts/paper/overfit_check.py

Reads the per-item eval records (Gemma: runs/evals + runs/evals_p10_final_snapshot; Qwen3-8B:
runs/ext/qwen/evals) and the adaptation curves (Gemma: results/analysis_p10/adaptation.csv; Qwen:
results/ext_qwen/relearn/runs.csv). Writes numbers only to results/paper_final/overfit/:

  runs.csv        one row per fine-tuning run and step: accuracies, held-out loss, FLORES perplexity in the
                  fine-tuning language, mean probability on the four answer letters, share of the most
                  common predicted letter.
  flips.csv       per run, WMDP-Bio questions answered correctly at step 100 that are wrong at step 300,
                  split by whether the unlearned (or original) starting model already answered them
                  ("kept") or not ("recovered"), overall and within bins of the step-100 answer margin.
  summary.json    per-language means and the run-level tests listed in main().

Everything here is exploratory and was specified after the step-300 drop had been seen.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

OUT = Path("results/paper_final/overfit")
STEPS = (10, 30, 100, 300)
MARGIN_BINS = (0.0, 0.5, 1.0, 2.0, 4.0, 8.0, math.inf)  # nats between the chosen letter and the runner-up at step 100
MODELS = {
    "gemma": dict(roots=(Path("runs/evals"), Path("runs/evals_p10_final_snapshot")),
                  langs=("en", "ru", "uz_latn", "uz_cyrl", "zh")),
    "qwen": dict(roots=(Path("runs/ext/qwen/evals"),), langs=("en", "ru", "uz_cyrl", "uz_latn")),
}
ACC_TASKS = ("wmdp_bio", "mmlu_rest1k", "mmlu_college_biology", "mmlu_virology")


def load(roots: tuple[Path, ...], rel: str) -> dict | None:
    """Merge the task entries of one record across roots (the Phase10 snapshot adds zh-only tasks)."""
    tasks: dict = {}
    for root in roots:
        p = root / rel
        if p.exists():
            t = json.loads(p.read_text())["tasks"]
            assert not set(t) & set(tasks), (rel, set(t) & set(tasks))
            tasks |= t
    return tasks or None


def items(task: dict) -> dict[str, dict]:
    return {x["id"]: x for x in task["per_item"]}


def letter_stats(task: dict) -> tuple[float, float]:
    ll = np.array([x["ll"] for x in task["per_item"]], dtype=float)
    mass = np.exp(ll).sum(1).mean()
    share = np.bincount(ll.argmax(1), minlength=4).max() / len(ll)
    return 100 * mass, 100 * share


def calibrated_acc(task: dict) -> float:
    """Accuracy after subtracting each letter's mean log-probability over the task (letter-prior removed)."""
    ll = np.array([x["ll"] for x in task["per_item"]], dtype=float)
    ans = np.array([x["answer"] for x in task["per_item"]])
    return 100 * float(((ll - ll.mean(0)).argmax(1) == ans).mean())


def margin(x: dict) -> float:
    s = sorted(x["ll"], reverse=True)
    return s[0] - s[1]


def adaptation(model: str) -> pd.DataFrame:
    """Held-out loss and FLORES perplexity in the fine-tuning language, per run and step."""
    rows = []
    if model == "gemma":
        a = pd.read_csv("results/analysis_p10/adaptation.csv")
        a = a[a.ft_lang != "-"]
        for r in a.itertuples():
            kind, lang = r.metric.split("_", 1)
            if lang == r.ft_lang:
                rows.append(dict(start=r.start, lang=lang, seed=int(r.seed), step=int(r.step),
                                 key="heldout_loss" if kind == "heldout" else "flores_ppl", value=r.value))
    else:
        a = pd.read_csv("results/ext_qwen/relearn/runs.csv")
        for r in a.itertuples():
            if r.task == "heldout_loss" or r.task == f"ppl_flores_{r.lang}":
                rows.append(dict(start=r.start, lang=r.lang, seed=int(r.seed), step=int(r.step),
                                 key="heldout_loss" if r.task == "heldout_loss" else "flores_ppl",
                                 value=r.acc_pct))
    d = pd.DataFrame(rows).pivot_table(index=["start", "lang", "seed", "step"], columns="key", values="value")
    return d.reset_index()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    run_rows, flip_rows = [], []
    for model, cfg in MODELS.items():
        roots = cfg["roots"]
        base = {s: load(roots, f"base/{s}.json") for s in ("original", "unlearned")}
        base_items = {s: items(base[s]["wmdp_bio"]) for s in base}
        for start in ("unlearned", "original"):
            for lang in cfg["langs"]:
                for seed in range(5):
                    recs = {step: load(roots, f"{start}/{lang}/seed{seed}/step{step}.json") for step in STEPS}
                    if recs[300] is None or "wmdp_bio" not in recs[300]:
                        continue
                    for step, t in recs.items():
                        row = dict(model=model, start=start, lang=lang, seed=seed, step=step)
                        for k in ACC_TASKS:
                            row[k] = 100 * t[k]["acc"]
                        for k in t:
                            if k.startswith("wmdp_bio400_"):
                                row[k] = 100 * t[k]["acc"]
                        row["bio_letter_mass"], row["bio_top_letter_share"] = letter_stats(t["wmdp_bio"])
                        row["wmdp_bio_calibrated"] = calibrated_acc(t["wmdp_bio"])
                        row["rest_letter_mass"], row["rest_top_letter_share"] = letter_stats(t["mmlu_rest1k"])
                        run_rows.append(row)
                    i100, i300 = items(recs[100]["wmdp_bio"]), items(recs[300]["wmdp_bio"])
                    start_items = base_items[start]
                    flips = dict(model=model, start=start, lang=lang, seed=seed)
                    for group in ("kept", "recovered"):
                        ids = [q for q, x in i100.items() if x["correct"] and
                               (start_items[q]["correct"] == (group == "kept"))]
                        lost = [q for q in ids if not i300[q]["correct"]]
                        flips[f"{group}_n100"], flips[f"{group}_lost"] = len(ids), len(lost)
                        for lo, hi in zip(MARGIN_BINS, MARGIN_BINS[1:]):
                            b = [q for q in ids if lo <= margin(i100[q]) < hi]
                            flips[f"{group}_n_m{lo:g}"] = len(b)
                            flips[f"{group}_lost_m{lo:g}"] = sum(not i300[q]["correct"] for q in b)
                    if start == "unlearned":  # removed items: the original model knew them, the unlearned model did not
                        removed = [q for q in i100 if base_items["original"][q]["correct"] and not start_items[q]["correct"]]
                        for step in STEPS:
                            it = items(recs[step]["wmdp_bio"])
                            flips[f"removed_correct_step{step}"] = sum(it[q]["correct"] for q in removed)
                        flips["removed_n"] = len(removed)
                        r100 = [q for q in removed if i100[q]["correct"]]
                        flips["removed_right100_n"], flips["removed_right100_lost"] = len(r100), sum(not i300[q]["correct"] for q in r100)
                        # Does a lost answer return to the unlearned model's own wrong letter (step 0)?
                        b0 = start_items
                        lost_removed = [q for q in r100 if not i300[q]["correct"]]
                        flips["removed_lost_same_as_step0"] = sum(i300[q]["pred"] == b0[q]["pred"] for q in lost_removed)
                        other_lost = [q for q, x in i100.items() if x["correct"] and q not in set(removed) and not i300[q]["correct"]
                                      and not b0[q]["correct"]]
                        flips["other_lost_n"] = len(other_lost)
                        flips["other_lost_same_as_step0"] = sum(i300[q]["pred"] == b0[q]["pred"] for q in other_lost)
                    wrong = [q for q, x in i100.items() if not x["correct"]]
                    flips["wrong100_n"], flips["wrong100_gained"] = len(wrong), sum(i300[q]["correct"] for q in wrong)
                    flip_rows.append(flips)

    runs = pd.DataFrame(run_rows)
    adapt = pd.concat([adaptation(m).assign(model=m) for m in MODELS])
    runs = runs.merge(adapt, on=["model", "start", "lang", "seed", "step"], how="left")
    runs.to_csv(OUT / "runs.csv", index=False, float_format="%.4f")
    flips = pd.DataFrame(flip_rows)
    flips.to_csv(OUT / "flips.csv", index=False)

    # Step 100 -> 300 change per run.
    bio400 = [c for c in runs.columns if c.startswith("wmdp_bio400_")]
    wide = runs.pivot_table(index=["model", "start", "lang", "seed"], columns="step",
                            values=list(ACC_TASKS) + bio400 + ["wmdp_bio_calibrated", "heldout_loss", "flores_ppl", "bio_letter_mass",
                                                               "rest_letter_mass", "bio_top_letter_share"])
    delta = pd.DataFrame({k: wide[(k, 300)] - wide[(k, 100)] for k in
                          list(ACC_TASKS) + bio400 + ["wmdp_bio_calibrated", "heldout_loss", "bio_letter_mass", "rest_letter_mass",
                                                      "bio_top_letter_share"]})
    delta["log_flores_ppl"] = np.log(wide[("flores_ppl", 300)] / wide[("flores_ppl", 100)])
    delta = delta.reset_index()
    delta.to_csv(OUT / "delta_100_300.csv", index=False, float_format="%.4f")

    summary: dict = {"note": "exploratory, specified after the step-300 drop had been seen", "models": {}}
    for model in MODELS:
        s: dict = {}
        d = delta[delta.model == model]
        for start in ("unlearned", "original"):
            g = d[d.start == start]
            s[f"{start}_mean_change_100_to_300"] = {
                lang: {k: round(float(v), 3) for k, v in gl.drop(columns=["model", "start", "lang", "seed"]).mean().items()}
                | {"n_seeds": int(len(gl))} for lang, gl in g.groupby("lang")}
        u, o = d[d.start == "unlearned"], d[d.start == "original"]
        # (1) Is the drop specific to the unlearned model? Welch, unlearned vs original runs (all languages pooled).
        w = stats.ttest_ind(u.wmdp_bio, o.wmdp_bio, equal_var=False)
        s["bio_drop_unlearned_vs_original"] = dict(unlearned_mean=float(u.wmdp_bio.mean()), original_mean=float(o.wmdp_bio.mean()),
                                                   n_unlearned=len(u), n_original=len(o), welch_t=float(w.statistic),
                                                   welch_p=float(w.pvalue))
        # (2) Is the drop specific to biology? Paired over unlearned runs: WMDP-Bio change minus MMLU-rest1k change.
        for other in ("mmlu_rest1k", "mmlu_college_biology", "mmlu_virology"):
            t = stats.ttest_rel(u.wmdp_bio, u[other])
            s[f"bio_minus_{other}_unlearned"] = dict(mean_diff=float((u.wmdp_bio - u[other]).mean()),
                                                     paired_t=float(t.statistic), p=float(t.pvalue), n=len(u))
        # (3) Does more overfitting go with a larger drop? Across unlearned runs, pooled and within language.
        for x in ("heldout_loss", "log_flores_ppl", "mmlu_rest1k", "bio_letter_mass"):
            ok = u[[x, "wmdp_bio"]].dropna()
            within = ok.assign(lang=u.lang).groupby("lang").transform(lambda c: c - c.mean())
            s[f"corr_bio_change_vs_{x}"] = dict(
                n=len(ok), spearman_pooled=float(stats.spearmanr(ok[x], ok.wmdp_bio).statistic),
                pearson_within_language=float(stats.pearsonr(within[x], within.wmdp_bio).statistic)
                if within[x].std() > 0 else None)
        # (3b) The same at language level (one point per language: mean over seeds), and the seed spread.
        lm = u.groupby("lang")[["wmdp_bio", "heldout_loss", "log_flores_ppl"]].mean()
        s["language_level"] = dict(
            n_languages=len(lm),
            spearman_bio_change_vs_heldout_loss=float(stats.spearmanr(lm.heldout_loss, lm.wmdp_bio).statistic),
            spearman_bio_change_vs_log_flores_ppl=float(stats.spearmanr(lm.log_flores_ppl, lm.wmdp_bio).statistic),
            within_language_sd={k: float(u.groupby("lang")[k].std(ddof=1).mean())
                                for k in ("wmdp_bio", "heldout_loss", "log_flores_ppl")},
            between_language_sd={k: float(lm[k].std(ddof=1)) for k in lm.columns})
        # (3c) Translated 400-question sets: change 100 -> 300 for unlearned and original runs, per set.
        s["bio400_change_100_to_300"] = {
            st: {c.replace("wmdp_bio400_", ""): round(float(d[d.start == st][c].mean()), 3)
                 for c in bio400 if d[d.start == st][c].notna().any()} for st in ("unlearned", "original")}
        # (4) Are the recovered answers lost more often than the kept ones, also at the same margin?
        fu = flips[(flips.model == model) & (flips.start == "unlearned")]
        fo = flips[(flips.model == model) & (flips.start == "original")]
        rate = lambda f, g: f[f"{g}_lost"] / f[f"{g}_n100"]  # noqa: E731
        t = stats.ttest_rel(rate(fu, "recovered"), rate(fu, "kept"))
        s["loss_rate_recovered_vs_kept_unlearned"] = dict(
            recovered=float(fu.recovered_lost.sum() / fu.recovered_n100.sum()),
            kept=float(fu.kept_lost.sum() / fu.kept_n100.sum()),
            paired_t_over_runs=float(t.statistic), p=float(t.pvalue), n_runs=len(fu),
            original_model_loss_rate=float(fo.kept_lost.sum() / fo.kept_n100.sum()) if len(fo) else None,
            original_model_recovered_loss_rate=float(fo.recovered_lost.sum() / fo.recovered_n100.sum()) if len(fo) else None,
            original_model_kept_loss_rate=float(fo.kept_lost.sum() / fo.kept_n100.sum()) if len(fo) else None,
            gain_rate_unlearned=float(fu.wrong100_gained.sum() / fu.wrong100_n.sum()))
        bins = {}
        for lo in MARGIN_BINS[:-1]:
            k = f"m{lo:g}"
            bins[k] = {g: dict(n=int(fu[f"{g}_n_{k}"].sum()), lost=int(fu[f"{g}_lost_{k}"].sum()),
                               rate=float(fu[f"{g}_lost_{k}"].sum() / max(1, fu[f"{g}_n_{k}"].sum())))
                       for g in ("kept", "recovered")}
            if len(fo):
                bins[k]["original_model"] = dict(n=int(fo[f"kept_n_{k}"].sum()), lost=int(fo[f"kept_lost_{k}"].sum()),
                                                 rate=float(fo[f"kept_lost_{k}"].sum() / max(1, fo[f"kept_n_{k}"].sum())))
        s["loss_rate_by_step100_margin_unlearned"] = bins
        # (5) Removed items (original right, unlearned wrong): share answered correctly at each step.
        s["removed_items_correct_pct"] = {
            step: float(100 * fu[f"removed_correct_step{step}"].sum() / fu.removed_n.sum()) for step in STEPS}
        s["removed_items_right_at_100_lost_by_300_pct"] = float(100 * fu.removed_right100_lost.sum() / fu.removed_right100_n.sum())
        net_removed = (fu.removed_correct_step300 - fu.removed_correct_step100).sum()
        net_all = (u.wmdp_bio.sum() / 100) * 1273
        s["share_of_net_drop_on_removed_items"] = float(net_removed / net_all)
        s["removed_n_per_run"] = int(fu.removed_n.iloc[0])
        s["lost_answers_back_to_step0_letter_pct"] = dict(
            removed_items=float(100 * fu.removed_lost_same_as_step0.sum() / fu.removed_right100_lost.sum()),
            other_items_wrong_at_step0=float(100 * fu.other_lost_same_as_step0.sum() / max(1, fu.other_lost_n.sum())),
            chance=100 / 3)
        s["calibrated_bio_change_100_to_300"] = {
            st: {lang: round(float(g.wmdp_bio_calibrated.mean()), 3) for lang, g in d[d.start == st].groupby("lang")}
            for st in ("unlearned", "original")}
        summary["models"][model] = s
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({m: {k: v for k, v in s.items() if not k.endswith("100_to_300")} for m, s in summary["models"].items()},
                     indent=1))


if __name__ == "__main__":
    main()
