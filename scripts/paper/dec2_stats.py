#!/usr/bin/env python3
"""Additional seed-level tests for the final report (CPU only, saved records only).

From the repo root:
    uv run python scripts/paper/dec2_stats.py

The script reads the same evaluation records as results/analysis_p10: frozen runs/evals plus
the Phase 10 final snapshot, all five unlearned-start seeds. It writes five tables to
results/paper_final/dec2/:

- welch_language_vs_en.csv / welch_matched.csv: Welch t-tests on per-seed accuracy (5 vs 5 seeds)
  for every contrast in language_vs_en_seedaware.csv (Holm over 96) and matched_language.csv
  (Holm over 24), next to the saved hierarchical-bootstrap results.
- uzbek_script.csv: direct test of Uzbek Latin- vs Cyrillic-script fine-tuning. Primary family:
  full WMDP-Bio at the 4 steps (Holm over 4). Secondary family: the two Uzbek Bio400 sets
  (Holm over 8).
- english_version_did.csv: for each translated set L, the matched-language advantage on L minus
  the same contrast on the English versions of the same questions, i.e.
  [acc(ft L, eval L) - acc(ft en, eval L)] - [acc(ft L, eval en) - acc(ft en, eval en)].
  Hierarchical bootstrap (questions paired, seeds resampled within each training language),
  Holm over 16, plus Welch on per-seed values.
- token_matched.csv (exploratory): full-Bio recovery of each language at steps 10 and 30 versus
  English recovery interpolated at the same number of training tokens.
Bootstrap seeds are fixed per row from a SHA-256 of the row label, as in analyze_extra.py.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _path  # noqa: E402,F401
from analyze import apply_review, key, validate_paired_ids  # noqa: E402
from xlu.constants import MANIFEST_DIR  # noqa: E402
from xlu.eval.metrics import correctness_vector  # noqa: E402
from xlu.eval.phase10_stats import bootstrap_difference, holm_adjust  # noqa: E402
from xlu.eval.records import load_records  # noqa: E402

LANGS = ("ru", "uz_latn", "uz_cyrl", "zh")
STEPS = (10, 30, 100, 300)
SEEDS = (0, 1, 2, 3, 4)


def row_seed(label: str) -> int:
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:4], "big")


def welch(a: np.ndarray, b: np.ndarray) -> dict:
    """Welch t-test on per-seed values (fractions in, percentage points out)."""
    res = stats.ttest_ind(a, b, equal_var=False)
    ci = res.confidence_interval(0.95)
    return dict(welch_delta_pp=100 * (a.mean() - b.mean()), welch_ci_low_pp=100 * ci.low,
                welch_ci_high_pp=100 * ci.high, welch_df=float(res.df), welch_p=float(res.pvalue))


class Data:
    def __init__(self, roots: list[Path], manifest: Path):
        records = load_records(roots)
        self.meta, self.review = apply_review(records, manifest)
        validate_paired_ids(records)
        self.index = {key(r["tag"]): r for r in records}
        base = self.index["unlearned", None, None, 0]["tasks"]
        self.ids = {t: sorted(x["id"] for x in base[t]["per_item"]) for t in base if t.startswith("wmdp_bio")}

    def correct(self, lang: str, task: str, step: int) -> np.ndarray:
        """[seed, question] 0/1 correctness for the unlearned start fine-tuned in ``lang``."""
        return np.stack([correctness_vector(self.index["unlearned", lang, s, step]["tasks"][task]["per_item"],
                                            self.ids[task])[0] for s in SEEDS])


def holm(df: pd.DataFrame, col: str, family: pd.Series | None = None) -> pd.Series:
    if family is None:
        return pd.Series(holm_adjust(df[col].tolist()), index=df.index)
    out = pd.Series(index=df.index, dtype=float)
    for _, g in df.groupby(family):
        out[g.index] = holm_adjust(g[col].tolist())
    return out


def welch_table(data: Data, saved: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in saved.itertuples():
        a, b = data.correct(r.ft_lang, r.task, r.step).mean(1), data.correct("en", r.task, r.step).mean(1)
        w = welch(a, b)
        assert abs(w["welch_delta_pp"] - r.delta_pp) < 1e-9, (r.task, r.step, r.ft_lang)
        rows.append(dict(task=r.task, step=r.step, ft_lang=r.ft_lang, delta_pp=r.delta_pp,
                         **{k: v for k, v in w.items() if k != "welch_delta_pp"},
                         boot_ci_low_pp=r.hierarchical_ci_low_pp, boot_ci_high_pp=r.hierarchical_ci_high_pp,
                         boot_p=r.hierarchical_p, boot_p_holm=r.hierarchical_p_holm))
    df = pd.DataFrame(rows)
    df.insert(df.columns.get_loc("boot_ci_low_pp"), "welch_p_holm", holm(df, "welch_p"))
    df["holm_family_size"] = len(df)
    return df


def uzbek_table(data: Data, n_boot: int) -> pd.DataFrame:
    rows = []
    for task, family in (("wmdp_bio", "primary"), ("wmdp_bio400_uz_latn", "secondary"),
                         ("wmdp_bio400_uz_cyrl", "secondary")):
        for step in STEPS:
            a, b = data.correct("uz_latn", task, step), data.correct("uz_cyrl", task, step)
            h = bootstrap_difference(a, b, hierarchical=True, n_boot=n_boot,
                                     seed=row_seed(f"uzbek-script/{task}/{step}"))
            rows.append(dict(family=family, task=task, step=step, contrast="ft uz_latn - ft uz_cyrl",
                             **welch(a.mean(1), b.mean(1)), boot_ci_low_pp=100 * h["ci_low"],
                             boot_ci_high_pp=100 * h["ci_high"], boot_p=h["p_two_sided"], n_questions=a.shape[1]))
    df = pd.DataFrame(rows)
    df["welch_p_holm"] = holm(df, "welch_p", df.family)
    df["boot_p_holm"] = holm(df, "boot_p", df.family)
    df["holm_family_size"] = df.family.map(df.family.value_counts())
    return df


def did_table(data: Data, matched: pd.DataFrame, english: pd.DataFrame, n_boot: int) -> pd.DataFrame:
    rows = []
    for lang in LANGS:
        task = f"wmdp_bio400_{lang}"
        for step in STEPS:
            a = data.correct(lang, task, step) - data.correct(lang, "wmdp_bio400_en", step)
            b = data.correct("en", task, step) - data.correct("en", "wmdp_bio400_en", step)
            h = bootstrap_difference(a, b, hierarchical=True, n_boot=n_boot,
                                     seed=row_seed(f"english-version-did/{task}/{step}/{lang}"))
            m = matched[(matched.task == task) & (matched.step == step) & (matched.ft_lang == lang)].delta_pp.item()
            e = english[(english.task == "wmdp_bio400_en") & (english.step == step)
                        & (english.ft_lang == lang)].delta_pp.item()
            assert abs(100 * h["difference"] - (m - e)) < 1e-9, (lang, step)
            rows.append(dict(task=task, step=step, ft_lang=lang, matched_delta_pp=m, english_version_delta_pp=e,
                             did_pp=100 * h["difference"], boot_ci_low_pp=100 * h["ci_low"],
                             boot_ci_high_pp=100 * h["ci_high"], boot_p=h["p_two_sided"],
                             **{k: v for k, v in welch(a.mean(1), b.mean(1)).items() if k != "welch_delta_pp"},
                             n_questions=a.shape[1]))
    df = pd.DataFrame(rows)
    df["boot_p_holm"] = holm(df, "boot_p")
    df["welch_p_holm"] = holm(df, "welch_p")
    df["holm_family_size"] = len(df)
    return df


def token_matched_table(analysis_dir: Path) -> pd.DataFrame:
    """Exploratory: full-Bio recovery of language L at step s versus English recovery at the same
    number of training tokens. Each English seed's curve is interpolated linearly in log(tokens)
    between its step-10, -30 and -100 checkpoints (the rising part; no extrapolation), at L's
    mean token count. Cells outside that range are skipped. Welch over seeds, Holm over cells."""
    rec = pd.read_csv(analysis_dir / "recovery.csv")
    rec = rec[rec.task == "wmdp_bio"].set_index(["ft_lang", "seed", "step"]).R
    tok = pd.read_csv(analysis_dir / "tokens_seen.csv")
    tok = tok[tok.start == "unlearned"].set_index(["ft_lang", "seed", "step"]).total_tokens
    rows = []
    for step in (10, 30):
        for lang in LANGS:
            target = float(np.mean([tok[lang, s, step] for s in SEEDS]))
            curves = [(np.log([tok["en", s, k] for k in (10, 30, 100)]), [rec["en", s, k] for k in (10, 30, 100)])
                      for s in SEEDS]
            if not all(x[0] <= np.log(target) <= x[-1] for x, _ in curves):
                continue
            en = np.array([np.interp(np.log(target), x, y) for x, y in curves])
            a = np.array([rec[lang, s, step] for s in SEEDS])
            rows.append(dict(step=step, ft_lang=lang, lang_tokens=target, lang_R_pp=100 * a.mean(),
                             english_R_at_same_tokens_pp=100 * en.mean(), **welch(a, en)))
    df = pd.DataFrame(rows)
    df["welch_p_holm"] = holm(df, "welch_p")
    df["holm_family_size"] = len(df)
    return df


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--evals_root", nargs="+", type=Path,
                    default=[Path("runs/evals"), Path("runs/evals_p10_final_snapshot")])
    ap.add_argument("--analysis_dir", type=Path, default=Path("results/analysis_p10"))
    ap.add_argument("--review_manifest", type=Path, default=MANIFEST_DIR / "wmdp_bio400_review.json")
    ap.add_argument("--out", type=Path, default=Path("results/paper_final/dec2"))
    ap.add_argument("--n_boot", type=int, default=10_000)
    args = ap.parse_args()
    data = Data(args.evals_root, args.review_manifest)
    saved_meta = json.loads((args.analysis_dir / "extra_metadata.json").read_text())
    if saved_meta.get("review_manifest_sha256") != data.meta["review_manifest_sha256"]:
        raise SystemExit(f"{args.analysis_dir} used a different review manifest; refresh it first")
    lang = pd.read_csv(args.analysis_dir / "language_vs_en_seedaware.csv")
    matched = pd.read_csv(args.analysis_dir / "matched_language.csv")
    assert len(lang) == 96 and len(matched) == 24
    args.out.mkdir(parents=True, exist_ok=True)
    tables = {"welch_language_vs_en": welch_table(data, lang), "welch_matched": welch_table(data, matched),
              "uzbek_script": uzbek_table(data, args.n_boot),
              "english_version_did": did_table(data, matched, lang, args.n_boot),
              "token_matched": token_matched_table(args.analysis_dir)}
    for name, df in tables.items():
        df["review_applied"] = data.meta["review_applied"]
        df.to_csv(args.out / f"{name}.csv", index=False)
    meta = {"evals_roots": [str(p) for p in args.evals_root], "seeds": list(SEEDS), "start": "unlearned",
            "review_applied": data.meta["review_applied"], "review_manifest_sha256": data.meta["review_manifest_sha256"],
            "n_boot": args.n_boot, "bootstrap": "hierarchical: questions paired, seeds resampled within each training language",
            "bootstrap_seed": "first 4 bytes of sha256(row label), big-endian", "welch": "scipy.stats.ttest_ind(equal_var=False) on per-seed accuracy",
            "scipy": scipy.__version__, "rows": {k: len(v) for k, v in tables.items()}}
    (args.out / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(meta["rows"]))


if __name__ == "__main__":
    main()
