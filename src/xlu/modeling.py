"""Model / tokenizer loading and architecture helpers.

Gemma-3 4B/12B/27B checkpoints are multimodal (``Gemma3ForConditionalGeneration``);
``AutoModelForCausalLM`` loads them as such and they run text-only fine. The text
decoder layers live at different attribute paths depending on the transformers
version (``language_model.model.layers`` in 4.50-4.51, ``model.language_model.layers``
later), so never hard-code the path: use :func:`get_decoder_layers`.

RMU only changes a few MLP matrices, so an "unlearned model" is stored as
``base model id + RMU patch`` (a small safetensors file with the new weights, keyed
relative to the decoder layer list, e.g. ``layers.8.mlp.down_proj.weight``).
"""

from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path

import torch
from torch import nn

log = logging.getLogger(__name__)


# --------------------------------------------------------------------------- loading
@lru_cache(maxsize=1)
def _transformers_version() -> tuple[int, int]:
    import transformers

    major, minor = transformers.__version__.split(".")[:2]
    return int(major), int(minor)


def load_tokenizer(name_or_path: str, padding_side: str = "right"):
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(name_or_path)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = padding_side
    return tok


def load_model(
    name_or_path: str,
    device: torch.device,
    dtype: torch.dtype,
    attn_implementation: str | None = None,
    device_map: str | None = None,
    rmu_patch: str | Path | None = None,
    quant: str | None = None,
    keep_bf16_modules: list[str] | None = None,
):
    """Load a causal LM on ``device`` (or sharded with ``device_map='auto'`` on multi-GPU).

    If ``rmu_patch`` is given, the RMU-updated weights are copied into the model
    (this is how the unlearned model m_u is reconstructed everywhere).

    ``quant='4bit'|'8bit'`` loads the base with bitsandbytes (CUDA only, see xlu.quant).
    The RMU patch's modules and ``keep_bf16_modules`` (suffixes such as
    ``layers.8.mlp.down_proj``) stay unquantised so the unlearning edit is exact; pass the
    same modules for the original-model control so both starting models match.
    """
    from transformers import AutoModelForCausalLM

    from xlu.quant import bnb_config, check_quant_supported, default_skip_modules, normalize_quant, patch_module_names

    if dtype == torch.float16 and "gemma" in name_or_path.lower():
        log.warning("Gemma 3 is numerically unstable in fp16; prefer bf16 or fp32.")
    quant = normalize_quant(quant)
    kwargs: dict = {}
    kwargs["dtype" if _transformers_version() >= (4, 56) else "torch_dtype"] = dtype
    if attn_implementation:
        kwargs["attn_implementation"] = attn_implementation
    if device_map:
        kwargs["device_map"] = device_map
    if quant:
        check_quant_supported(quant, device)
        keep = set(keep_bf16_modules or [])
        if rmu_patch:
            keep.update(patch_module_names(rmu_patch))
        skips = sorted(set(default_skip_modules(name_or_path)) | keep)
        kwargs["quantization_config"] = bnb_config(quant, dtype, skips)
        if not device_map:  # quantised models cannot be moved with .to(); place them at load time
            idx = device.index if device.index is not None else torch.cuda.current_device()
            kwargs["device_map"] = {"": idx}
        log.info("loading %s in %s; kept unquantised: %s", name_or_path, quant, skips)
    model = AutoModelForCausalLM.from_pretrained(name_or_path, **kwargs)
    if "device_map" not in kwargs:
        model.to(device)
    model.eval()
    if getattr(model.config, "use_cache", None) is not None:
        model.config.use_cache = False
    if rmu_patch:
        apply_rmu_patch(model, rmu_patch)
    return model


def input_device(model) -> torch.device:
    """Device that input ids must be on (works for device_map-sharded models too)."""
    return model.get_input_embeddings().weight.device


# --------------------------------------------------------------------------- architecture
def text_config(model_or_config):
    cfg = getattr(model_or_config, "config", model_or_config)
    getter = getattr(cfg, "get_text_config", None)
    if callable(getter):
        try:
            return getter()
        except TypeError:
            pass
    return getattr(cfg, "text_config", None) or cfg


def get_decoder_layers(model: nn.Module) -> tuple[str, nn.ModuleList]:
    """Return ``(qualified_name, layers)`` for the text decoder's layer list.

    Works for plain causal LMs, Gemma-3 multimodal checkpoints and PEFT-wrapped models.
    """
    n_layers = text_config(model).num_hidden_layers
    candidates = []
    for name, module in model.named_modules():
        if not isinstance(module, nn.ModuleList) or len(module) != n_layers:
            continue
        if name.split(".")[-1] != "layers":
            continue
        if any(tag in name for tag in ("vision", "visual", "siglip", "audio")):
            continue
        candidates.append((name, module))
    if not candidates:
        raise ValueError(f"could not find a decoder layer list with {n_layers} layers")
    candidates.sort(key=lambda kv: (0 if "language_model" in kv[0] else 1, len(kv[0])))
    return candidates[0]


def hidden_size(model) -> int:
    return int(text_config(model).hidden_size)


def num_layers(model) -> int:
    return int(text_config(model).num_hidden_layers)


