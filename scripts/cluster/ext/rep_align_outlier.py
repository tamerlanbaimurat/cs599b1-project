#!/usr/bin/env python3
"""Post-hoc sensitivity for part R of docs/ext_final_runs_protocol.md: alignment without outlier dimensions.

Added after the results were seen: in Qwen3-8B one hidden dimension carries most of the variance of the pooled
layer-8 vectors for some languages (84% for English Alpaca, 3% for Russian), so linear CKA there mostly compares
that one dimension. For every model, set and layer, this drops the dimensions whose share of the centred variance
exceeds --max_share in any language (and any dimension that overflowed float16), then recomputes linear CKA and
Retrieval@1 against English. `--mode shares` instead writes the largest single-dimension variance share per model,
set, layer and language. Reads the pooled vectors that rep_align.py kept on SCC
(runs/ext/rep_align/pooled_<model>.npz); writes numbers only.

    uv run --no-sync python scripts/cluster/ext/rep_align_outlier.py --out runs/ext/rep_align/outlier_sensitivity.csv
    uv run --no-sync python scripts/cluster/ext/rep_align_outlier.py --mode shares --out runs/ext/rep_align/top_dim_share.csv
"""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import _path  # noqa: F401
import numpy as np
from rep_align import LANGS, linear_cka, retrieval_at1


def outlier_dims(by_lang: dict[str, np.ndarray], max_share: float) -> np.ndarray:
    """Dimensions whose share of the centred variance exceeds max_share in at least one language."""
    hit = np.zeros(next(iter(by_lang.values())).shape[1], dtype=bool)
    for X in by_lang.values():
        v = ((X - X.mean(0)) ** 2).sum(0)
        hit |= v / v.sum() > max_share
    return np.flatnonzero(hit)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default="runs/ext/rep_align", type=Path)
    ap.add_argument("--out", default="runs/ext/rep_align/outlier_sensitivity.csv", type=Path)
    ap.add_argument("--max_share", default=0.01, type=float)
    ap.add_argument("--mode", default="drop", choices=["drop", "shares"])
    args = ap.parse_args()
    if args.out.exists():
        raise SystemExit(f"{args.out} exists; not overwriting")
    rows = []
    for model in ("gemma", "qwen"):
        z = np.load(args.src / f"pooled_{model}.npz")
        keys = {}
        for k in z.files:
            s, lang, layer = re.fullmatch(r"(\w+)/(\w+)/L(\d+)", k).groups()
            keys.setdefault((s, int(layer)), {})[lang] = k
        for (s, layer), by in sorted(keys.items()):
            X = {lang: z[by[lang]].astype(np.float64) for lang in LANGS}
            if args.mode == "shares":
                for lang, v in X.items():
                    fin = np.isfinite(v).all(0)
                    var = ((v[:, fin] - v[:, fin].mean(0)) ** 2).sum(0)
                    rows.append({"model": model, "set": s, "layer": layer, "lang": lang, "n_nonfinite": int((~fin).sum()),
                                 "top_dim": int(np.flatnonzero(fin)[var.argmax()]), "top_share": float(var.max() / var.sum())})
                continue
            # The saved vectors are float16; Gemma's very large activation dimensions can overflow there. Those
            # dimensions are dropped first (counted in n_nonfinite) and the variance rule is applied to the rest.
            bad = np.flatnonzero(~np.all([np.isfinite(v).all(0) for v in X.values()], axis=0))
            ok = np.setdiff1d(np.arange(X["en"].shape[1]), bad)
            drop = np.union1d(bad, ok[outlier_dims({k: v[:, ok] for k, v in X.items()}, args.max_share)])
            keep = np.setdiff1d(np.arange(X["en"].shape[1]), drop)
            for lang in LANGS[1:]:
                r_xy, r_yx = retrieval_at1(X["en"][:, keep], X[lang][:, keep])
                rows.append({"model": model, "set": s, "layer": layer, "lang": lang, "max_share": args.max_share,
                             "n_nonfinite": len(bad), "n_dropped": len(drop), "dropped": " ".join(map(str, drop[:20])),
                             "cka": linear_cka(X["en"][:, keep], X[lang][:, keep]), "r1": (r_xy + r_yx) / 2})
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
