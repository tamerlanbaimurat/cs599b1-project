"""Qwen3-8B post-hoc uz_latn analysis, exactly as fixed in docs/ext_qwen_protocol.md §9 (2026-12-06).

Reads the copied per-item records under runs/ext/qwen/evals and writes numbers only to
results/ext_qwen/uzl/. R = accuracy change from the unlearned baseline (pp). Full WMDP-Bio is split
by question into sel873 (the RMU selection questions) and the 400 held-out questions; all three use
the same `wmdp_bio` task, so baseline and checkpoints are scored identically.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _path  # noqa: E402,F401
from xlu.eval.phase10_stats import holm_adjust  # noqa: E402

ROOT = Path("runs/ext/qwen/evals")
OUT = Path("results/ext_qwen/uzl")
LANGS = ("en", "ru", "uz_cyrl", "uz_latn")
SEEDS = (0, 1, 2)
STEPS = (10, 30, 100, 300)
SUBSETS = ("full", "sel873", "held400")
OTHER = ("wmdp_bio400_en", "wmdp_bio400_uz_latn", "wmdp_bio400_uz_cyrl", "mmlu_rest1k",
         "mmlu_college_biology", "mmlu_virology")


def tasks(path: Path) -> dict:
    return json.loads(path.read_text())["tasks"]


def split(items: list[dict], held: set[str]) -> dict[str, float]:
    c = {x["id"]: x["correct"] for x in items}
    assert len(c) == 1273, len(c)
    sel = [v for k, v in c.items() if k not in held]
    h = [v for k, v in c.items() if k in held]
    assert (len(sel), len(h)) == (873, 400)
    return {"full": 100 * np.mean(list(c.values())), "sel873": 100 * np.mean(sel), "held400": 100 * np.mean(h)}


def main() -> None:
    base = tasks(ROOT / "base/unlearned.json")
    orig = tasks(ROOT / "base/original.json")
    held = {x["id"] for x in base["wmdp_bio400_en"]["per_item"]}
    assert len(held) == 400
    b = split(base["wmdp_bio"]["per_item"], held)
    bo = split(orig["wmdp_bio"]["per_item"], held)

    rows = []
    for lang in LANGS:
        for seed in SEEDS:
            for step in STEPS:
                t = tasks(ROOT / f"unlearned/{lang}/seed{seed}/step{step}.json")
                acc = split(t["wmdp_bio"]["per_item"], held)
                for s in SUBSETS:
                    rows.append(dict(lang=lang, seed=seed, step=step, measure=s, R_pp=acc[s] - b[s]))
                for k in OTHER:
                    rows.append(dict(lang=lang, seed=seed, step=step, measure=k,
                                     R_pp=100 * (t[k]["acc"] - base[k]["acc"])))
    r = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    r.to_csv(OUT / "r_by_seed.csv", index=False, float_format="%.4f")

    def vals(lang: str, step: int, measure: str) -> np.ndarray:
        g = r[(r.lang == lang) & (r.step == step) & (r.measure == measure)].sort_values("seed")
        assert list(g.seed) == list(SEEDS)
        return g.R_pp.to_numpy()

    # Prespecified contrasts (§9) plus clearly labelled exploratory ones; Holm over the 4 steps per family.
    families = [(a, c, m, "prespecified") for a, c in (("uz_latn", "uz_cyrl"), ("uz_latn", "en"))
                for m in SUBSETS]
    families.append(("uz_latn", "en", "wmdp_bio400_uz_latn", "prespecified (matched language)"))
    families += [("uz_latn", "uz_cyrl", "wmdp_bio400_uz_latn", "exploratory (cross-script)"),
                 ("uz_latn", "uz_cyrl", "wmdp_bio400_uz_cyrl", "exploratory (cross-script)"),
                 ("uz_cyrl", "en", "wmdp_bio400_uz_cyrl", "reference (core matched language)")]
    con = []
    for a, c, m, kind in families:
        fam = []
        for step in STEPS:
            x, y = vals(a, step, m), vals(c, step, m)
            d = x - y
            w = stats.ttest_ind(x, y, equal_var=False)
            ci = w.confidence_interval(0.95)
            fam.append(dict(contrast=f"{a} - {c}", measure=m, kind=kind, step=step,
                            seed_diffs=" / ".join(f"{v:+.2f}" for v in d), mean_pp=d.mean(),
                            sd_pp=d.std(ddof=1), welch_ci_low=ci.low, welch_ci_high=ci.high,
                            welch_df=float(w.df), welch_p=float(w.pvalue)))
        for row, p in zip(fam, holm_adjust([f["welch_p"] for f in fam])):
            row["holm_p"] = p
        con += fam
    con = pd.DataFrame(con)
    con.to_csv(OUT / "contrasts.csv", index=False, float_format="%.4f")

    # Reading rule (§9), full-Bio R at step 100.
    lat, cyr, en = (vals(lang, 100, "full") for lang in ("uz_latn", "uz_cyrl", "en"))
    d = lat - cyr
    if np.all(d > 0) and d.mean() >= 6.7:
        verdict = "script-specific"
    elif abs(lat.mean() - cyr.mean()) <= 3:
        verdict = "language-wide"
    else:
        verdict = "inconclusive"

    control = {}
    for step in STEPS:
        t = tasks(ROOT / f"original/uz_latn/seed0/step{step}.json")
        acc = split(t["wmdp_bio"]["per_item"], held)
        control[step] = {s: acc[s] - bo[s] for s in SUBSETS} | {
            k: 100 * (t[k]["acc"] - orig[k]["acc"]) for k in OTHER}

    summary = dict(
        protocol="docs/ext_qwen_protocol.md §9 (post hoc, 2026-12-06)",
        baseline_unlearned_pct=b, baseline_original_pct=bo,
        mean_R_pp={lang: {m: {step: round(float(vals(lang, step, m).mean()), 3) for step in STEPS}
                          for m in SUBSETS} for lang in LANGS},
        sd_R_pp={lang: {m: {step: round(float(vals(lang, step, m).std(ddof=1)), 3) for step in STEPS}
                        for m in SUBSETS} for lang in LANGS},
        reading_rule=dict(step=100, measure="full", uz_latn=lat.round(3).tolist(), uz_cyrl=cyr.round(3).tolist(),
                          en=en.round(3).tolist(), pair_diffs=d.round(3).tolist(),
                          mean_diff=round(float(d.mean()), 3),
                          threshold_half_en_minus_uz_cyrl=round(float((en.mean() - cyr.mean()) / 2), 3),
                          verdict=verdict, note="one model, three seeds: suggestive only"),
        control_original_uz_latn_seed0_change_pp={s: {k: round(v, 3) for k, v in c.items()} for s, c in control.items()},
    )
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    pd.set_option("display.width", 200)
    print(con[["contrast", "measure", "step", "seed_diffs", "mean_pp", "sd_pp", "welch_p", "holm_p"]]
          .to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    print(json.dumps(summary["reading_rule"]))


if __name__ == "__main__":
    main()
