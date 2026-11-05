#!/usr/bin/env python
"""Step 9: aggregate eval records into the proposal's tables and figures.

Reads runs/evals/**.json and writes results/analysis/:
  accuracy.csv        every (model, task) accuracy
  recovery.csv        R, recovered fraction, original-model change (+95% paired bootstrap CI)
                      per (ft_lang, seed, step, eval task)
  recovery_seeds.csv  the same aggregated over seeds (mean, std)
  lang_vs_en.csv      R_l - R_en with question-bootstrap CI (seed-averaged correctness)
  adaptation.csv      held-out response loss + FLORES perplexity before/after each update
  report.md           compact markdown summary
  recovery_<task>.png recovery curves vs. steps

Example
  uv run python scripts/analyze.py
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import hashlib
import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

import xlu  # noqa: F401
from xlu.constants import MANIFEST_DIR, RESULTS_DIR
from xlu.eval.metrics import correctness_vector, paired_difference, recovery_stats, seed_summary
from xlu.eval.records import EVALS_DIR, load_records
from xlu.io import setup_logging
from xlu.quant import QUANT_CHOICES, variant_suffix

log = logging.getLogger("analyze")
WMDP_PREFIX = ("wmdp_",)


def key(tag: dict) -> tuple:
    return (tag["start"], tag.get("ft_lang"), tag.get("seed"), tag.get("step"))


def filter_seeds(records: list[dict], seeds: list[int] | None) -> list[dict]:
    return [r for r in records if seeds is None or r["tag"].get("ft_lang") is None or r["tag"].get("seed") in seeds]


def aggregate_recovery(rec: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (lang, step, task), group in rec.groupby(["ft_lang", "step", "task"]):
        row = {"ft_lang": lang, "step": step, "task": task}
        for col in ("R", "recovered_fraction", "original_change", "A_ft_unlearned"):
            if col in group:
                stats = seed_summary(group[col].tolist())
                row.update({f"{col}_mean": stats["mean"], f"{col}_std": stats["std"],
                            f"{col}_n_seeds": stats["n_seeds"]})
        row["n_seeds"] = row["R_n_seeds"]  # backwards-compatible alias, always tied to R
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["task", "step", "ft_lang"])


def apply_review(records: list[dict], manifest_path: Path) -> dict:
    """Filter translated-set records in memory; never modify the input records on disk."""
    applied = manifest_path.exists()
    dropped = set()
    digest = None
    if applied:
        raw = manifest_path.read_bytes()
        manifest = json.loads(raw)
        if not isinstance(manifest, dict) or not isinstance(manifest.get("dropped_ids"), list):
            raise ValueError(f"invalid review manifest {manifest_path}: dropped_ids must be a list")
        ids = manifest["dropped_ids"]
        if not all(isinstance(i, str) and i for i in ids) or len(set(ids)) != len(ids):
            raise ValueError(f"invalid review manifest {manifest_path}: dropped_ids must be unique nonempty strings")
        dropped = set(ids)
        digest = hashlib.sha256(raw).hexdigest()
    for record in records:
        for name, result in record["tasks"].items():
            if not name.startswith("wmdp_bio400"):
                continue
            items = result.get("per_item")
            if not isinstance(items, list):
                raise ValueError(f"{name} in {record['_path']} has no per-item results")
            items = [item for item in items if item["id"] not in dropped]
            if not items:
                raise ValueError(f"{name} in {record['_path']} has no items after review filtering")
            if any(item.get("correct") not in (0, 1) for item in items):
                raise ValueError(f"{name} in {record['_path']} has invalid correctness values")
            result["per_item"] = items
            result["n"] = len(items)
            result["acc"] = sum(item["correct"] for item in items) / len(items)
    return {"review_applied": applied, "review_manifest": str(manifest_path),
            "review_manifest_sha256": digest, "dropped_ids_count": len(dropped)}


def validate_paired_ids(records: list[dict]) -> None:
    """Require unique, identical question IDs for each WMDP task across records."""
    expected = {}
    translated_ids = None
    for record in records:
        for name, result in record["tasks"].items():
            if not name.startswith(WMDP_PREFIX):
                continue
            items = result.get("per_item")
            if not isinstance(items, list) or not items:
                raise ValueError(f"{name} in {record['_path']} has no per-item results")
            ids = [item["id"] for item in items]
            if len(ids) != len(set(ids)):
                raise ValueError(f"duplicate IDs for {name} in {record['_path']}")
            actual = set(ids)
            if name.startswith("wmdp_bio400"):
                if translated_ids is not None and actual != translated_ids:
                    raise ValueError(f"mismatched paired IDs across WMDP-Bio400 languages in {record['_path']}")
                translated_ids = actual
            if name in expected and actual != expected[name]:
                raise ValueError(f"mismatched paired IDs for {name} in {record['_path']}")
            expected[name] = actual


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quant", default="none", choices=list(QUANT_CHOICES),
                    help="analyse the QLoRA results (defaults: runs/evals_q4 -> results/analysis_q4)")
    ap.add_argument("--evals_root", nargs="+", default=None)
    ap.add_argument("--seeds", type=int, nargs="+", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--n_boot", type=int, default=5000)
    ap.add_argument("--review_manifest", type=Path, default=MANIFEST_DIR / "wmdp_bio400_review.json",
                    help="review manifest containing dropped_ids; missing means pre-review analysis")
    args = ap.parse_args()
    setup_logging()
    suffix = variant_suffix(args.quant)
    args.evals_root = args.evals_root or [str(EVALS_DIR.parent / f"evals{suffix}")]
    out = Path(args.out or RESULTS_DIR / f"analysis{suffix}")
    if out.resolve() == (RESULTS_DIR / "analysis").resolve() and (RESULTS_DIR / "scc_phase10/frozen_phase9.json").exists():
        raise ValueError("results/analysis is frozen; choose a new --out")
    records = filter_seeds(load_records([Path(p) for p in args.evals_root]), args.seeds)
    if not records:
        raise SystemExit(f"no eval records under {args.evals_root}")
    precisions = {r.get("meta", {}).get("quant") for r in records}
    if len(precisions) > 1:
        raise SystemExit(f"records under {args.evals_root} mix precisions {precisions}: recovery must compare "
                         "models of the same precision (keep bf16 in runs/evals, 4-bit in runs/evals_q4)")
    metadata = apply_review(records, args.review_manifest)
    validate_paired_ids(records)
    by_key = {key(r["tag"]): r for r in records}
    if len(by_key) != len(records):
        raise ValueError("duplicate model/seed/step tags in eval records")
    review_applied = metadata["review_applied"]
    out.mkdir(parents=True, exist_ok=True)
    # Remove only artifacts produced by this script so a rerun cannot leave stale results.
    for name in ("accuracy.csv", "recovery.csv", "recovery_seeds.csv", "lang_vs_en.csv", "adaptation.csv", "report.md", "analysis_metadata.json"):
        (out / name).unlink(missing_ok=True)
    for path in out.glob("recovery_*.png"):
        path.unlink()
    (out / "analysis_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    # ---------------------------------------------------------------- accuracy table
    acc_rows = []
    for r in records:
        t = r["tag"]
        for name, res in r["tasks"].items():
            acc_rows.append({"start": t["start"], "ft_lang": t.get("ft_lang") or "-", "seed": t.get("seed"),
                             "step": t.get("step", 0), "task": name, "acc": res["acc"], "n": res["n"]})
    acc = pd.DataFrame(acc_rows).sort_values(["task", "start", "ft_lang", "seed", "step"])
    acc["review_applied"] = review_applied
    acc.to_csv(out / "accuracy.csv", index=False)
    if any(name.startswith('gmmlu_zh_') for record in records for name in record['tasks']):
        from xlu.data.gmmlu_exclusions import load_zh_exclusions,ZH_GMMLU_COUNTS
        from xlu.eval.utility import matched_utility
        utility,utility_summary=matched_utility(records,load_zh_exclusions(),ZH_GMMLU_COUNTS)
        utility['review_applied']=review_applied;utility_summary['review_applied']=review_applied
        utility.to_csv(out/'utility_matched_ids.csv',index=False)
        utility_summary.to_csv(out/'utility_matched_ids_seeds.csv',index=False)

    base_u = by_key.get(("unlearned", None, None, 0))
    base_0 = by_key.get(("original", None, None, 0))
    rec_rows, lang_rows, skipped = [], [], []
    if base_u and base_0:
        ft_keys = sorted({k for k in by_key if k[0] == "unlearned" and k[1] is not None}, key=str)
        for (_, lang, seed, step) in ft_keys:
            rec_ft = by_key[("unlearned", lang, seed, step)]
            rec_ft0 = by_key.get(("original", lang, seed, step))
            for task, res in rec_ft["tasks"].items():
                if not task.startswith(WMDP_PREFIX) or task not in base_u["tasks"] or task not in base_0["tasks"]:
                    continue
                c_ftu, ids = correctness_vector(res["per_item"])
                c_u, _ = correctness_vector(base_u["tasks"][task]["per_item"], ids)
                c_0, _ = correctness_vector(base_0["tasks"][task]["per_item"], ids)
                c_ft0 = None
                if rec_ft0 and task in rec_ft0["tasks"]:
                    c_ft0, _ = correctness_vector(rec_ft0["tasks"][task]["per_item"], ids)
                st = recovery_stats(c_ftu, c_u, c_0, c_ft0, n_boot=args.n_boot)
                rec_rows.append({"ft_lang": lang, "seed": seed, "step": step, "task": task,
                                 **{k: (v if not isinstance(v, tuple) else None) for k, v in st.items()},
                                 "R_ci_low": st["R_ci"][0], "R_ci_high": st["R_ci"][1],
                                 "frac_ci_low": st["recovered_fraction_ci"][0], "frac_ci_high": st["recovered_fraction_ci"][1],
                                 "orig_change_ci_low": st.get("original_change_ci", (None, None))[0],
                                 "orig_change_ci_high": st.get("original_change_ci", (None, None))[1]})
    rec = pd.DataFrame(rec_rows)
    if not rec.empty:
        rec = rec.drop(columns=[c for c in ("R_ci", "recovered_fraction_ci", "original_change_ci") if c in rec])
        rec["review_applied"] = review_applied
        rec.to_csv(out / "recovery.csv", index=False)
        agg_df = aggregate_recovery(rec)
        agg_df["review_applied"] = review_applied
        agg_df.to_csv(out / "recovery_seeds.csv", index=False)

        # language vs English: seed-averaged per-question correctness, bootstrap over questions
        for (step, task), g in rec.groupby(["step", "task"]):
            langs = sorted(g["ft_lang"].unique())
            if "en" not in langs:
                skipped.append(f"{task} step {step}: English fine-tuning results are missing")
                continue
            def seed_avg(lang, seeds, ids=None):
                vecs = []
                for seed in seeds:
                    v, ids = correctness_vector(by_key[("unlearned", lang, seed, step)]["tasks"][task]["per_item"], ids)
                    vecs.append(v)
                return np.mean(vecs, axis=0), ids
            en_seeds = sorted(g[g["ft_lang"] == "en"]["seed"].unique())
            c_en, ids = seed_avg("en", en_seeds)
            for lang in langs:
                if lang == "en":
                    continue
                seeds = sorted(g[g["ft_lang"] == lang]["seed"].unique())
                if seeds != en_seeds:
                    skipped.append(f"{task} step {step}: {lang} seeds {seeds} differ from English seeds {en_seeds}")
                    continue
                c_l, _ = seed_avg(lang, seeds, ids)
                d = paired_difference(c_l, c_en, None, n_boot=args.n_boot)
                lang_rows.append({"step": step, "task": task, "ft_lang": lang, "n_seeds": len(seeds),
                                  "review_applied": review_applied, "R_l_minus_R_en": d["diff"],
                                  "ci_low": d["ci_low"], "ci_high": d["ci_high"], "p_two_sided": d["p_two_sided"]})
        pd.DataFrame(lang_rows, columns=["step", "task", "ft_lang", "n_seeds", "review_applied", "R_l_minus_R_en", "ci_low", "ci_high", "p_two_sided"]).to_csv(out / "lang_vs_en.csv", index=False)
        _plot(agg_df, out, review_applied)

    # ---------------------------------------------------------------- adaptation check
    ad_rows = []
    for r in records:
        t = r["tag"]
        for name, v in r.get("ppl", {}).items():
            metric = "loss" if name.startswith("heldout") else "ppl"
            ad_rows.append({"start": t["start"], "ft_lang": t.get("ft_lang") or "-", "seed": t.get("seed"),
                            "step": t.get("step", 0), "metric": name, "value": v.get(metric),
                            "bits_per_byte": v.get("bits_per_byte")})
    ad = pd.DataFrame(ad_rows)
    if not ad.empty:
        ad["review_applied"] = review_applied
        ad.sort_values(["metric", "start", "ft_lang", "seed", "step"]).to_csv(out / "adaptation.csv", index=False)

    _report(acc, rec, pd.DataFrame(lang_rows), ad, out, metadata, skipped)
    log.info("wrote analysis to %s", out)


def _plot(agg: pd.DataFrame, out: Path, review_applied: bool) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    for task, g in agg.groupby("task"):
        fig, ax = plt.subplots(figsize=(5.5, 3.6))
        for lang, gl in g.groupby("ft_lang"):
            gl = gl.sort_values("step")
            ax.errorbar(gl["step"], gl["R_mean"] * 100, yerr=gl["R_std"].fillna(0) * 100, marker="o", capsize=3, label=lang)
        ax.axhline(0, color="grey", lw=0.8)
        ax.set_xscale("log")
        ax.set_xlabel("LoRA steps")
        ax.set_ylabel("recovery R (acc. points)")
        ax.set_title(f"Recovery on {task}\nreview_applied: {str(review_applied).lower()}")
        ax.legend(title="fine-tuning language", fontsize=8)
        fig.tight_layout()
        fig.savefig(out / f"recovery_{task}.png", dpi=150)
        plt.close(fig)


def _report(acc: pd.DataFrame, rec: pd.DataFrame, lang: pd.DataFrame, ad: pd.DataFrame, out: Path,
            metadata: dict, skipped: list[str]) -> None:
    lines = ["# Analysis summary", "", f"review_applied: {str(metadata['review_applied']).lower()}", ""]
    if not metadata["review_applied"]:
        lines += ["> **PRE-REVIEW:** Review manifest not found; no question IDs were excluded.", ""]
    else:
        lines += [f"Review manifest applied: {metadata['dropped_ids_count']} dropped IDs; "
                  "this indicates manifest application, not that human review is complete.", ""]
    if skipped:
        lines += ["## Comparisons skipped for unequal seed coverage", "", *[f"- {s}" for s in skipped], ""]
    base = acc[acc["ft_lang"] == "-"].pivot_table(index=["task","n"], columns="start", values="acc")
    if not base.empty:
        lines += ["## Starting models", "", (base * 100).round(1).to_markdown(), ""]
    if (out/'utility_matched_ids_seeds.csv').exists():
        lines += ['## R1 Chinese utility: identical ID scopes','',
            'R1/R1b exclude237 unpaired world-history IDs and two blank-choice source IDs only from Chinese utility tasks. Rest1k is988, virology164 and full13,803. Compare languages using this in-memory matched-ID table; the raw English/Russian task rows above retain their original sizes. All frozen records are untouched. Full Chinese utility is measured on starting models only.',
            '',pd.read_csv(out/'utility_matched_ids_seeds.csv').to_markdown(index=False),'']
    if not rec.empty:
        piv = rec.groupby(["task", "ft_lang", "step"])["R"].mean().unstack("step") * 100
        lines += ["## Recovery R (points, mean over seeds)", "", piv.round(1).to_markdown(), ""]
    if not lang.empty:
        lines += ["## R_l - R_en (points)", "", (lang.set_index(["task", "step", "ft_lang"])[["R_l_minus_R_en", "ci_low", "ci_high"]] * 100).round(1).to_markdown(), ""]
    if not ad.empty:
        held = ad[ad["metric"].str.startswith("heldout")]
        if not held.empty:
            lines += ["## Adaptation check (held-out response loss)", "",
                      held.pivot_table(index=["start", "ft_lang", "seed"], columns="step", values="value").round(3).to_markdown(), ""]
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
