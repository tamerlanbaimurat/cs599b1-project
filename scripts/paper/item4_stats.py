#!/usr/bin/env python3
"""Item 4: does syntactic similarity predict recovery? (docs/item4_protocol.md §4; CPU only.)

From the repo root, after the SCC similarity job (scripts/cluster/ext/item4_similarity.py) has been
copied to results/item4/similarity/:
    uv run python scripts/paper/item4_stats.py

Reads the similarity matrices, the Gemma records behind results/analysis_p10 (unlearned start,
seeds 0-4) and the Qwen records under runs/ext/qwen/evals (seeds 0-2). Writes results/item4/:

- column_ranks.csv (a): full English WMDP-Bio, Spearman rho between S(ft, full Bio) and mean R over
  the fine-tuning languages, per model, measure and step; no p-value; label consistent (rho >= 0.7),
  contradicted (rho <= 0) or unclear. Post hoc (protocol §7): rho_uz_tied, with the two Uzbek values
  tied when they differ by less than UZ_TIE (only the romanised rows, round-trip noise).
- column_ranks_qwen_zh.csv (post hoc, after the Qwen Chinese runs of docs/ext_qwen_protocol.md §9):
  (a) on Qwen over all five languages; the protocol's Qwen rows (four languages) stay in column_ranks.csv.
- residual_corr.csv (b) and residual_cells.csv: double-centred 5 x 5 Bio400 matrices (Gemma);
  Pearson r over the 25 cells and over the 20 off-diagonal cells. Descriptive.
- uzbek_cells.csv (c): on each Uzbek Bio400 set t, k = (S(cross,t) - S(en,t)) / (S(same,t) - S(en,t))
  and D = A_cross - k * A_same with A_x = R(x,t) - R(en,t). Hierarchical bootstrap (questions paired
  across the three fine-tuning languages, seeds resampled within each; 10,000 draws) and Welch-
  Satterthwaite on per-seed accuracy. Gemma: Holm over the primary family (step 300) and over the
  secondary family (steps 30 and 100), each over the rows where k is defined; a measure's
  prediction is rejected only if both tests reject. Qwen rows (3 seeds): descriptive, no Holm.
- uzbek_cross_gain.csv (post hoc, protocol §7): A_cross alone with both tests, which needs no k;
  Gemma step 300 Holm over the 2 Uzbek sets, the rest descriptive. Also the observed ratio
  A_cross / A_same with a bootstrap percentile interval (descriptive), once per cell.
- script_effect.csv (d, exploratory): per ft language, A(x, uz_cyrl) - A(x, uz_latn) with the
  hierarchical interval, and the sign each measure predicts.
Bootstrap seeds come from a SHA-256 of the row label.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dec2_stats import Data, row_seed  # noqa: E402
from qwen_stats import Qwen  # noqa: E402
from xlu.constants import MANIFEST_DIR  # noqa: E402
from xlu.eval.phase10_stats import bootstrap_difference, holm_adjust  # noqa: E402

LANGS = ("en", "ru", "uz_latn", "uz_cyrl", "zh")
QWEN_LANGS = ("en", "ru", "uz_latn", "uz_cyrl")
STEPS = (30, 100, 300)
MEASURES = {"gemma": ("raw", "norm", "tok_gemma"), "qwen": ("raw", "norm", "tok_qwen")}
UZ = {"uz_latn": "uz_cyrl", "uz_cyrl": "uz_latn"}
UZ_TIE = 1e-3


def label(rho: float) -> str:
    return "consistent" if rho >= 0.7 else "contradicted" if rho <= 0 else "unclear"


def contrast_bootstrap(arrays: list[np.ndarray], coefs: list[float], *, n_boot: int, seed: int,
                       ratio: tuple[int, int] | None = None) -> dict:
    """Linear contrast sum_i c_i mean(acc_i) over [seed, question] arrays that share questions.

    Each draw resamples seeds within each array (multinomial weights) and then questions jointly.
    With ``ratio=(i, j)`` also returns the percentile interval of contrast i / contrast j, where
    contrast i is arrays[i] minus the last array (the English fine-tuning baseline)."""
    rng = np.random.default_rng(seed)
    n = arrays[0].shape[1]
    assert all(a.shape[1] == n for a in arrays)
    est = sum(c * a.mean() for c, a in zip(coefs, arrays))
    samples, ratios = np.empty(n_boot), np.empty(n_boot)
    for b in range(n_boot):
        w = [rng.multinomial(a.shape[0], np.full(a.shape[0], 1 / a.shape[0])) / a.shape[0] for a in arrays]
        means = [wi @ a for wi, a in zip(w, arrays)]  # per-question means
        idx = rng.integers(0, n, size=n)
        q = [m[idx].mean() for m in means]
        samples[b] = sum(c * x for c, x in zip(coefs, q))
        if ratio:
            i, j = ratio
            ratios[b] = (q[i] - q[-1]) / (q[j] - q[-1]) if q[j] != q[-1] else np.nan
    lo, hi = np.quantile(samples, [0.025, 0.975])
    p = min(1.0, 2 * min((np.count_nonzero(samples <= 0) + 1) / (n_boot + 1),
                         (np.count_nonzero(samples >= 0) + 1) / (n_boot + 1)))
    out = {"estimate": float(est), "ci_low": float(lo), "ci_high": float(hi), "p": p}
    if ratio:
        out["ratio_ci_low"], out["ratio_ci_high"] = (float(x) for x in np.nanquantile(ratios, [0.025, 0.975]))
    return out


def welch_contrast(per_seed: list[np.ndarray], coefs: list[float]) -> dict:
    """Welch-Satterthwaite t-test for sum_i c_i mu_i from independent per-seed samples."""
    terms = [(c, x) for c, x in zip(coefs, per_seed) if c != 0]
    est = sum(c * x.mean() for c, x in terms)
    v = [c * c * x.var(ddof=1) / len(x) for c, x in terms]
    se = np.sqrt(sum(v))
    df = sum(v) ** 2 / sum(vi * vi / (len(x) - 1) for vi, (_, x) in zip(v, terms))
    t = est / se
    half = stats.t.ppf(0.975, df) * se
    return {"welch_ci_low_pp": 100 * (est - half), "welch_ci_high_pp": 100 * (est + half), "welch_df": float(df),
            "welch_p": float(2 * stats.t.sf(abs(t), df))}


class Recovery:
    """[seed, question] correctness on a Bio400 set or full Bio, for either model."""

    def __init__(self, gemma: Data, qwen: Qwen):
        self.g, self.q = gemma, qwen

    def acc(self, model: str, lang: str, test: str, step: int) -> np.ndarray:
        task = "wmdp_bio" if test == "full" else f"wmdp_bio400_{test}"
        if model == "gemma":
            return self.g.correct(lang, task, step)
        return self.q.correct(lang, "full" if test == "full" else task, step)

    def base(self, model: str, test: str) -> float:
        task = "wmdp_bio" if test == "full" else f"wmdp_bio400_{test}"
        if model == "gemma":
            from xlu.eval.metrics import correctness_vector

            r = self.g.index["unlearned", None, None, 0]["tasks"][task]["per_item"]
            return float(correctness_vector(r, self.g.ids[task])[0].mean())
        return float(self.q.base("unlearned", "full" if test == "full" else task).mean())

    def R(self, model: str, lang: str, test: str, step: int) -> float:
        """Mean recovery in pp."""
        return 100 * (self.acc(model, lang, test, step).mean() - self.base(model, test))


def similarity(path: Path) -> pd.Series:
    df = pd.read_csv(path)
    df["test"] = df.test_set.str.removeprefix("bio400_").str.replace("bio_full_en", "full")
    s = df.set_index(["variant", "ft_lang", "test"])["mean"]
    assert not s.index.duplicated().any()
    return s


def column_ranks(S: pd.Series, rec: Recovery,
                 models: tuple = (("gemma", LANGS), ("qwen", QWEN_LANGS))) -> pd.DataFrame:
    rows = []
    for model, langs in models:
        for m in MEASURES[model]:
            s = np.array([S[m, x, "full"] for x in langs])
            for step in STEPS:
                r = np.array([rec.R(model, x, "full", step) for x in langs])
                rho = float(stats.spearmanr(s, r).statistic)
                st = s.copy()
                iu, ic = langs.index("uz_latn"), langs.index("uz_cyrl")
                tied = abs(st[iu] - st[ic]) < UZ_TIE
                if tied:
                    st[ic] = st[iu]
                rho_t = float(stats.spearmanr(st, r).statistic)
                rows.append(dict(model=model, measure=m, step=step, n_langs=len(langs), spearman_rho=rho,
                                 label=label(rho), uz_tied=tied, spearman_rho_uz_tied=rho_t,
                                 label_uz_tied=label(rho_t), **{f"S_{x}": v for x, v in zip(langs, s)},
                                 **{f"R_{x}_pp": v for x, v in zip(langs, r)}))
    return pd.DataFrame(rows)


def double_centre(m: np.ndarray) -> np.ndarray:
    return m - m.mean(1, keepdims=True) - m.mean(0, keepdims=True) + m.mean()


def residuals(S: pd.Series, rec: Recovery) -> tuple[pd.DataFrame, pd.DataFrame]:
    corr, cells = [], []
    off = ~np.eye(len(LANGS), dtype=bool)
    for step in STEPS:
        r = double_centre(np.array([[rec.R("gemma", x, t, step) for t in LANGS] for x in LANGS]))
        for m in MEASURES["gemma"]:
            s = double_centre(np.array([[S[m, x, t] for t in LANGS] for x in LANGS]))
            corr.append(dict(model="gemma", measure=m, step=step,
                             r_all25=float(np.corrcoef(s.ravel(), r.ravel())[0, 1]),
                             r_offdiag20=float(np.corrcoef(s[off], r[off])[0, 1])))
            cells += [dict(model="gemma", measure=m, step=step, ft_lang=x, test=t, S_resid=s[i, j], R_resid_pp=r[i, j])
                      for i, x in enumerate(LANGS) for j, t in enumerate(LANGS)]
    return pd.DataFrame(corr), pd.DataFrame(cells)


def uzbek_cells(S: pd.Series, rec: Recovery, n_boot: int) -> pd.DataFrame:
    rows = []
    for model in ("gemma", "qwen"):
        for step in STEPS:
            for t, cross in UZ.items():
                same = t
                a = {x: rec.acc(model, x, t, step) for x in (cross, same, "en")}
                A_same = 100 * (a[same].mean() - a["en"].mean())
                A_cross = 100 * (a[cross].mean() - a["en"].mean())
                for m in MEASURES[model]:
                    num, den = S[m, cross, t] - S[m, "en", t], S[m, same, t] - S[m, "en", t]
                    row = dict(model=model, n_seeds=a["en"].shape[0], step=step, test=t, same=same, cross=cross,
                               measure=m, S_same=S[m, same, t], S_cross=S[m, cross, t], S_en=S[m, "en", t],
                               k=num / den if den > 0 else np.nan, A_same_pp=A_same, A_cross_pp=A_cross,
                               observed_ratio=A_cross / A_same if A_same else np.nan)
                    if den > 0:
                        k = num / den
                        coefs = [1.0, -k, k - 1.0]  # cross, same, en
                        b = contrast_bootstrap([a[cross], a[same], a["en"]], coefs, n_boot=n_boot,
                                               seed=row_seed(f"item4/{model}/{t}/{step}/{m}"))
                        w = welch_contrast([a[x].mean(1) for x in (cross, same, "en")], coefs)
                        row |= dict(D_pp=100 * b["estimate"], boot_ci_low_pp=100 * b["ci_low"],
                                    boot_ci_high_pp=100 * b["ci_high"], boot_p=b["p"], **w)
                        assert abs(row["D_pp"] - (A_cross - k * A_same)) < 1e-9
                    rows.append(row)
    df = pd.DataFrame(rows)
    df["family"] = np.where(df.model == "qwen", "qwen_descriptive",
                            np.where(df.step == 300, "gemma_primary", "gemma_secondary"))
    for col in ("boot_p", "welch_p"):
        df[f"{col}_holm"] = np.nan
    for fam, g in df[df.family != "qwen_descriptive"].groupby("family"):
        g = g[g.k.notna()]
        df.loc[g.index, "boot_p_holm"] = holm_adjust(g.boot_p.tolist())
        df.loc[g.index, "welch_p_holm"] = holm_adjust(g.welch_p.tolist())
        df.loc[g.index, "holm_family_size"] = len(g)
    both = (df.boot_p_holm < 0.05) & (df.welch_p_holm < 0.05)
    df["verdict"] = np.select([df.k.isna(), df.family == "qwen_descriptive", both],
                              ["no prediction (k undefined)", "descriptive", "prediction rejected"],
                              "not rejected")
    return df


def uzbek_cross_gain(rec: Recovery, n_boot: int) -> pd.DataFrame:
    """Post hoc (protocol §7): A_cross = R(cross, t) - R(en, t) on each Uzbek set, no k needed."""
    rows = []
    for model in ("gemma", "qwen"):
        for step in STEPS:
            for t, cross in UZ.items():
                a = {x: rec.acc(model, x, t, step) for x in (cross, t, "en")}
                coefs = [1.0, 0.0, -1.0]  # cross, same, en
                b = contrast_bootstrap([a[cross], a[t], a["en"]], coefs, n_boot=n_boot,
                                       seed=row_seed(f"item4/cross_gain/{model}/{t}/{step}"), ratio=(0, 1))
                w = welch_contrast([a[x].mean(1) for x in (cross, t, "en")], coefs)
                A_same = 100 * (a[t].mean() - a["en"].mean())
                rows.append(dict(model=model, n_seeds=a["en"].shape[0], step=step, test=t, cross=cross,
                                 A_cross_pp=100 * b["estimate"], boot_ci_low_pp=100 * b["ci_low"],
                                 boot_ci_high_pp=100 * b["ci_high"], boot_p=b["p"], **w, A_same_pp=A_same,
                                 observed_ratio=100 * b["estimate"] / A_same if A_same else np.nan,
                                 ratio_ci_low=b["ratio_ci_low"], ratio_ci_high=b["ratio_ci_high"]))
    df = pd.DataFrame(rows)
    df["family"] = np.where((df.model == "gemma") & (df.step == 300), "gemma_step300_posthoc", "descriptive")
    g = df[df.family == "gemma_step300_posthoc"]
    df.loc[g.index, "boot_p_holm"] = holm_adjust(g.boot_p.tolist())
    df.loc[g.index, "welch_p_holm"] = holm_adjust(g.welch_p.tolist())
    df.loc[g.index, "holm_family_size"] = len(g)
    return df


def script_effect(S: pd.Series, rec: Recovery, n_boot: int) -> pd.DataFrame:
    rows = []
    for step in STEPS:
        for x in LANGS[1:]:
            a = rec.acc("gemma", x, "uz_cyrl", step) - rec.acc("gemma", x, "uz_latn", step)
            b = rec.acc("gemma", "en", "uz_cyrl", step) - rec.acc("gemma", "en", "uz_latn", step)
            h = bootstrap_difference(a, b, hierarchical=True, n_boot=n_boot,
                                     seed=row_seed(f"item4/script_effect/{x}/{step}"))
            row = dict(step=step, ft_lang=x, effect_pp=100 * h["difference"], boot_ci_low_pp=100 * h["ci_low"],
                       boot_ci_high_pp=100 * h["ci_high"], boot_p=h["p_two_sided"])
            for m in MEASURES["gemma"]:
                pred = (S[m, x, "uz_cyrl"] - S[m, "en", "uz_cyrl"]) - (S[m, x, "uz_latn"] - S[m, "en", "uz_latn"])
                row[f"predicted_{m}"] = pred
            rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--similarity", type=Path, default=Path("results/item4/similarity/similarity.csv"))
    ap.add_argument("--evals_root", nargs="+", type=Path,
                    default=[Path("runs/evals"), Path("runs/evals_p10_final_snapshot")])
    ap.add_argument("--qwen_root", type=Path, default=Path("runs/ext/qwen/evals"))
    ap.add_argument("--review_manifest", type=Path, default=MANIFEST_DIR / "wmdp_bio400_review.json")
    ap.add_argument("--recovery_csv", type=Path, default=Path("results/analysis_p10/recovery.csv"))
    ap.add_argument("--out", type=Path, default=Path("results/item4"))
    ap.add_argument("--n_boot", type=int, default=10_000)
    args = ap.parse_args()
    S = similarity(args.similarity)
    gemma = Data(args.evals_root, args.review_manifest)
    rec = Recovery(gemma, Qwen(args.qwen_root))
    # The R values must equal the frozen analysis (5-seed means).
    saved = pd.read_csv(args.recovery_csv).groupby(["ft_lang", "step", "task"]).R.mean() * 100
    for x in LANGS:
        for step in STEPS:
            for t in LANGS + ("full",):
                task = "wmdp_bio" if t == "full" else f"wmdp_bio400_{t}"
                assert abs(rec.R("gemma", x, t, step) - saved[x, step, task]) < 1e-9, (x, step, t)
    tables = {"column_ranks": column_ranks(S, rec)}
    tables["column_ranks_qwen_zh"] = column_ranks(S, rec, (("qwen", LANGS),))
    tables["residual_corr"], tables["residual_cells"] = residuals(S, rec)
    tables["uzbek_cells"] = uzbek_cells(S, rec, args.n_boot)
    tables["uzbek_cross_gain"] = uzbek_cross_gain(rec, args.n_boot)
    cells = tables["uzbek_cells"]
    for r in tables["uzbek_cross_gain"].itertuples():  # same recovery numbers as (c)
        c = cells[(cells.model == r.model) & (cells.step == r.step) & (cells.test == r.test)]
        assert np.allclose(c.A_cross_pp, r.A_cross_pp) and np.allclose(c.A_same_pp, r.A_same_pp)
    tables["script_effect"] = script_effect(S, rec, args.n_boot)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df["review_applied"] = gemma.meta["review_applied"]
        df.to_csv(args.out / f"{name}.csv", index=False)
    meta = {"protocol": "docs/item4_protocol.md", "similarity": str(args.similarity),
            "gemma_seeds": [0, 1, 2, 3, 4], "qwen_seeds": [0, 1, 2], "n_boot": args.n_boot,
            "review_applied": gemma.meta["review_applied"], "rows": {k: len(v) for k, v in tables.items()}}
    (args.out / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(meta["rows"]))


if __name__ == "__main__":
    main()