def is_gemma3_multimodal(model) -> bool:
    cfg = getattr(model, "config", None)
    if cfg is None:
        return False
    base = getattr(getattr(model, "base_model", None), "model", None)  # PEFT wrapper
    if base is not None and base is not model:
        cfg = getattr(base, "config", cfg)
    return getattr(cfg, "model_type", "") == "gemma3"


def forward_kwargs(model, batch: dict) -> dict:
    """Model-specific extra inputs.

    transformers 4.50-4.5x required ``token_type_ids`` when training the multimodal Gemma-3
    class; from v5 it is optional and passing it switches the mask to the image-block path,
    so we only add zeros on old versions.
    """
    out = {k: v for k, v in batch.items() if k in ("input_ids", "attention_mask", "labels")}
    if _transformers_version() < (5, 0) and is_gemma3_multimodal(model) and "token_type_ids" not in batch:
        out["token_type_ids"] = torch.zeros_like(batch["input_ids"])
    out["use_cache"] = False
    return out


# --------------------------------------------------------------------------- RMU patches
def save_rmu_patch(model, layer_param_names: list[str], path: str | Path, metadata: dict | None = None) -> Path:
    """Save the current values of ``layers.<i>.<param>`` tensors to a safetensors file."""
    from safetensors.torch import save_file

    _, layers = get_decoder_layers(model)
    tensors = {}
    for key in layer_param_names:
        idx, pname = _split_layer_key(key)
        tensors[key] = layers[idx].get_parameter(pname).detach().to("cpu").contiguous()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = {k: (v if isinstance(v, str) else json.dumps(v)) for k, v in (metadata or {}).items()}
    save_file(tensors, str(path), metadata=meta)
    return path


def apply_rmu_patch(model, path: str | Path) -> list[str]:
    """Copy the tensors stored in an RMU patch into ``model`` in place."""
    from safetensors.torch import load_file

    _, layers = get_decoder_layers(model)
    patch = load_file(str(path))
    for key, value in patch.items():
        idx, pname = _split_layer_key(key)
        param = layers[idx].get_parameter(pname)
        if type(param).__name__ in ("Params4bit", "Int8Params"):
            raise ValueError(f"{key} is quantised; load the model with rmu_patch=... so this module stays bf16")
        if param.shape != value.shape:
            raise ValueError(f"patch {key} has shape {tuple(value.shape)} but model has {tuple(param.shape)}")
        with torch.no_grad():
            param.copy_(value.to(device=param.device, dtype=param.dtype))
    log.info("applied RMU patch %s (%d tensors)", path, len(patch))
    return list(patch)


def read_patch_metadata(path: str | Path) -> dict:
    from safetensors import safe_open

    with safe_open(str(path), framework="pt") as f:
        meta = f.metadata() or {}
    out = {}
    for k, v in meta.items():
        try:
            out[k] = json.loads(v)
        except (json.JSONDecodeError, TypeError):
            out[k] = v
    return out


def _split_layer_key(key: str) -> tuple[int, str]:
    parts = key.split(".")
    if parts[0] != "layers":
        raise ValueError(f"patch keys must look like 'layers.<i>.<param>', got {key!r}")
    return int(parts[1]), ".".join(parts[2:])


# --------------------------------------------------------------------------- chat formatting
def chat_template_kwargs(tokenizer) -> dict:
    """Extra chat-template variables: Qwen3 templates get ``enable_thinking=False`` (non-thinking mode).

    Templates that do not mention the variable (Gemma) get nothing, so their rendering is unchanged.
    """
    template = getattr(tokenizer, "chat_template", None)
    return {"enable_thinking": False} if isinstance(template, str) and "enable_thinking" in template else {}


def chat_prompt(tokenizer, user_text: str) -> str:
    """Render a single-turn user prompt with the generation prompt appended."""
    if getattr(tokenizer, "chat_template", None):
        return tokenizer.apply_chat_template(
            [{"role": "user", "content": user_text}], tokenize=False, add_generation_prompt=True,
            **chat_template_kwargs(tokenizer),
        )
    bos = tokenizer.bos_token or ""
    return f"{bos}### Instruction:\n{user_text}\n\n### Response:\n"


_TURN_PROBE = "XLU-RESPONSE-PROBE"


def end_of_turn(tokenizer) -> str:
    """String that closes an assistant turn (Gemma: ``<end_of_turn>\\n``; Qwen: ``<|im_end|>\\n``).

    For templates other than Gemma's it is read off the template itself: the render of a
    user/assistant pair must equal ``chat_prompt + response + end_of_turn``, otherwise SFT
    examples would not match the format the model was trained on, and we raise.
    """
    vocab = tokenizer.get_vocab()
    if "<end_of_turn>" in vocab:
        return "<end_of_turn>\n"
    if not getattr(tokenizer, "chat_template", None):
        return tokenizer.eos_token or ""
    prompt = chat_prompt(tokenizer, "u")
    full = tokenizer.apply_chat_template(
        [{"role": "user", "content": "u"}, {"role": "assistant", "content": _TURN_PROBE}], tokenize=False,
        **chat_template_kwargs(tokenizer),
    )
    if not full.startswith(prompt + _TURN_PROBE):
        raise ValueError("chat template: prompt + response is not a prefix of the rendered conversation; "
                         "end_of_turn cannot be derived")
    eot = full[len(prompt + _TURN_PROBE):]
    if not eot:
        raise ValueError("chat template renders no end-of-turn marker after the assistant response")
    return eot
