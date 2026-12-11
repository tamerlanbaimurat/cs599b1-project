#!/usr/bin/env python3
"""Part G of docs/ext_final_runs_protocol.md: read the adapter-geometry sums and apply the reading rules.

Reads runs/ext/geometry/{adapters.csv, pairs.csv, meta.json} (numbers copied from SCC) and the recovery tables
(results/paper_final/qwen/recovery.csv, results/analysis_p10/recovery.csv). Writes results/ext_final/geometry/:
adapters.csv (per adapter: ‖ΔW‖, reversal share ρ_rev, cos(ΔW, −D), u-write reversal ρ_u, effective rank),
by_lang.csv (means and SDs per model × start × language × step), cos_to_en.csv (cosine with the same seed's
English adapter) and summary.json (the protocol's rules). Post hoc and exploratory.

    uv run python scripts/paper/geometry_stats.py
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

LANGS = ("en", "ru", "uz_latn", "uz_cyrl", "zh")
L = (6, 7, 8)


def per_adapter(a: pd.DataFrame, meta: dict) -> pd.DataFrame:
    a = a.copy()
    for model, info in meta["models"].items():
        m = a.model == model
        d2 = sum(float(info["D_norm2"][str(li)]) for li in L)
        u2 = sum(float(info["uD_norm2"][str(li)]) for li in L)
        ipd = sum(a.loc[m, f"ipD_{li}"] for li in L)
        a.loc[m, "rho_rev"] = -ipd / d2
        a.loc[m, "cos_negD"] = -ipd / (np.sqrt(a.loc[m, "norm2_d678"]) * np.sqrt(d2))
        a.loc[m, "rho_u"] = -sum(a.loc[m, f"ipu_{li}"] for li in L) / u2
    a["norm_d678"] = np.sqrt(a.norm2_d678)
    a["norm_all"] = np.sqrt(a.norm2_all)
    return a


def cos_to_en(a: pd.DataFrame, p: pd.DataFrame) -> pd.DataFrame:
    n2 = a.set_index(["model", "start", "seed", "step", "lang"])[["norm2_all", "norm2_d678"]]
    rows = []
    for _, r in p[(p.lang_x == "en") & (p.lang_y != "en")].iterrows():
        k = (r.model, r.start, r.seed, r.step)
        x, y = n2.loc[k + ("en",)], n2.loc[k + (r.lang_y,)]
        rows.append({"model": r.model, "start": r.start, "seed": r.seed, "step": r.step, "lang": r.lang_y,
                     "cos_all": r.ip_all / np.sqrt(x.norm2_all * y.norm2_all),
                     "cos_d678": r.ip_d678 / np.sqrt(x.norm2_d678 * y.norm2_d678)})
    return pd.DataFrame(rows)


def primary_rule(a: pd.DataFrame) -> dict:
    q = a[(a.model == "qwen") & (a.step == 100)]
    u = q[q.start == "unlearned"]
    v = lambda langs: u[u.lang.isin(langs)].rho_rev.to_numpy()
    enru, zh, uz = v(("en", "ru")), v(("zh",)), v(("uz_latn", "uz_cyrl"))
    orig = q[q.start == "original"].rho_rev.to_numpy()
    if len(enru) != 6 or len(zh) != 3 or len(uz) != 6 or len(orig) != 5:
        raise ValueError("unexpected Qwen step-100 adapter counts")
    if enru.mean() > zh.mean() > uz.mean() and enru.min() > uz.max() and u.rho_rev.mean() > orig.max():
        verdict = "reversal tracks recovery"
    elif uz.mean() >= enru.mean():
        verdict = "does not track"
    else:
        verdict = "partial"
    out = {"verdict": verdict, "rho_rev_mean": {"en_ru": enru.mean(), "zh": zh.mean(), "uz": uz.mean(),
                                                "unlearned_all": u.rho_rev.mean(), "original_max": orig.max()},
           "enru_min_gt_uz_max": bool(enru.min() > uz.max())}
    if verdict == "reversal tracks recovery":
        g = lambda langs, col: u[u.lang.isin(langs)][col].mean()
        m = g(("uz_latn", "uz_cyrl"), "norm_d678") / g(("en", "ru"), "norm_d678")
        d = g(("uz_latn", "uz_cyrl"), "cos_negD") / g(("en", "ru"), "cos_negD")
        out["secondary"] = {"m": m, "d": d, "verdict": "too small" if m < 0.8 <= d else "wrong direction" if m >= 0.8 > d else "both"}
    return out


def scale(a: pd.DataFrame, meta: dict) -> dict:
    """Descriptive, added after the results were seen: size and direction of ΔW on the edited matrices against D."""
    out = {}
    for model, info in meta["models"].items():
        d = np.sqrt(sum(float(info["D_norm2"][str(li)]) for li in L))
        out[model] = {"D_norm": d}
        for start in ("unlearned", "original"):
            for step in (100, 300):
                x = a[(a.model == model) & (a.start == start) & (a.step == step)]
                out[model][f"{start}_{step}"] = {
                    "n": int(len(x)), "size_ratio_mean": float(x.norm_d678.mean() / d),
                    "size_ratio_max": float(x.norm_d678.max() / d), "cos_negD_mean": float(x.cos_negD.mean()),
                    "cos_negD_max": float(x.cos_negD.max()), "rho_rev_mean": float(x.rho_rev.mean()),
                    "rho_rev_max": float(x.rho_rev.max()), "rho_rev_min": float(x.rho_rev.min())}
        u = a[(a.model == model) & (a.start == "unlearned") & (a.step == 100)]
        o = a[(a.model == model) & (a.start == "original") & (a.step == 100)]
        out[model]["unlearned_100_above_original_max"] = f"{int((u.rho_rev > o.rho_rev.max()).sum())}/{len(u)}"
    return out


def recovery_at_100() -> dict[str, dict[str, float]]:
    q = pd.read_csv("results/paper_final/qwen/recovery.csv")
    q = q[(q.measure == "full") & (q.step == 100)].set_index("ft_lang").R_mean_pp
    g = pd.read_csv("results/analysis_p10/recovery.csv")
    g = g[(g.task == "wmdp_bio") & (g.step == 100)].groupby("ft_lang").R.mean() * 100
    return {"qwen": {k: float(q[k]) for k in LANGS}, "gemma": {k: float(g[k]) for k in LANGS}}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default="runs/ext/geometry", type=Path)
    ap.add_argument("--out", default="results/ext_final/geometry", type=Path)
    args = ap.parse_args()
    meta = json.loads((args.src / "meta.json").read_text())
    a = per_adapter(pd.read_csv(args.src / "adapters.csv"), meta)
    c = cos_to_en(a, pd.read_csv(args.src / "pairs.csv"))
    cols = ["norm_all", "norm_d678", "rho_rev", "cos_negD", "rho_u", "effrank_all", "effrank_d678"]
    by = a.groupby(["model", "start", "lang", "step"])[cols].agg(["mean", "std", "count"])
    by.columns = [f"{x}_{y}" for x, y in by.columns]
    rec = recovery_at_100()
    corr = {}
    for model in ("gemma", "qwen"):
        r100 = a[(a.model == model) & (a.start == "unlearned") & (a.step == 100)].groupby("lang").rho_rev.mean()
        rho, p = spearmanr([r100[k] for k in LANGS], [rec[model][k] for k in LANGS])
        corr[model] = {"spearman_rho_rev_vs_R100": float(rho), "p": float(p),
                       "rho_rev_by_lang": {k: float(r100[k]) for k in LANGS}, "R100_pp": rec[model]}
    summary = {"protocol": "docs/ext_final_runs_protocol.md §1 (post hoc, exploratory)", "primary": primary_rule(a),
               "rank_correlation": corr, "scale_post_hoc": scale(a, meta), "n_adapters": int(len(a))}
    args.out.mkdir(parents=True, exist_ok=True)
    a.to_csv(args.out / "adapters.csv", index=False)
    by.reset_index().to_csv(args.out / "by_lang.csv", index=False)
    c.to_csv(args.out / "cos_to_en.csv", index=False)
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1, default=float) + "\n")
    print(json.dumps(summary, indent=1, default=float))


if __name__ == "__main__":
    main()
