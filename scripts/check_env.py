#!/usr/bin/env python
"""Step 0: print device / library / data-access status (run on every new machine).

Example
  uv run python scripts/check_env.py --models google/gemma-3-12b-it unsloth/gemma-3-1b-it
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import importlib
import json

import torch

import xlu  # noqa: F401
from xlu.device import device_summary, resolve_device, resolve_dtype

GATED = {
    "google/gemma-3-12b-it": "model",
    "google/gemma-3-4b-it": "model",
    "cais/wmdp-bio-forget-corpus": "dataset",
    "openlanguagedata/flores_plus": "dataset",
}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", nargs="*", default=[])
    ap.add_argument("--device", default="auto")
    args = ap.parse_args()

    dev = resolve_device(args.device)
    print("device:", json.dumps(device_summary(dev), indent=2))
    print("auto dtype:", resolve_dtype("auto", dev))
    hints = {"lm_eval": "  (uv sync --extra eval)", "bitsandbytes": "  (QLoRA only: uv sync --extra quant, CUDA)"}
    for pkg in ("transformers", "peft", "datasets", "accelerate", "lm_eval", "bitsandbytes", "safetensors", "sentencepiece"):
        try:
            mod = importlib.import_module(pkg)
            print(f"{pkg:14s} {getattr(mod, '__version__', '?')}")
        except Exception:  # noqa: BLE001 - bitsandbytes can raise non-ImportErrors without CUDA
            print(f"{pkg:14s} NOT AVAILABLE" + hints.get(pkg, ""))
    if dev.type == "cuda":
        major, minor = torch.cuda.get_device_capability()
        print(f"compute capability {major}.{minor}: bf16 {'OK' if major >= 8 else 'NOT supported (avoid for Gemma 3)'}")

    try:
        from huggingface_hub import HfApi

        api = HfApi()
        who = api.whoami()
        print("HF login:", who.get("name"))
    except Exception as e:  # noqa: BLE001
        api, who = None, None
        print("HF login: none (run `uv run hf auth login`)", type(e).__name__)
    if api is not None and who is not None:
        for repo, kind in GATED.items():
            try:
                (api.model_info if kind == "model" else api.dataset_info)(repo, files_metadata=False)
                ok = True
                if kind == "dataset":
                    api.list_repo_files(repo, repo_type="dataset")
            except Exception as e:  # noqa: BLE001
                ok = f"no access ({type(e).__name__})"
            print(f"  {repo:36s} {ok}")

    for name in args.models:
        from transformers import AutoConfig

        cfg = AutoConfig.from_pretrained(name)
        text = cfg.get_text_config() if hasattr(cfg, "get_text_config") else cfg
        print(f"{name}: type={cfg.model_type} layers={text.num_hidden_layers} hidden={text.hidden_size}")
    if dev.type == "mps":
        x = torch.randn(256, 256, device=dev, dtype=resolve_dtype("auto", dev))
        print("MPS matmul ok:", bool(torch.isfinite(x @ x).all()))


if __name__ == "__main__":
    main()
