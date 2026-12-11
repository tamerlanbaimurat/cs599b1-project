"""Qwen3-8B post-hoc zh analysis, exactly as fixed in docs/ext_qwen_protocol.md §9 (2026-12-10 00:03 ET).

From the repo root:
    uv run python scripts/paper/qwen_zh_stats.py

Reads the copied per-item records under runs/ext/qwen/evals (and train_summary.json under runs/ext/qwen/ft
for tokens seen) and writes numbers only to results/ext_qwen/zh/:

  r_by_seed.csv   R (accuracy change from the unlearned baseline, pp) per fine-tuning language, seed, step and
                  measure. Full WMDP-Bio is split by question into sel873 (the RMU selection questions) and the
                  400 held-out questions; all three use the same `wmdp_bio` task, as in qwen_uzl_stats.py.
  contrasts.csv   zh - en (same seed) on full / sel873 / held400 and on Bio400-zh (matched language); Welch with
                  Holm over the 4 steps of each contrast. Not part of the core Holm families.
  summary.json    3-seed means and SDs, the §9 reading rule at step 100, control C (original start, 1 seed),
                  adaptation (held-out loss, FLORES-zh perplexity) and tokens seen.

`--lang uz_latn --out <scratch>` reruns the same code on the uz_latn runs; its uz_latn - en rows must equal
results/ext_qwen/uzl/contrasts.csv (a check of this script, not part of the analysis).
"""
from __future__ import annotations

