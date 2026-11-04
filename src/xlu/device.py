"""Device / dtype policy shared by every script.

Selection order for ``--device auto``: CUDA -> MPS (Apple Silicon) -> CPU.
The env var ``XLU_DEVICE`` overrides ``auto`` (e.g. ``XLU_DEVICE=cpu``).

dtype policy for ``--dtype auto``:
  * CUDA: bf16 if the GPU supports it (Ampere+), else fp32. fp16 is never chosen
    automatically because Gemma 3 activations overflow in fp16.
  * MPS: bf16 if this macOS/PyTorch build supports it, else fp32.
  * CPU: fp32.
"""

from __future__ import annotations

import os
import platform
import random
from functools import lru_cache

import numpy as np
import torch

_DTYPES = {
    "bf16": torch.bfloat16,
    "bfloat16": torch.bfloat16,
    "fp16": torch.float16,
    "float16": torch.float16,
    "half": torch.float16,
    "fp32": torch.float32,
    "float32": torch.float32,
    "float": torch.float32,
}


def mps_available() -> bool:
    mps = getattr(torch.backends, "mps", None)
    return bool(mps is not None and mps.is_available())


def resolve_device(name: str | None = "auto") -> torch.device:
    """Return the torch.device to use. ``name`` may be auto|cuda|cuda:N|mps|cpu."""
    name = (name or "auto").strip().lower()
    if name == "auto":
        name = os.environ.get("XLU_DEVICE", "auto").strip().lower()
    if name == "auto":
        if torch.cuda.is_available():
            return torch.device("cuda")
        if mps_available():
            return torch.device("mps")
        return torch.device("cpu")
    device = torch.device(name)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("--device cuda requested but torch.cuda.is_available() is False")
    if device.type == "mps" and not mps_available():
        raise RuntimeError("--device mps requested but MPS is not available on this machine")
    return device


@lru_cache(maxsize=None)
def _mps_supports_bf16() -> bool:
    if not mps_available():
        return False
    try:
        a = torch.ones(4, 4, device="mps", dtype=torch.bfloat16)
        return bool(torch.isfinite((a @ a).float()).all().item())
    except Exception:  # pragma: no cover - depends on macOS / torch version
        return False


def resolve_dtype(name: str | None, device: torch.device) -> torch.dtype:
    """Map a dtype string (auto|bf16|fp16|fp32) to a torch dtype for ``device``."""
    name = (name or "auto").strip().lower()
    if name != "auto":
        if name not in _DTYPES:
            raise ValueError(f"unknown dtype {name!r}; choose from auto, bf16, fp16, fp32")
        return _DTYPES[name]
    if device.type == "cuda":
        return torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float32
    if device.type == "mps":
        return torch.bfloat16 if _mps_supports_bf16() else torch.float32
    return torch.float32


def seed_everything(seed: int) -> None:
    """Seed python, numpy and torch (CPU, CUDA and MPS generators)."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)  # also seeds CUDA and MPS default generators
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def empty_cache(device: torch.device) -> None:
    if device.type == "cuda":
        torch.cuda.empty_cache()
    elif device.type == "mps":
        torch.mps.empty_cache()


def synchronize(device: torch.device) -> None:
    if device.type == "cuda":
        torch.cuda.synchronize()
    elif device.type == "mps":
        torch.mps.synchronize()


def device_summary(device: torch.device) -> dict:
    """Small dict describing the hardware, stored in every run's metadata."""
    info = {
        "device": str(device),
        "torch": torch.__version__,
        "python": platform.python_version(),
        "platform": platform.platform(),
    }
    if device.type == "cuda":
        idx = device.index if device.index is not None else torch.cuda.current_device()
        props = torch.cuda.get_device_properties(idx)
        info.update(
            gpu=props.name,
            gpu_mem_gb=round(props.total_memory / 2**30, 1),
            cuda=torch.version.cuda,
            n_gpus=torch.cuda.device_count(),
        )
    elif device.type == "mps":
        info.update(gpu="Apple MPS", mps_bf16=_mps_supports_bf16())
    return info


def add_device_args(parser) -> None:
    """Attach the standard --device/--dtype flags to an argparse parser."""
    parser.add_argument("--device", default="auto", help="auto|cuda|cuda:N|mps|cpu (auto: CUDA > MPS > CPU)")
    parser.add_argument("--dtype", default="auto", help="auto|bf16|fp16|fp32 (auto: bf16 on CUDA/MPS when supported)")
