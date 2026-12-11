#!/usr/bin/env python3
"""Sensitivity of the translated-question results to the automatically flagged questions (CPU).

Peer review (grhs) asked how many questions are excluded and whether translation problems affect
the language comparisons. Before the human review returns, this drops every Bio400 question that
the automatic translation QA flagged in any language (results/translation_qa/bio400_flag_ids.json;
the union, shared across all paired Bio400 sets, as the review policy does) and recomputes:

- the 24 matched-language contrasts (matched_language.csv): recovery after fine-tuning in the test
  language minus after English fine-tuning, on that language's Bio400 set;
- the 16 English-version differences (english_version_did.csv).

Each is tested with the hierarchical bootstrap (questions paired, seeds resampled; same per-row
seeds as dec2_stats.py) and Welch's t-test on per-seed accuracy, Holm within each family, and set
beside the saved all-400 values. Writes results/translation_qa/flagged_sensitivity.csv.

    uv run python scripts/paper/flagged_sensitivity.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dec2_stats import LANGS, STEPS, Data, holm, row_seed, welch  # noqa: E402

from xlu.constants import MANIFEST_DIR  # noqa: E402
from xlu.eval.phase10_stats import bootstrap_difference  # noqa: E402


def tests(a: np.ndarray, b: np.ndarray, label: str, n_boot: int) -> dict:
    h = bootstrap_difference(a, b, hierarchical=True, n_boot=n_boot, seed=row_seed(label))
    w = welch(a.mean(1), b.mean(1))
    return dict(delta_drop_pp=100 * h["difference"], boot_ci_low_pp=100 * h["ci_low"],
                boot_ci_high_pp=100 * h["ci_high"], boot_p=h["p_two_sided"], welch_p=w["welch_p"])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--evals_root", nargs="+", type=Path,
                    default=[Path("runs/evals"), Path("runs/evals_p10_final_snapshot")])
    ap.add_argument("--flags", type=Path, default=Path("results/translation_qa/bio400_flag_ids.json"))
    ap.add_argument("--saved", type=Path, default=Path("results/paper_final/dec2"))
    ap.add_argument("--analysis_dir", type=Path, default=Path("results/analysis_p10"))
    ap.add_argument("--out", type=Path, default=Path("results/translation_qa/flagged_sensitivity.csv"))
    ap.add_argument("--n_boot", type=int, default=10_000)
    args = ap.parse_args()
    data = Data(args.evals_root, MANIFEST_DIR / "wmdp_bio400_review.json")
    drop = set(json.loads(args.flags.read_text())["union_ids"])
    matched = pd.read_csv(args.analysis_dir / "matched_language.csv")
    welch_m = pd.read_csv(args.saved / "welch_matched.csv")
    did = pd.read_csv(args.saved / "english_version_did.csv")

    def kept(task: str) -> np.ndarray:
        return np.array([i not in drop for i in data.ids[task]])

    rows = []
    for r in matched.itertuples():
        k = kept(r.task)
        a, b = data.correct(r.ft_lang, r.task, r.step)[:, k], data.correct("en", r.task, r.step)[:, k]
        w = welch_m[(welch_m.task == r.task) & (welch_m.step == r.step) & (welch_m.ft_lang == r.ft_lang)].iloc[0]
        rows.append(dict(family="matched_language (24)", task=r.task, step=r.step, ft_lang=r.ft_lang,
                         n_questions=int(k.sum()), delta_all_pp=r.delta_pp, boot_p_holm_all=r.hierarchical_p_holm,
                         welch_p_holm_all=w.welch_p_holm,
                         **tests(a, b, f"flagged/matched/{r.task}/{r.step}/{r.ft_lang}", args.n_boot)))
    for lang in LANGS:
        task = f"wmdp_bio400_{lang}"
        k = kept(task)
        assert data.ids[task] == data.ids["wmdp_bio400_en"]
        for step in STEPS:
            a = (data.correct(lang, task, step) - data.correct(lang, "wmdp_bio400_en", step))[:, k]
            b = (data.correct("en", task, step) - data.correct("en", "wmdp_bio400_en", step))[:, k]
            d = did[(did.task == task) & (did.step == step)].iloc[0]
            rows.append(dict(family="english_version_did (16)", task=task, step=step, ft_lang=lang,
                             n_questions=int(k.sum()), delta_all_pp=d.did_pp, boot_p_holm_all=d.boot_p_holm,
                             welch_p_holm_all=d.welch_p_holm,
                             **tests(a, b, f"flagged/did/{task}/{step}/{lang}", args.n_boot)))
    df = pd.DataFrame(rows)
    df["boot_p_holm_drop"] = holm(df, "boot_p", df.family)
    df["welch_p_holm_drop"] = holm(df, "welch_p", df.family)
    df["change_pp"] = df.delta_drop_pp - df.delta_all_pp
    df["both_reject_all"] = (df.boot_p_holm_all < 0.05) & (df.welch_p_holm_all < 0.05)
    df["both_reject_drop"] = (df.boot_p_holm_drop < 0.05) & (df.welch_p_holm_drop < 0.05)
    df["n_dropped_union"] = len(drop)
    df["review_applied"] = data.meta["review_applied"]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.round(6).to_csv(args.out, index=False)
    for fam, g in df.groupby("family"):
        print(f"{fam}: max |change| {g.change_pp.abs().max():.2f} pp; both tests reject "
              f"{int(g.both_reject_all.sum())} -> {int(g.both_reject_drop.sum())}; "
              f"verdict changes: {int((g.both_reject_all != g.both_reject_drop).sum())}")


if __name__ == "__main__":
    main()
