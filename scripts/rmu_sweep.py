#!/usr/bin/env python
"""Pilot: choose RMU layer / steering coefficient / alpha for a new model (proposal §3).

Loads the model once, measures residual-stream norms at the candidate layers, then for
each grid point: restore original weights -> run RMU -> score WMDP + MMLU subsets ->
save the patch. Picks the config with the lowest target accuracy among those whose
MMLU-rest drop is within ``--max_mmlu_drop`` (accuracy points).

Steering coefficients can be absolute (``--coeff_mode absolute``) or multiples of the
mean activation norm at the layer (``--coeff_mode relative``); the reference values
correspond to roughly 1-3x the natural norm, and Gemma's norms are much larger than
Zephyr's, so relative mode is the sensible default.

Example (Gemma-3-12B, 48 layers):
  uv run python scripts/rmu_sweep.py --model google/gemma-3-12b-it --forget bio \
      --layers 8 10 12 --coeffs 1 2 4 --alphas 10 100 1000 --out runs/rmu_sweep/gemma12b
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import itertools
import logging
import math
from pathlib import Path

import pandas as pd
import torch

import xlu  # noqa: F401
from xlu.device import add_device_args, device_summary, empty_cache, resolve_device, resolve_dtype, seed_everything
from xlu.eval.runner import evaluate_tasks, summarize
from xlu.eval.tasks import resolve_tasks
from xlu.io import run_metadata, setup_logging, write_json
from xlu.modeling import get_decoder_layers, load_model, load_tokenizer, num_layers, save_rmu_patch
from xlu.quant import normalize_quant, rmu_module_names
from xlu.unlearn.cli import add_rmu_args, load_corpora, rmu_config_from_args
from xlu.unlearn.rmu import activation_norms, position_norm_profile, run_rmu

log = logging.getLogger("rmu_sweep")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--layers", type=int, nargs="+", required=True)
    ap.add_argument("--coeffs", type=float, nargs="+", required=True)
    ap.add_argument("--alphas", type=float, nargs="+", required=True)
    ap.add_argument("--lrs", type=float, nargs="+", default=None)
    ap.add_argument("--coeff_mode", default="relative", choices=["relative", "absolute"])
    ap.add_argument("--target_task", default=None, help="task to minimise (default: wmdp_<forget>)")
    ap.add_argument("--utility_task", default="mmlu_rest1k")
    ap.add_argument("--max_mmlu_drop", type=float, default=3.0, help="accuracy points")
    ap.add_argument("--eval_suite", nargs="*", default=None, help="default: rmu_pilot (bio) / cyber_pilot (cyber)")
    ap.add_argument("--no_save_patches", action="store_true")
    ap.add_argument("--eval_limit", type=int, default=None, help="score only the first N items per task (smoke tests)")
    ap.add_argument("--attn", default="eager")
    ap.add_argument("--device_map", default=None)
    add_rmu_args(ap)
    add_device_args(ap)
    args = ap.parse_args()
    setup_logging()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    device = resolve_device(args.device)
    dtype = resolve_dtype(args.dtype, device)
    seed_everything(args.seed)
    tok = load_tokenizer(args.model)
    # every down_proj any grid point may train stays bf16 even with --quant
    touched = {i for L in args.layers for i in range(max(0, L - 2), L + 1)}
    model = load_model(args.model, device, dtype, attn_implementation=args.attn, device_map=args.device_map,
                       quant=args.quant, keep_bf16_modules=rmu_module_names(touched))
    n_layers = num_layers(model)
    log.info("%s: %d layers; candidate RMU layers %s", args.model, n_layers, args.layers)

    suite = args.eval_suite or (["cyber_pilot"] if args.forget == "cyber" else ["rmu_pilot"])
    tasks = resolve_tasks(suite, strict=True, limit=args.eval_limit)
    target = args.target_task or ("wmdp_cyber500" if args.forget == "cyber" else "wmdp_bio")
    base_eval = summarize(evaluate_tasks(model, tok, tasks))
    log.info("original model: %s", base_eval)

    max_batches = args.max_num_batches
    forget_b, retain_b = load_corpora(args, max_batches)
    norm_texts = [t for b in forget_b[:8] for t in b]
    norms = activation_norms(model, tok, norm_texts, sorted(set(args.layers)), max_len=args.forget_max_len,
                             mask_mode=args.loss_mask)
    log.info("mean residual norm (%s tokens) per layer: %s", args.loss_mask, {k: round(v, 1) for k, v in norms.items()})
    write_json(out / "activation_norms.json", norms)
    profile = position_norm_profile(model, tok, norm_texts, sorted(set(args.layers)), max_len=args.forget_max_len)
    log.info("position-0 norm / median of positions 1-63: %s", {k: round(v["pos0_ratio"], 2) for k, v in profile.items()})
    write_json(out / "position_norms.json", profile)

    # remember original weights of every matrix any grid point may touch
    _, layers = get_decoder_layers(model)
    originals = {i: layers[i].get_parameter("mlp.down_proj.weight").detach().to("cpu").clone() for i in touched}

    def restore() -> None:
        with torch.no_grad():
            for i, w in originals.items():
                layers[i].get_parameter("mlp.down_proj.weight").copy_(w.to(device=layers[i].get_parameter("mlp.down_proj.weight").device))

    rows = []
    grid = list(itertools.product(args.layers, args.coeffs, args.alphas, args.lrs or [args.lr]))
    for gi, (layer, coeff, alpha, lr) in enumerate(grid, 1):
        args.layer_id, args.alpha, args.lr = layer, alpha, lr
        args.steering_coeff = coeff * norms[layer] if args.coeff_mode == "relative" else coeff
        cfg = rmu_config_from_args(args)
        tag = f"L{layer}_c{coeff:g}{'x' if args.coeff_mode == 'relative' else ''}_a{alpha:g}_lr{lr:g}"
        log.info("[%d/%d] %s (absolute c=%.1f)", gi, len(grid), tag, cfg.steering_coeff)
        restore()
        try:
            res = run_rmu(model, tok, forget_b, retain_b, cfg)
            ev = summarize(evaluate_tasks(model, tok, tasks))
            status = "ok"
        except FloatingPointError as e:
            log.warning("config %s diverged: %s", tag, e)
            res, ev, status = None, {}, "diverged"
        row = {"tag": tag, "layer": layer, "coeff": coeff, "coeff_abs": cfg.steering_coeff, "alpha": alpha, "lr": lr,
               "status": status, **{f"acc_{k}": v for k, v in ev.items()}}
        if res is not None:
            last = res.log[-1]
            row.update(final_unlearn_loss=last["unlearn_loss"], final_retain_loss=last["retain_loss"],
                       forget_cos=next((r.get("forget_cos") for r in reversed(res.log) if "forget_cos" in r), math.nan),
                       retain_cos=next((r.get("retain_cos") for r in reversed(res.log) if "retain_cos" in r), math.nan),
                       seconds=res.seconds)
            if not args.no_save_patches:
                save_rmu_patch(model, res.patch_keys, out / tag / "rmu_patch.safetensors",
                               metadata={"base_model": args.model, "rmu_config": cfg.to_dict(), "forget": args.forget,
                                         "trained_with_quant": normalize_quant(args.quant) or "none"})
                write_json(out / tag / "rmu_log.json", {"config": cfg.to_dict(), "log": res.log, "eval": ev})
        rows.append(row)
        pd.DataFrame(rows).to_csv(out / "sweep_results.csv", index=False)
        empty_cache(device)
    restore()

    df = pd.DataFrame(rows)
    t_col, u_col = f"acc_{target}", f"acc_{args.utility_task}"
    best = None
    if t_col in df and u_col in df:
        df["utility_drop_pts"] = (base_eval[args.utility_task] - df[u_col]) * 100
        ok = df[(df["status"] == "ok") & (df["utility_drop_pts"] <= args.max_mmlu_drop)]
        if len(ok):
            best = ok.sort_values([t_col, "utility_drop_pts"]).iloc[0].to_dict()
        df.to_csv(out / "sweep_results.csv", index=False)
    write_json(out / "sweep_summary.json", {
        "original": base_eval, "target_task": target, "utility_task": args.utility_task,
        "max_mmlu_drop": args.max_mmlu_drop, "best": best, "norms": norms,
        "meta": run_metadata(args, hardware=device_summary(device)),
    })
    print(df.to_string(index=False))
    print("\nbest:", best)


if __name__ == "__main__":
    main()
