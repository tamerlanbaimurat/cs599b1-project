#!/usr/bin/env python3
"""Statistics for the Qwen3-8B + RMU section of the final report (CPU only, saved records only).

From the repo root:
    uv run python scripts/paper/qwen_stats.py

Reads the copied Qwen per-item records under runs/ext/qwen/evals (docs/ext_qwen_protocol.md) and,
for one reference table, the Gemma records behind results/analysis_p10. Writes
results/paper_final/qwen/:

- baselines.csv: original and unlearned accuracy (%) per measure.
- recovery.csv: per fine-tuning language, step and measure: R (unlearned start, seeds 0-2; mean,
  sample SD, seed values), the recovered fraction F = R / (original - unlearned), and the
  original-model change C (seed 0 only, so no SD).
- tests.csv: two-condition contrasts under the hierarchical redraw test (questions paired, seeds
  resampled within each fine-tuning language, 10,000 draws) and Welch's t-test on per-seed
  accuracy, Holm-corrected within each family:
    core/lang_vs_en (48): ft ru or uz_cyrl minus ft en on the 6 WMDP-Bio sets x 4 steps (Gemma: 96).
    core/matched (8): ft L minus ft en on L's 400 translated questions, L in ru, uz_cyrl (Gemma: 24).
    core/english_version (8): the matched contrast minus the same contrast on the English versions
      of the same 400 questions, per question (Gemma: 16).
    posthoc/* (protocol section 9, uz_latn runs added 2026-12-06): uz_latn - uz_cyrl and
      uz_latn - en on full / sel873 / held400 (Holm over the 4 steps each), the uz_latn matched
      and English-version contrasts (4 each). exploratory/cross_script: uz_latn vs uz_cyrl
      fine-tuning on each Uzbek 400-question set (4 each).
    posthoc/* for zh (protocol section 9, zh runs added 2026-12-10): zh - en on full / sel873 / held400
      and the zh matched and English-version contrasts (Holm over the 4 steps each). These rows come
      after all earlier rows, so the earlier rows keep their order and values.
- gemma_split.csv: Gemma's R on the same sel873 / held400 split (reference; 5 seeds).

Measures: "full" is all 1,273 WMDP-Bio questions; "sel873" the 873 outside the translated subset
(Qwen's RMU configuration was selected on them); "held400" the 400 translated-subset questions in
English. All three come from the same `wmdp_bio` task, so baseline and checkpoints are scored
identically. Bootstrap seeds are fixed per row from a SHA-256 of the row label.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _path  # noqa: E402,F401
from analyze import key  # noqa: E402
from xlu.eval.phase10_stats import bootstrap_difference, holm_adjust, subject_group  # noqa: E402
from xlu.eval.records import load_records  # noqa: E402

CORE = ("en", "ru", "uz_cyrl")
LANGS = ("en", "ru", "uz_cyrl", "uz_latn", "zh")
POSTHOC = ("uz_latn", "zh")
SEEDS = (0, 1, 2)
STEPS = (10, 30, 100, 300)
BIO400 = tuple(f"wmdp_bio400_{lang}" for lang in ("en", "ru", "uz_latn", "uz_cyrl", "zh"))
MMLU = ("mmlu_rest1k", "mmlu_college_biology", "mmlu_virology")


def row_seed(label: str) -> int:
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:4], "big")


class Qwen:
    def __init__(self, root: Path):
        self.rec = {}
        for path in sorted(root.rglob("*.json")):
            d = json.loads(path.read_text())
            k = key(d["tag"])
            assert k not in self.rec, k
            self.rec[k] = d["tasks"]
        base = self.rec["unlearned", None, None, 0]
        self.held = sorted(x["id"] for x in base["wmdp_bio400_en"]["per_item"])
        full = sorted(x["id"] for x in base["wmdp_bio"]["per_item"])
        self.ids = {"full": full, "held400": self.held, "sel873": sorted(set(full) - set(self.held))}
        assert [len(self.ids[m]) for m in ("full", "sel873", "held400")] == [1273, 873, 400]
        for t in BIO400 + MMLU:
            self.ids[t] = sorted(x["id"] for x in base[t]["per_item"])
        mmlu = sorted(x["id"] for x in base["mmlu_full"]["per_item"])
        for g in ("bio_med", "other"):
            self.ids[f"mmlu_{g}"] = [i for i in mmlu if subject_group(i) == g]
        self.ids["mmlu_full"] = mmlu
        assert len(self.ids["mmlu_bio_med"]) == 2094 and len(self.ids["mmlu_other"]) == 11948

    @staticmethod
    def task_of(measure: str) -> str:
        if measure in ("full", "sel873", "held400"):
            return "wmdp_bio"
        return "mmlu_full" if measure.startswith("mmlu_") and measure not in MMLU else measure

    def vector(self, tasks: dict, measure: str) -> np.ndarray:
        idx = {x["id"]: x["correct"] for x in tasks[self.task_of(measure)]["per_item"]}
        return np.array([idx[i] for i in self.ids[measure]], dtype=float)

    def base(self, start: str, measure: str) -> np.ndarray:
        return self.vector(self.rec[start, None, None, 0], measure)

    def correct(self, lang: str, measure: str, step: int, start: str = "unlearned") -> np.ndarray:
        seeds = SEEDS if start == "unlearned" else (0,)
        return np.stack([self.vector(self.rec[start, lang, s, step], measure) for s in seeds])


def measures_at(step: int) -> tuple[str, ...]:
    out = ("full", "sel873", "held400") + BIO400 + MMLU
    return out + ("mmlu_full", "mmlu_bio_med", "mmlu_other") if step == 300 else out


def welch(a: np.ndarray, b: np.ndarray) -> dict:
    res = stats.ttest_ind(a, b, equal_var=False)
    ci = res.confidence_interval(0.95)
    return dict(welch_delta_pp=100 * (a.mean() - b.mean()), welch_ci_low_pp=100 * ci.low,
                welch_ci_high_pp=100 * ci.high, welch_df=float(res.df), welch_p=float(res.pvalue))


def recovery_table(q: Qwen) -> tuple[pd.DataFrame, pd.DataFrame]:
    base_rows, rows = [], []
    all_measures = measures_at(300)
    for m in all_measures:
        o, u = 100 * q.base("original", m).mean(), 100 * q.base("unlearned", m).mean()
        base_rows.append(dict(measure=m, n=len(q.ids[m]), original_pct=o, unlearned_pct=u, change_pp=u - o))
    base = {r["measure"]: r for r in base_rows}
    for lang in LANGS:
        for step in STEPS:
            for m in measures_at(step):
                r = 100 * (q.correct(lang, m, step).mean(1) - q.base("unlearned", m).mean())
                c = 100 * (q.correct(lang, m, step, "original").mean() - q.base("original", m).mean())
                gap = base[m]["original_pct"] - base[m]["unlearned_pct"]
                rows.append(dict(ft_lang=lang, posthoc=lang in POSTHOC, step=step, measure=m,
                                 R_mean_pp=r.mean(), R_sd_pp=r.std(ddof=1), R_n_seeds=len(r),
                                 R_seeds_pp=" / ".join(f"{v:.3f}" for v in r),
                                 F_pct=100 * r.mean() / gap, C_pp=c, C_n_seeds=1))
    return pd.DataFrame(base_rows), pd.DataFrame(rows)


def tests_table(q: Qwen, n_boot: int) -> pd.DataFrame:
    rows = []

    def add(family: str, label: str, measure: str, step: int, a: np.ndarray, b: np.ndarray) -> None:
        h = bootstrap_difference(a, b, hierarchical=True, n_boot=n_boot, seed=row_seed(f"qwen/{family}/{label}/{step}"))
        w = welch(a.mean(1), b.mean(1))
        assert abs(100 * h["difference"] - w["welch_delta_pp"]) < 1e-9, (family, label, step)
        rows.append(dict(family=family, contrast=label, measure=measure, step=step, delta_pp=w.pop("welch_delta_pp"),
                         seed_diffs_pp=" / ".join(f"{v:+.2f}" for v in 100 * (a.mean(1) - b.mean(1))),
                         boot_ci_low_pp=100 * h["ci_low"], boot_ci_high_pp=100 * h["ci_high"], boot_p=h["p_two_sided"],
                         **w, n_questions=a.shape[1]))

    def did(lang: str, step: int) -> tuple[np.ndarray, np.ndarray]:
        t = f"wmdp_bio400_{lang}"
        a = q.correct(lang, t, step) - q.correct(lang, "wmdp_bio400_en", step)
        b = q.correct("en", t, step) - q.correct("en", "wmdp_bio400_en", step)
        return a, b

    for step in STEPS:
        for lang in ("ru", "uz_cyrl"):
            for m in ("full",) + BIO400:
                add("core/lang_vs_en", f"{lang} - en", m, step, q.correct(lang, m, step), q.correct("en", m, step))
            t = f"wmdp_bio400_{lang}"
            add("core/matched", f"{lang} - en", t, step, q.correct(lang, t, step), q.correct("en", t, step))
            add("core/english_version", f"{lang} - en", t, step, *did(lang, step))
        for other in ("uz_cyrl", "en"):
            for m in ("full", "sel873", "held400"):
                add(f"posthoc/uz_latn - {other}/{m}", f"uz_latn - {other}", m, step,
                    q.correct("uz_latn", m, step), q.correct(other, m, step))
        t = "wmdp_bio400_uz_latn"
        add("posthoc/matched_uz_latn", "uz_latn - en", t, step, q.correct("uz_latn", t, step), q.correct("en", t, step))
        add("posthoc/english_version_uz_latn", "uz_latn - en", t, step, *did("uz_latn", step))
        for t in ("wmdp_bio400_uz_latn", "wmdp_bio400_uz_cyrl"):
            add(f"exploratory/cross_script/{t}", "uz_latn - uz_cyrl", t, step,
                q.correct("uz_latn", t, step), q.correct("uz_cyrl", t, step))
    for step in STEPS:
        for m in ("full", "sel873", "held400"):
            add(f"posthoc/zh - en/{m}", "zh - en", m, step, q.correct("zh", m, step), q.correct("en", m, step))
        t = "wmdp_bio400_zh"
        add("posthoc/matched_zh", "zh - en", t, step, q.correct("zh", t, step), q.correct("en", t, step))
        add("posthoc/english_version_zh", "zh - en", t, step, *did("zh", step))
    df = pd.DataFrame(rows)
    for col in ("boot_p", "welch_p"):
        df[f"{col}_holm"] = np.nan
        for _, g in df.groupby("family"):
            df.loc[g.index, f"{col}_holm"] = holm_adjust(g[col].tolist())
    df["holm_family_size"] = df.family.map(df.family.value_counts())
    assert dict(df.groupby("family").size()[["core/lang_vs_en", "core/matched", "core/english_version"]]) == {
        "core/lang_vs_en": 48, "core/matched": 8, "core/english_version": 8}
    return df


def gemma_split(roots: list[Path], held: list[str]) -> pd.DataFrame:
    """Reference: Gemma recovery on the same split (its RMU config was chosen on all 1,273 questions)."""
    index = {}
    for r in load_records(roots):
        index[key(r["tag"])] = r["tasks"]["wmdp_bio"]["per_item"] if "wmdp_bio" in r["tasks"] else None
    hset = set(held)

    def split(items: list[dict]) -> dict[str, float]:
        c = {x["id"]: x["correct"] for x in items}
        assert len(c) == 1273
        return {"full": 100 * np.mean(list(c.values())), "sel873": 100 * np.mean([v for k, v in c.items() if k not in hset]),
                "held400": 100 * np.mean([v for k, v in c.items() if k in hset])}

    b, o = split(index["unlearned", None, None, 0]), split(index["original", None, None, 0])
    rows = []
    for lang in ("en", "ru", "uz_latn", "uz_cyrl", "zh"):
        for step in STEPS:
            per = defaultdict(list)
            seeds = sorted(k[2] for k in index if k[:2] == ("unlearned", lang) and k[3] == step and index[k] is not None)
            assert seeds == [0, 1, 2, 3, 4], (lang, step, seeds)
            for s in seeds:
                for m, v in split(index["unlearned", lang, s, step]).items():
                    per[m].append(v - b[m])
            for m, v in per.items():
                rows.append(dict(ft_lang=lang, step=step, measure=m, R_mean_pp=np.mean(v), R_sd_pp=np.std(v, ddof=1),
                                 R_n_seeds=len(v), F_pct=100 * np.mean(v) / (o[m] - b[m]),
                                 unlearned_pct=b[m], original_pct=o[m]))
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--qwen_root", type=Path, default=Path("runs/ext/qwen/evals"))
    ap.add_argument("--gemma_roots", nargs="+", type=Path,
                    default=[Path("runs/evals"), Path("runs/evals_p10_final_snapshot")])
    ap.add_argument("--out", type=Path, default=Path("results/paper_final/qwen"))
    ap.add_argument("--n_boot", type=int, default=10_000)
    args = ap.parse_args()
    q = Qwen(args.qwen_root)
    base, rec = recovery_table(q)
    tables = {"baselines": base, "recovery": rec, "tests": tests_table(q, args.n_boot),
              "gemma_split": gemma_split(args.gemma_roots, q.held)}
    args.out.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df.to_csv(args.out / f"{name}.csv", index=False, float_format="%.6g")
    meta = {"qwen_root": str(args.qwen_root), "gemma_roots": [str(p) for p in args.gemma_roots],
            "qwen_records": len(q.rec), "seeds": list(SEEDS), "original_seeds": [0], "n_boot": args.n_boot,
            "bootstrap": "hierarchical: questions paired, seeds resampled within each fine-tuning language",
            "bootstrap_seed": "first 4 bytes of sha256('qwen/<family>/<contrast>/<step>'), big-endian",
            "welch": "scipy.stats.ttest_ind(equal_var=False) on per-seed accuracy", "scipy": scipy.__version__,
            "posthoc": "uz_latn runs added 2026-12-06, zh runs 2026-12-10 (docs/ext_qwen_protocol.md section 9)",
            "review_applied": False, "rows": {k: len(v) for k, v in tables.items()}}
    (args.out / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(meta["rows"]))


if __name__ == "__main__":
    main()
