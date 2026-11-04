#!/usr/bin/env python
"""Print decoder-layer paths and the regexes RMU / LoRA / OpenUnlearning need.

Builds the model on the meta device from its config only (no weight download).

Example
  uv run python scripts/print_module_names.py --model google/gemma-3-12b-it --layer 10
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import re

import torch

import xlu  # noqa: F401
from xlu.modeling import get_decoder_layers, text_config


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--layer", type=int, default=None)
    args = ap.parse_args()
    from transformers import AutoConfig, AutoModelForCausalLM

    cfg = AutoConfig.from_pretrained(args.model)
    with torch.device("meta"):
        model = AutoModelForCausalLM.from_config(cfg)
    name, layers = get_decoder_layers(model)
    tcfg = text_config(model)
    print(f"class={type(model).__name__} model_type={cfg.model_type}")
    print(f"decoder layers: {name} (n={len(layers)}, hidden={tcfg.hidden_size})")
    print("layer 0 parameters (order matters for the reference --param_ids!):")
    for i, (pname, p) in enumerate(layers[0].named_parameters()):
        print(f"  [{i}] {pname} {tuple(p.shape)}")
    L = args.layer if args.layer is not None else round(0.22 * len(layers))  # Zephyr: layer 7 of 32
    esc = re.escape(name)
    print(f"\nRMU layer suggestion (~22% depth like Zephyr's 7/32): {L}")
    print(f"OpenUnlearning module_regex:            {esc}\\.{L}")
    print(f"OpenUnlearning trainable_params_regex:  {esc}\\.({L-2}|{L-1}|{L})\\.mlp\\.down_proj\\.weight")


if __name__ == "__main__":
    main()
