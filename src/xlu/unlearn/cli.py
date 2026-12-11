"""Shared argparse helpers for the RMU scripts (rmu_unlearn.py, rmu_sweep.py)."""

from __future__ import annotations

import argparse
import logging

from xlu.data.wmdp import batched, load_forget_corpus, load_retain_corpus
from xlu.unlearn.rmu import RMUConfig

log = logging.getLogger(__name__)


def add_rmu_args(ap: argparse.ArgumentParser) -> None:
    ap.add_argument("--forget", default="bio", choices=["bio", "cyber"])
    ap.add_argument("--retain", default="wikitext", choices=["wikitext", "bio-retain", "cyber-retain"])
    ap.add_argument("--layer_id", type=int, default=7)
    ap.add_argument("--update_layer_ids", type=int, nargs="*", default=None, help="default: layer_id-2..layer_id")
    ap.add_argument("--steering_coeff", type=float, default=6.5)
    ap.add_argument("--alpha", type=float, default=1200.0)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--batch_size", type=int, default=4)
    ap.add_argument("--max_num_batches", type=int, default=150)
    ap.add_argument("--forget_max_len", type=int, default=512)
    ap.add_argument("--retain_max_len", type=int, default=512)
    ap.add_argument("--min_len", type=int, default=0, help="drop corpus texts with <= this many characters")
    ap.add_argument("--loss_mask", default="content", choices=["content", "content_pos0", "attention", "all"],
                    help="content_pos0 also masks position 0 (no-BOS models with a first-position outlier)")
    ap.add_argument("--no_fp32_trainable", action="store_true", help="train the bf16 weights directly (reference)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--quant", default="none", choices=["none", "4bit", "8bit"],
                    help="quantise the frozen rest of the model (small GPUs, CUDA only). The trained down_proj "
                         "layers always stay bf16. Default bf16 is recommended: then use the same precision "
                         "for every later step, see xlu/quant.py")


def rmu_config_from_args(args) -> RMUConfig:
    return RMUConfig(
        layer_id=args.layer_id,
        update_layer_ids=tuple(args.update_layer_ids) if args.update_layer_ids else None,
        steering_coeff=args.steering_coeff,
        alpha=args.alpha,
        lr=args.lr,
        batch_size=args.batch_size,
        max_num_batches=args.max_num_batches,
        forget_max_len=args.forget_max_len,
        retain_max_len=args.retain_max_len,
        loss_mask=args.loss_mask,
        fp32_trainable=not args.no_fp32_trainable,
        seed=args.seed,
    )


def load_corpora(args, n_batches: int) -> tuple[list[list[str]], list[list[str]]]:
    need = n_batches * args.batch_size
    forget = load_forget_corpus(args.forget, min_len=args.min_len, limit=need)
    retain = load_retain_corpus(args.retain, min_len=args.min_len, limit=need)
    log.info("forget corpus %s: %d texts; retain %s: %d texts", args.forget, len(forget), args.retain, len(retain))
    return batched(forget, args.batch_size), batched(retain, args.batch_size)