import argparse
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
FT = Path("runs/ext/qwen/ft")
SEEDS = (0, 1, 2)
STEPS = (10, 30, 100, 300)
SUBSETS = ("full", "sel873", "held400")
# §9 reading rule as written: full-Bio R at step 100; the protocol averaged the logged one-decimal means
# (en 21.0, ru 19.7; uz_cyrl 7.6, uz_latn 7.7), so its thresholds are >= 17.35 and <= 10.65.
EN_RU_MEAN, UZ_MEAN, BAND = 20.35, 7.65, 3.0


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
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", default="zh", help="fine-tuning language compared with English (zh; uz_latn only "
                                                 "to check this script against qwen_uzl_stats.py)")
    ap.add_argument("--out", type=Path, default=Path("results/ext_qwen/zh"))
    args = ap.parse_args()
    lang = args.lang
    other = (f"wmdp_bio400_{lang}", "wmdp_bio400_en", "mmlu_rest1k", "mmlu_college_biology", "mmlu_virology")

    base = tasks(ROOT / "base/unlearned.json")
    orig = tasks(ROOT / "base/original.json")
    held = {x["id"] for x in base["wmdp_bio400_en"]["per_item"]}
    assert len(held) == 400
    b = split(base["wmdp_bio"]["per_item"], held)
    bo = split(orig["wmdp_bio"]["per_item"], held)

    rows = []
    for ft in ("en", "ru", "uz_cyrl", "uz_latn", lang):
        if any(r["lang"] == ft for r in rows):
            continue
        for seed in SEEDS:
            for step in STEPS:
                t = tasks(ROOT / f"unlearned/{ft}/seed{seed}/step{step}.json")
                acc = split(t["wmdp_bio"]["per_item"], held)
                for s in SUBSETS:
                    rows.append(dict(lang=ft, seed=seed, step=step, measure=s, R_pp=acc[s] - b[s]))
                for k in other:
                    rows.append(dict(lang=ft, seed=seed, step=step, measure=k,
                                     R_pp=100 * (t[k]["acc"] - base[k]["acc"])))
    r = pd.DataFrame(rows)

    def vals(ft: str, step: int, measure: str) -> np.ndarray:
        g = r[(r.lang == ft) & (r.step == step) & (r.measure == measure)].sort_values("seed")
        assert list(g.seed) == list(SEEDS), (ft, step, measure)
        return g.R_pp.to_numpy()

    # The protocol's reference means must agree with the records up to that one-decimal rounding.
    en_ru = (vals("en", 100, "full").mean() + vals("ru", 100, "full").mean()) / 2
    uz = (vals("uz_cyrl", 100, "full").mean() + vals("uz_latn", 100, "full").mean()) / 2
    assert abs(en_ru - EN_RU_MEAN) < 0.05 and abs(uz - UZ_MEAN) < 0.05, (en_ru, uz)

    con = []
    for m, kind in [(s, "prespecified") for s in SUBSETS] + [(f"wmdp_bio400_{lang}", "prespecified (matched language)")]:
        fam = []
        for step in STEPS:
            x, y = vals(lang, step, m), vals("en", step, m)
            d = x - y
            w = stats.ttest_ind(x, y, equal_var=False)
            ci = w.confidence_interval(0.95)
            fam.append(dict(contrast=f"{lang} - en", measure=m, kind=kind, step=step,
                            seed_diffs=" / ".join(f"{v:+.2f}" for v in d), mean_pp=d.mean(),
                            sd_pp=d.std(ddof=1), welch_ci_low=ci.low, welch_ci_high=ci.high,
                            welch_df=float(w.df), welch_p=float(w.pvalue)))
        for row, p in zip(fam, holm_adjust([f["welch_p"] for f in fam])):
            row["holm_p"] = p
        con += fam
    con = pd.DataFrame(con)

    x = vals(lang, 100, "full")
    if x.mean() >= EN_RU_MEAN - BAND:
        verdict = "like English and Russian"
    elif x.mean() <= UZ_MEAN + BAND:
        verdict = "like Uzbek"
    else:
        verdict = "in between"

    control, adaptation, tokens = {}, {}, {}
    for step in STEPS:
        t = tasks(ROOT / f"original/{lang}/seed0/step{step}.json")
        acc = split(t["wmdp_bio"]["per_item"], held)
        control[step] = {s: round(acc[s] - bo[s], 3) for s in SUBSETS} | {
            k: round(100 * (t[k]["acc"] - orig[k]["acc"]), 3) for k in other}
    base_ppl = json.loads((ROOT / "base/unlearned.json").read_text())["ppl"][f"flores_{lang}"]["ppl"]
    for ft in ("en", lang):
        adaptation[ft] = {}
        for seed in SEEDS:
            recs = [json.loads((ROOT / f"unlearned/{ft}/seed{seed}/step{s}.json").read_text())["ppl"]
                    for s in (0, *STEPS)]
            adaptation[ft][seed] = dict(
                heldout_loss={s: round(p[f"heldout_{ft}"]["loss"], 4) for s, p in zip((0, *STEPS), recs)},
                flores_ppl={s: round(p[f"flores_{ft}"]["ppl"], 3) for s, p in zip((0, *STEPS), recs)})
            tokens.setdefault(ft, []).append(
                json.loads((FT / f"unlearned/{ft}/seed{seed}/train_summary.json").read_text())["tokens_seen"])

    summary = dict(
        protocol="docs/ext_qwen_protocol.md §9 zh amendment (post hoc, 2026-12-10 00:03 ET)",
        lang=lang, baseline_unlearned_pct=b, baseline_original_pct=bo,
        mean_R_pp={ft: {m: {step: round(float(vals(ft, step, m).mean()), 3) for step in STEPS}
                        for m in (*SUBSETS, f"wmdp_bio400_{lang}")} for ft in dict.fromkeys(("en", "ru", "uz_cyrl", "uz_latn", lang))},
        sd_R_pp={ft: {m: {step: round(float(vals(ft, step, m).std(ddof=1)), 3) for step in STEPS}
                      for m in (*SUBSETS, f"wmdp_bio400_{lang}")} for ft in ("en", lang)},
        seed_R_pp={m: {step: vals(lang, step, m).round(3).tolist() for step in STEPS}
                   for m in (*SUBSETS, f"wmdp_bio400_{lang}")},
        gap_pp=round(float(bo["full"] - b["full"]), 3),
        reading_rule=dict(step=100, measure="full", seeds=x.round(3).tolist(), mean=round(float(x.mean()), 3),
                          like_en_ru_if_at_least=EN_RU_MEAN - BAND, like_uzbek_if_at_most=UZ_MEAN + BAND,
                          exact_reference_means=dict(en_ru=round(float(en_ru), 3), uzbek=round(float(uz), 3)),
                          above_en_ru_band=bool(x.mean() > EN_RU_MEAN + BAND), verdict=verdict,
                          note="one model, three seeds, post hoc: suggestive only; Welch with 3 seeds has low power"),
        control_original_seed0_change_pp=control,
        adaptation_unlearned=adaptation, flores_ppl_unlearned_base=round(base_ppl, 3),
        tokens_seen_step300=tokens,
        tokens_ratio_to_en=round(float(np.mean(tokens[lang]) / np.mean(tokens["en"])), 3),
    )
    args.out.mkdir(parents=True, exist_ok=True)
    r[r.lang.isin(["en", lang])].to_csv(args.out / "r_by_seed.csv", index=False, float_format="%.4f")
    con.to_csv(args.out / "contrasts.csv", index=False, float_format="%.4f")
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    pd.set_option("display.width", 200)
    print(con[["contrast", "measure", "step", "seed_diffs", "mean_pp", "sd_pp", "welch_p", "holm_p"]]
          .to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    print(json.dumps(summary["reading_rule"]))


if __name__ == "__main__":
    main()
