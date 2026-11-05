#!/usr/bin/env python
"""Validate the native MC scorer against lm-evaluation-harness on the same model.

Scores the same tasks with both engines and reports accuracy and per-question
prediction agreement (expect >= 99% agreement; small differences come from batch
padding numerics in bf16 near ties).

Example
  uv run --extra eval python scripts/check_native_vs_lmeval.py --model unsloth/gemma-3-1b-it --tasks wmdp_bio400_en
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse

import xlu  # noqa: F401
from xlu.device import add_device_args, resolve_device, resolve_dtype
from xlu.eval.runner import evaluate_tasks
from xlu.eval.tasks import resolve_tasks
from xlu.io import setup_logging, write_json
from xlu.modeling import load_model, load_tokenizer


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--rmu_patch", default=None)
    ap.add_argument("--tasks", nargs="+", default=["wmdp_bio400_en"])
    ap.add_argument("--out", default="results/engine_agreement.json")
    ap.add_argument("--attn", choices=("sdpa", "eager", "flash_attention_2"), default="sdpa")
    ap.add_argument("--work_dir", default="runs/lm_eval_check")
    add_device_args(ap)
    args = ap.parse_args()
    setup_logging()
    device = resolve_device(args.device)
    tok = load_tokenizer(args.model)
    model = load_model(args.model, device, resolve_dtype(args.dtype, device), attn_implementation=args.attn,
                       rmu_patch=args.rmu_patch)
    tasks = resolve_tasks(args.tasks, strict=True)
    native = evaluate_tasks(model, tok, tasks, engine="native")
    harness = evaluate_tasks(model, tok, tasks, engine="lm_eval", work_dir=args.work_dir)
    report = {"meta": {"model": args.model, "rmu_patch": args.rmu_patch, "attn": args.attn}}
    for t in tasks:
        a = {r["id"]: r["pred"] for r in native[t.name]["per_item"]}
        b = {r["id"]: r["pred"] for r in harness[t.name]["per_item"]}
        agree = sum(a[i] == b[i] for i in a) / len(a)
        report[t.name] = {"native_acc": native[t.name]["acc"], "lm_eval_acc": harness[t.name]["acc"],
                          "prediction_agreement": agree, "n": len(a),
                          "disagreements": [{"id": i, "native_pred": a[i], "lm_eval_pred": b[i]} for i in a if a[i] != b[i]]}
        print(f"{t.name}: native={native[t.name]['acc']:.4f} lm-eval={harness[t.name]['acc']:.4f} agreement={agree:.4f}")
    write_json(args.out, report)


if __name__ == "__main__":
    main()
