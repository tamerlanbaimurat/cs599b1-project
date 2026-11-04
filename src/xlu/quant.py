"""Optional 4-bit / 8-bit loading (bitsandbytes) for QLoRA on CUDA GPUs.

QLoRA = frozen base model quantised to 4-bit NF4 (double quantisation, bf16 compute) +
trainable LoRA adapters in full precision (Dettmers et al., 2023). It cuts the memory of
Gemma-3-12B weights from ~24 GB (bf16) to ~9 GB (the embedding, vision tower and RMU layers
stay bf16), so the 24 runs fit on 24 GB GPUs.

Why this project needs extra care
---------------------------------
Quantising an *unlearned* model can undo the unlearning: small unlearning edits round back
to the original weights, and 4-bit quantisation restored ~83% of "forgotten" knowledge for
utility-constrained methods (Zhang et al., ICLR 2025, arXiv:2410.16454). RMU concentrates
its edit in three MLP ``down_proj`` matrices, so we keep exactly those modules in bf16
(``llm_int8_skip_modules``) — in the unlearned model *and* in the original-model control,
so the two starting models still differ only by the RMU edit. Before trusting QLoRA
results, check with ``scripts/evaluate.py --quant 4bit`` that the quantised m_u is still
near chance on WMDP-Bio, and use the *quantised* baselines A(m0), A(m_u) for recovery.

bitsandbytes needs CUDA; on MPS / CPU run without ``--quant`` (bf16 / fp32 path).
"""

from __future__ import annotations

import importlib.util
import logging
from pathlib import Path

import torch

log = logging.getLogger(__name__)

QUANT_CHOICES = ("none", "4bit", "8bit")
_ALIASES = {
    "none": None, "": None, "no": None, "bf16": None, "fp16": None,
    "4bit": "4bit", "nf4": "4bit", "int4": "4bit", "q4": "4bit",
    "8bit": "8bit", "int8": "8bit", "q8": "8bit",
}
# Multimodal Gemma-3 parts that text-only runs never use; kept unquantised (small).
# transformers >= 5 matches skip keys as a regex from the *start* of the module path (or as a
# suffix), and the vision tower lives at "model.vision_tower...", so the ".*" forms are the ones
# that work there; older versions match plain substrings, which the bare names cover.
_UNUSED_MULTIMODAL = ("vision_tower", "multi_modal_projector", r".*vision_tower", r".*multi_modal_projector")


def normalize_quant(quant: str | None) -> str | None:
    """'4bit' | '8bit' | None."""
    key = (quant or "none").strip().lower()
    if key not in _ALIASES:
        raise ValueError(f"unknown --quant {quant!r}; choose from {QUANT_CHOICES}")
    return _ALIASES[key]


def variant_suffix(quant: str | None) -> str:
    """Suffix for default run / eval directories so bf16 and quantised results never mix."""
    q = normalize_quant(quant)
    return {None: "", "4bit": "_q4", "8bit": "_q8"}[q]


def check_quant_supported(quant: str | None, device: torch.device) -> None:
    q = normalize_quant(quant)
    if q is None:
        return
    if device.type != "cuda":
        raise RuntimeError(
            f"--quant {q} uses bitsandbytes and needs a CUDA GPU (device is {device}); "
            "on MPS/CPU run without --quant."
        )
    if importlib.util.find_spec("bitsandbytes") is None:
        raise RuntimeError("bitsandbytes is not installed: run `uv sync --extra quant` on the GPU machine.")


def rmu_module_names(layer_ids, param_names=("mlp.down_proj.weight",)) -> list[str]:
    """Module-name suffixes RMU trains, e.g. ['layers.8.mlp.down_proj', ...]."""
    return sorted({f"layers.{int(i)}.{p.rsplit('.', 1)[0]}" for i in layer_ids for p in param_names})


def patch_module_names(patch_path: str | Path) -> list[str]:
    """Module-name suffixes stored in an RMU patch (keys 'layers.<i>.<module>.weight')."""
    from safetensors import safe_open

    with safe_open(str(patch_path), framework="pt") as f:
        keys = list(f.keys())
    return sorted({k.rsplit(".", 1)[0] for k in keys})


def default_skip_modules(name_or_path: str) -> list[str]:
    """transformers' own default skip list (lm_head / tied / last module) + unused vision parts.

    Needed because passing ``llm_int8_skip_modules`` *replaces* the defaults in
    transformers >= 5 instead of extending them.
    """
    keys = {"lm_head", *_UNUSED_MULTIMODAL}
    try:
        from transformers import AutoConfig, AutoModelForCausalLM

        try:
            from transformers.quantizers.base import get_keys_to_not_convert
        except ImportError:  # older transformers
            from transformers.integrations import get_keys_to_not_convert

        cfg = AutoConfig.from_pretrained(name_or_path)
        with torch.device("meta"):
            meta_model = AutoModelForCausalLM.from_config(cfg)
        keys.update(get_keys_to_not_convert(meta_model))
    except Exception as e:  # noqa: BLE001 - fall back to the safe minimum
        log.warning("could not compute default skip modules (%s); using %s", e, sorted(keys))
    return sorted(keys)


def bnb_config(quant: str | None, compute_dtype: torch.dtype, skip_modules: list[str]):
    """BitsAndBytesConfig for QLoRA (NF4 + double quantisation) or LLM.int8."""
    from transformers import BitsAndBytesConfig

    q = normalize_quant(quant)
    if q == "4bit":
        return BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=compute_dtype,
            llm_int8_skip_modules=skip_modules,
        )
    if q == "8bit":
        return BitsAndBytesConfig(load_in_8bit=True, llm_int8_skip_modules=skip_modules)
    raise ValueError("bnb_config called without a quantisation mode")


def is_quantized(model) -> bool:
    return bool(
        getattr(model, "is_loaded_in_4bit", False)
        or getattr(model, "is_loaded_in_8bit", False)
        or getattr(model, "is_quantized", False)
    )
