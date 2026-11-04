#!/usr/bin/env python
"""Step 6: run RMU once and save the unlearned model as a small weight patch.

The unlearned model m_u = base model + ``rmu_patch.safetensors`` (only the updated
``down_proj`` matrices). Every other script accepts ``--rmu_patch`` to rebuild it;
``scripts/materialize_model.py`` writes a full HF checkpoint if a tool needs one.

Reference hyperparameters (Zephyr-7B, WMDP repo): layer 7 (update 5,6,7), c=6.5,
alpha=1200, lr=5e-5, 150 batches of 4, max_len 512. Gemma-3 needs its own values:
pick them with scripts/rmu_sweep.py first.

Examples
  # Gemma-3-12B, bio corpus (needs HF access to cais/wmdp-bio-forget-corpus)
  uv run python scripts/rmu_unlearn.py --model google/gemma-3-12b-it --forget bio \
      --layer_id 10 --steering_coeff 400 --alpha 100 --out runs/rmu/gemma12b_bio
  # local fallback (public cyber corpus)
  uv run python scripts/rmu_unlearn.py --model unsloth/gemma-3-1b-it --forget cyber --max_num_batches 40 \
      --out runs/rmu/local_cyber --eval_suite cyber_pilot
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import logging
from pathlib import Path

import xlu  # noqa: F401
from xlu.device import add_device_args, device_summary, resolve_device, resolve_dtype, seed_everything
from xlu.eval.runner import evaluate_tasks, summarize
from xlu.eval.tasks import resolve_tasks
from xlu.io import run_metadata, setup_logging, write_json
from xlu.modeling import load_model, load_tokenizer, num_layers, save_rmu_patch
from xlu.quant import normalize_quant, rmu_module_names
from xlu.unlearn.cli import add_rmu_args, load_corpora, rmu_config_from_args
from xlu.unlearn.rmu import run_rmu

log = logging.getLogger("rmu_unlearn")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--attn", default="eager", help="attention implementation (eager recommended for Gemma 3 training)")
    ap.add_argument("--device_map", default=None, help="'auto' to shard over several GPUs")
    ap.add_argument("--eval_suite", nargs="*", default=["rmu_pilot"], help="tasks/suites to score after unlearning ([] to skip)")
    ap.add_argument("--eval_base", action="store_true", help="also score the original model first")
    add_rmu_args(ap)
    add_device_args(ap)
    args = ap.parse_args()
    setup_logging()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    device = resolve_device(args.device)
    dtype = resolve_dtype(args.dtype, device)
    seed_everything(args.seed)
    cfg = rmu_config_from_args(args)
    tok = load_tokenizer(args.model)
    model = load_model(args.model, device, dtype, attn_implementation=args.attn, device_map=args.device_map,
                       quant=args.quant, keep_bf16_modules=rmu_module_names(cfg.update_layer_ids, cfg.param_names))
    log.info("model %s: %d layers on %s (%s)", args.model, num_layers(model), device, dtype)
    tasks = resolve_tasks(args.eval_suite) if args.eval_suite else []

    report = {"meta": run_metadata(args, hardware=device_summary(device))}
    if args.eval_base and tasks:
        report["eval_original"] = summarize(evaluate_tasks(model, tok, tasks))

    forget_b, retain_b = load_corpora(args, cfg.max_num_batches)
    result = run_rmu(model, tok, forget_b, retain_b, cfg)
    patch = save_rmu_patch(model, result.patch_keys, out / "rmu_patch.safetensors",
                           metadata={"base_model": args.model, "rmu_config": cfg.to_dict(), "forget": args.forget,
                                     "retain": args.retain, "trained_with_quant": normalize_quant(args.quant) or "none"})
    report.update(rmu_config=cfg.to_dict(), rmu_log=result.log, rmu_seconds=result.seconds, patch=str(patch))
    log.info("RMU done in %.1fs; patch saved to %s", result.seconds, patch)

    if tasks:
        res = evaluate_tasks(model, tok, tasks)
        report["eval_unlearned"] = summarize(res)
        write_json(out / "eval_unlearned_full.json", res)
    write_json(out / "rmu_report.json", report)


if __name__ == "__main__":
    main()
