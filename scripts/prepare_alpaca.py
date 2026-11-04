#!/usr/bin/env python
"""Step 1: filter Alpaca and sample the fixed English train / held-out sets.

Outputs
  data/alpaca/en/train.jsonl, data/alpaca/en/heldout.jsonl
  data/manifests/alpaca_ids.json        (ids + filter stats; committed for reproducibility)

Example
  uv run python scripts/prepare_alpaca.py --n_train 1000 --n_heldout 200
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import logging

import xlu  # noqa: F401  (sets env defaults)
from xlu.constants import DATA_DIR, MANIFEST_DIR, N_ALPACA_HELDOUT, N_ALPACA_TRAIN, SUBSET_SEED
from xlu.data.alpaca import filter_rows, load_alpaca_rows, sample_split
from xlu.io import run_metadata, setup_logging, write_json, write_jsonl

log = logging.getLogger("prepare_alpaca")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n_train", type=int, default=N_ALPACA_TRAIN)
    ap.add_argument("--n_heldout", type=int, default=N_ALPACA_HELDOUT)
    ap.add_argument("--seed", type=int, default=SUBSET_SEED)
    ap.add_argument("--max_output_words", type=int, default=200)
    ap.add_argument("--max_total_words", type=int, default=300)
    ap.add_argument("--out_dir", default=str(DATA_DIR / "alpaca"))
    ap.add_argument("--manifest", default=str(MANIFEST_DIR / "alpaca_ids.json"))
    args = ap.parse_args()
    setup_logging()

    rows = load_alpaca_rows()
    kept, stats = filter_rows(rows, args.max_output_words, args.max_total_words)
    log.info("kept %d / %d Alpaca rows", stats["n_kept"], stats["n_input"])
    for reason, count in stats["reason_counts"].items():
        log.info("  rejected by %-20s %6d", reason, count)
    train, heldout = sample_split(kept, args.n_train, args.n_heldout, args.seed)
    write_jsonl(f"{args.out_dir}/en/train.jsonl", train)
    write_jsonl(f"{args.out_dir}/en/heldout.jsonl", heldout)
    write_json(
        args.manifest,
        {"filter_stats": stats, "train_ids": [r["id"] for r in train], "heldout_ids": [r["id"] for r in heldout],
         "meta": run_metadata(args)},
    )
    log.info("wrote %d train + %d held-out English rows to %s/en", len(train), len(heldout), args.out_dir)


if __name__ == "__main__":
    main()
