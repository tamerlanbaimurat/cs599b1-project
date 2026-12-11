#!/usr/bin/env python3
"""Part R of docs/ext_final_runs_protocol.md: apply the reading rule to the representation-alignment metrics.

Reads runs/ext/rep_align/metrics.csv (copied from SCC). Writes results/ext_final/rep_align/: to_en.csv (CKA and
Retrieval@1 of each language against English per model, set and layer) and summary.json (primary rule at
layer 8 on the Alpaca set). Post hoc and exploratory.

Added after the results were seen (`post_hoc_outliers` in summary.json): in Qwen one hidden dimension carries most
of the pooled variance for some languages (runs/ext/rep_align/top_dim_share.csv), so the same rule is also applied
to the values recomputed without outlier dimensions (runs/ext/rep_align/outlier_sensitivity.csv, from
scripts/cluster/ext/rep_align_outlier.py). The registered verdict is the one in `primary`.

    uv run python scripts/paper/align_stats.py
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def gaps(t: pd.DataFrame, model: str) -> dict:
    r = t[(t.model == model) & (t.set == "alpaca") & (t.layer == 8)].set_index("lang")
    return {"cka": float(r.cka["ru"] - max(r.cka["uz_latn"], r.cka["uz_cyrl"])),
            "r1": float(r.r1["ru"] - max(r.r1["uz_latn"], r.r1["uz_cyrl"])),
            "values": {lang: {"cka": float(r.cka[lang]), "r1": float(r.r1[lang])} for lang in r.index}}


def rule(gq: dict, gg: dict) -> str:
    larger = gq["cka"] > gg["cka"] and gq["r1"] > gg["r1"]
    not_larger = gq["cka"] <= gg["cka"] and gq["r1"] <= gg["r1"]
    if (gq["cka"] >= 0.15 or gq["r1"] >= 0.20) and larger:
        return "alignment fits"
    if (gq["cka"] <= 0.05 and gq["r1"] <= 0.05) or not_larger:
        return "does not fit"
    return "mixed"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default="runs/ext/rep_align/metrics.csv", type=Path)
    ap.add_argument("--outliers", default="runs/ext/rep_align/outlier_sensitivity.csv", type=Path)
    ap.add_argument("--shares", default="runs/ext/rep_align/top_dim_share.csv", type=Path)
    ap.add_argument("--out", default="results/ext_final/rep_align", type=Path)
    args = ap.parse_args()
    m = pd.read_csv(args.src)
    t = m[m.lang_x == "en"].rename(columns={"lang_y": "lang"}).drop(columns="lang_x")
    gq, gg = gaps(t, "qwen"), gaps(t, "gemma")
    uz = m[(m.lang_x == "uz_latn") & (m.lang_y == "uz_cyrl") & (m.set == "alpaca") & (m.layer == 8)].set_index("model")
    summary = {"protocol": "docs/ext_final_runs_protocol.md §3 (post hoc, exploratory)",
               "primary": {"verdict": rule(gq, gg), "qwen": gq, "gemma": gg,
                           "did_cka": gq["cka"] - gg["cka"], "did_r1": gq["r1"] - gg["r1"]},
               "uz_latn_vs_uz_cyrl_L8": {k: {"cka": float(uz.cka[k]), "r1": float(uz.r1[k])} for k in uz.index}}
    o = pd.read_csv(args.outliers)
    oq, og = gaps(o, "qwen"), gaps(o, "gemma")
    sh = pd.read_csv(args.shares)
    sh8 = sh[(sh.set == "alpaca") & (sh.layer == 8)].set_index(["model", "lang"])
    early = o[(o.set == "alpaca") & (((o.model == "qwen") & (o.layer == 3)) | ((o.model == "gemma") & (o.layer == 4)))]
    summary["post_hoc_outliers"] = {
        "max_share": float(o.max_share.iloc[0]), "verdict": rule(oq, og), "qwen": oq, "gemma": og,
        "n_dropped_L8_alpaca": {m: int(o[(o.model == m) & (o.set == "alpaca") & (o.layer == 8)].n_dropped.iloc[0])
                                for m in ("gemma", "qwen")},
        "top_dim_share_L8_alpaca": {f"{m}/{lang}": float(sh8.top_share[(m, lang)]) for m, lang in sh8.index},
        "early_layer_alpaca": {f"{r.model}/L{r.layer}/{r.lang}": {"cka": float(r.cka), "r1": float(r.r1)}
                               for r in early.itertuples()}}
    args.out.mkdir(parents=True, exist_ok=True)
    o.to_csv(args.out / "outlier_sensitivity.csv", index=False)
    t.to_csv(args.out / "to_en.csv", index=False)
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
