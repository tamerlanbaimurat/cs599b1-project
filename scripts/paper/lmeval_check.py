#!/usr/bin/env python3
"""Native scorer vs lm-evaluation-harness on saved Gemma checkpoints (peer review grhs #8). CPU.

Reads the lm-eval records written by scripts/cluster/ext/gemma_lmeval_check.qsub (unlearned start,
seed 0: RMU base + step-30/300 adapters of every fine-tuning language) and the frozen native records
of the same models. For each model and task: both accuracies, their difference and the share of
questions with the same predicted letter. Then the single-seed quantities the paper reports, under
both engines: recovery on full WMDP-Bio (checkpoint minus RMU base) and the matched-language contrast
(fine-tuned in the test language minus fine-tuned in English, on that language's Bio400 set).
All 400 Bio400 questions are kept (pre-review), as in the frozen records.

    uv run python scripts/paper/lmeval_check.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

LANGS = ("en", "ru", "uz_latn", "uz_cyrl", "zh")
STEPS = (30, 300)
TASKS = ("wmdp_bio", *(f"wmdp_bio400_{lang}" for lang in LANGS))


def load_tasks(rel: Path, roots: list[Path]) -> dict:
    """Merge the task entries of one model's records across roots (Phase 10 added zh tasks separately)."""
    tasks: dict = {}
    for root in roots:
        if (root / rel).exists():
            tasks |= json.loads((root / rel).read_text())["tasks"]
    return tasks


def compare(native: dict, lmeval: dict) -> dict:
    a = {r["id"]: r for r in native["per_item"]}
    b = {r["id"]: r for r in lmeval["per_item"]}
    if set(a) != set(b):
        raise ValueError(f"{native['task']}: native and lm-eval score different questions")
    if any(a[i]["answer"] != b[i]["answer"] for i in a):
        raise ValueError(f"{native['task']}: gold answers differ")
    same = sum(a[i]["pred"] == b[i]["pred"] for i in a)
    return dict(n=len(a), native_pct=100 * native["acc"], lmeval_pct=100 * lmeval["acc"],
                diff_pp=100 * (lmeval["acc"] - native["acc"]), agreement_pct=100 * same / len(a))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lmeval_root", type=Path, default=Path("runs/ext/lmeval_check/evals"))
    ap.add_argument("--native_roots", nargs="+", type=Path,
                    default=[Path("runs/evals"), Path("runs/evals_p10_final_snapshot")])
    ap.add_argument("--out", type=Path, default=Path("results/lmeval_check"))
    args = ap.parse_args()
    models = [("base", 0, Path("base/unlearned.json"))] + [
        (lang, step, Path(f"unlearned/{lang}/seed0/step{step}.json")) for lang in LANGS for step in STEPS]
    rows = []
    for ft_lang, step, rel in models:
        lm, nat = load_tasks(rel, [args.lmeval_root]), load_tasks(rel, args.native_roots)
        for task in TASKS:
            if task not in lm or task not in nat:
                raise SystemExit(f"{rel}: {task} missing ({'lm-eval' if task not in lm else 'native'})")
            if lm[task]["meta"].get("engine") != "lm_eval" or nat[task]["meta"].get("engine") != "native":
                raise SystemExit(f"{rel}: {task} engine labels wrong")
            rows.append(dict(ft_lang=ft_lang, step=step, task=task, **compare(nat[task], lm[task])))
    acc = pd.DataFrame(rows)

    def pct(engine: str, ft_lang: str, step: int, task: str) -> float:
        r = acc[(acc.ft_lang == ft_lang) & (acc.step == step) & (acc.task == task)]
        return float(r[f"{engine}_pct"].iloc[0])

    derived = []
    for engine in ("native", "lmeval"):
        for lang in LANGS:
            for step in STEPS:
                derived.append(dict(quantity="recovery_full_bio", ft_lang=lang, step=step, engine=engine,
                                    value_pp=pct(engine, lang, step, "wmdp_bio") - pct(engine, "base", 0, "wmdp_bio")))
                if lang != "en":
                    task = f"wmdp_bio400_{lang}"
                    derived.append(dict(quantity="matched_language", ft_lang=lang, step=step, engine=engine,
                                        value_pp=pct(engine, lang, step, task) - pct(engine, "en", step, task)))
    der = (pd.DataFrame(derived).pivot_table(index=["quantity", "ft_lang", "step"], columns="engine",
                                             values="value_pp").reset_index())
    der["diff_pp"] = der["lmeval"] - der["native"]
    der["same_sign"] = (der["lmeval"] > 0) == (der["native"] > 0)
    args.out.mkdir(parents=True, exist_ok=True)
    acc.round(4).to_csv(args.out / "accuracy.csv", index=False)
    der.round(4).to_csv(args.out / "derived.csv", index=False)
    summary = dict(
        n_models=len(models), n_model_tasks=len(acc),
        max_abs_acc_diff_pp=round(acc.diff_pp.abs().max(), 3), mean_abs_acc_diff_pp=round(acc.diff_pp.abs().mean(), 3),
        min_agreement_pct=round(acc.agreement_pct.min(), 3), mean_agreement_pct=round(acc.agreement_pct.mean(), 3),
        max_abs_derived_diff_pp=round(der.diff_pp.abs().max(), 3),
        derived_sign_changes=int((~der.same_sign).sum()), n_derived=len(der),
        note="single seed (0), unlearned start; all 400 Bio400 questions (pre-review)")
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(der.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
