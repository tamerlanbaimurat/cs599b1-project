"""Quantisation helpers (no GPU, no model downloads)."""

import pytest
import torch

from xlu.quant import (
    bnb_config,
    check_quant_supported,
    normalize_quant,
    patch_module_names,
    rmu_module_names,
    variant_suffix,
)


def test_normalize_and_suffix():
    assert normalize_quant(None) is None and normalize_quant("none") is None
    assert normalize_quant("4bit") == normalize_quant("NF4") == "4bit"
    assert normalize_quant("int8") == "8bit"
    with pytest.raises(ValueError):
        normalize_quant("3bit")
    assert (variant_suffix("none"), variant_suffix("4bit"), variant_suffix("8bit")) == ("", "_q4", "_q8")


def test_rmu_and_patch_module_names(tmp_path):
    from safetensors.torch import save_file

    assert rmu_module_names([10, 8, 9]) == ["layers.10.mlp.down_proj", "layers.8.mlp.down_proj", "layers.9.mlp.down_proj"]
    path = tmp_path / "patch.safetensors"
    save_file({f"layers.{i}.mlp.down_proj.weight": torch.zeros(2, 2) for i in (5, 6, 7)}, str(path))
    assert patch_module_names(path) == rmu_module_names([5, 6, 7])


def test_quant_needs_cuda():
    check_quant_supported("none", torch.device("cpu"))  # no-op
    with pytest.raises(RuntimeError, match="CUDA"):
        check_quant_supported("4bit", torch.device("cpu"))


def test_skip_names_match_only_the_rmu_layers():
    utils = pytest.importorskip("transformers.quantizers.quantizers_utils")
    should_convert = getattr(utils, "should_convert_module", None)
    if should_convert is None:
        pytest.skip("transformers version without should_convert_module")
    from xlu.quant import _UNUSED_MULTIMODAL

    skips = ["lm_head", *_UNUSED_MULTIMODAL, *rmu_module_names([1])]
    assert not should_convert("model.language_model.layers.1.mlp.down_proj", skips)  # kept bf16
    assert not should_convert("model.layers.1.mlp.down_proj", skips)  # text-only (1B) naming
    assert should_convert("model.language_model.layers.11.mlp.down_proj", skips)  # not layer 11
    assert should_convert("model.language_model.layers.1.mlp.up_proj", skips)
    assert not should_convert("lm_head", skips)
    assert not should_convert("model.vision_tower.vision_model.encoder.layers.0.mlp.fc1", skips)
    assert not should_convert("model.multi_modal_projector.mm_input_projection", skips)
    assert should_convert("model.language_model.layers.0.self_attn.q_proj", skips)


def test_bnb_config_fields():
    try:
        cfg = bnb_config("4bit", torch.bfloat16, ["lm_head"])
    except Exception as e:  # noqa: BLE001 - config class may require bitsandbytes on some versions
        pytest.skip(f"BitsAndBytesConfig unavailable here: {e}")
    assert cfg.load_in_4bit and cfg.bnb_4bit_quant_type == "nf4" and cfg.bnb_4bit_use_double_quant
    assert cfg.bnb_4bit_compute_dtype == torch.bfloat16
    assert cfg.llm_int8_skip_modules == ["lm_head"]
