#!/usr/bin/env python
"""Write a full HF checkpoint for base model + RMU patch (+ optionally merged LoRA adapter).

Only needed for external tools that load models by path (lm-eval CLI, OpenUnlearning
eval, vLLM). Our own scripts rebuild m_u from the patch on the fly.

Example
  uv run python scripts/materialize_model.py --model google/gemma-3-12b-it \
      --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors --out runs/models/gemma12b_rmu
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse

import torch

import xlu  # noqa: F401
from xlu.device import resolve_dtype
from xlu.modeling import load_model, load_tokenizer


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--rmu_patch", default=None)
    ap.add_argument("--adapter", default=None, help="LoRA adapter to merge into the weights")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dtype", default="bf16")
    args = ap.parse_args()

    cpu = torch.device("cpu")
    model = load_model(args.model, cpu, resolve_dtype(args.dtype, cpu), rmu_patch=args.rmu_patch)
    if args.adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, args.adapter).merge_and_unload()
    model.save_pretrained(args.out, safe_serialization=True)
    load_tokenizer(args.model).save_pretrained(args.out)
    print(f"saved to {args.out}")


if __name__ == "__main__":
    main()
