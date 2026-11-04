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
from xlu.io import write_json

GATED = {
    "google/gemma-3-12b-it": "model",
    "google/gemma-3-4b-it": "model",
    "cais/wmdp-bio-forget-corpus": "dataset",
    "openlanguagedata/flores_plus": "dataset",
}


def probe_repo_access(api, repo: str, kind: str) -> dict:
    """HEAD a real protected file: public repo metadata alone does not prove access."""
    from huggingface_hub import get_hf_file_metadata, hf_hub_url

    repo_type = "dataset" if kind == "dataset" else "model"
    if kind == "model":
        filename = "config.json"
    else:
        files = api.list_repo_files(repo, repo_type=repo_type)
        candidates = sorted(f for f in files if f.endswith((".parquet", ".jsonl", ".arrow", ".txt", ".csv", ".tsv"))
                            and not f.rsplit("/", 1)[-1].lower().startswith(("readme", "license")))
        if not candidates:
            raise ValueError("no dataset payload file available for access probe")
        filename = candidates[0]
    metadata = get_hf_file_metadata(hf_hub_url(repo, filename, repo_type=repo_type), token=True)
    return {"accessible": True, "probe": "file_head", "bytes": metadata.size}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", nargs="*", default=[])
    ap.add_argument("--device", default="auto")
    ap.add_argument("--out", default=None, help="optional machine-readable environment report")
    ap.add_argument("--check_flores", action="store_true", help="download/check the actual public FLORES evaluation source")
    args = ap.parse_args()

    dev = resolve_device(args.device)
    report = {"hardware": device_summary(dev), "packages": {}, "repo_access": {}}
    print("device:", json.dumps(report["hardware"], indent=2))
    print("auto dtype:", resolve_dtype("auto", dev))
    hints = {"lm_eval": "  (uv sync --extra eval)", "bitsandbytes": "  (QLoRA only: uv sync --extra quant, CUDA)"}
    for pkg in ("transformers", "peft", "datasets", "accelerate", "lm_eval", "bitsandbytes", "safetensors", "sentencepiece"):
        try:
            mod = importlib.import_module(pkg)
            report["packages"][pkg] = getattr(mod, "__version__", "?")
            print(f"{pkg:14s} {report['packages'][pkg]}")
        except Exception:  # noqa: BLE001 - bitsandbytes can raise non-ImportErrors without CUDA
            report["packages"][pkg] = None
            print(f"{pkg:14s} NOT AVAILABLE" + hints.get(pkg, ""))
    if dev.type == "cuda":
        major, minor = torch.cuda.get_device_capability()
        report["hardware"].update(compute_capability=f"{major}.{minor}", bf16=torch.cuda.is_bf16_supported())
        print(f"compute capability {major}.{minor}: bf16 supported={report['hardware']['bf16']}")

    try:
        from huggingface_hub import HfApi

        api = HfApi()
        who = api.whoami()
        report["hf_logged_in"] = True
        print("HF login:", who.get("name"))
    except Exception as e:  # noqa: BLE001
        api, who = None, None
        report["hf_logged_in"] = False
        print("HF login: none (run `uv run hf auth login`)", type(e).__name__)
    if api is not None and who is not None:
        for repo, kind in GATED.items():
            try:
                status = probe_repo_access(api, repo, kind)
            except Exception as e:  # noqa: BLE001
                status = {"accessible": False, "error": type(e).__name__}
            report["repo_access"][repo] = status
            print(f"  {repo:36s} {status}")

    if args.check_flores:
        from xlu.data.flores import FLORES_URL, load_flores

        try:
            counts = {lang: len(load_flores(lang)) for lang in ("en", "ru", "uz_latn", "uz_cyrl")}
            report["flores_public"] = {"source": FLORES_URL, "accessible": True, "devtest_counts": counts}
        except Exception as e:  # noqa: BLE001 - report connectivity without printing source text
            report["flores_public"] = {"source": FLORES_URL, "accessible": False, "error": type(e).__name__}
        print("FLORES evaluation source:", report["flores_public"])

    # Save the access report even when a requested model config subsequently fails.
    if args.out:
        write_json(args.out, report)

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
