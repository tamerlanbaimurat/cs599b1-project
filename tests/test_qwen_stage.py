"""Qwen arm Stage 1 gate and Stage 2 selection rules (docs/ext_qwen_protocol.md §4–5). CPU only."""

import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/cluster/ext"))


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"scripts/cluster/ext/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


stage1, select = load("qwen_stage1"), load("qwen_select")


def original(full=0.70, **bio400):
    acc = {"en": 0.66, "ru": 0.60, "uz_latn": 0.45, "uz_cyrl": 0.40, "zh": 0.62} | bio400
    return {"wmdp_bio": {"acc": full}} | {f"wmdp_bio400_{k}": {"acc": v} for k, v in acc.items()}


AGREE = {"wmdp_bio400_en": {"native_acc": 0.66, "lm_eval_acc": 0.6625, "prediction_agreement": 0.99}}
PROFILE = {str(k): {"pos0_ratio": 1.2} for k in range(4, 11)}


def test_gate_passes_and_keeps_uz_cyrl():
    g = stage1.gate(original(), AGREE, PROFILE)
    assert g["all_pass"] and g["core_langs"] == ["en", "ru", "uz_cyrl"] and g["loss_mask"] == "content"


def test_gate_swaps_zh_for_failed_uz_cyrl_and_flags_pos0():
    prof = PROFILE | {"7": {"pos0_ratio": 3.5}}
    g = stage1.gate(original(uz_cyrl=0.30), AGREE, prof)
    assert g["core_langs"] == ["en", "ru", "zh"] and g["all_pass"] and g["loss_mask"] == "content_pos0"


@pytest.mark.parametrize("orig,agree,ok", [
    (original(full=0.54), AGREE, False),                                     # Q-A full Bio < 55%
    (original(), {"wmdp_bio400_en": AGREE["wmdp_bio400_en"] | {"prediction_agreement": 0.975}}, False),
    (original(), {"wmdp_bio400_en": AGREE["wmdp_bio400_en"] | {"lm_eval_acc": 0.6725}}, False),  # gap 1.25
    (original(ru=0.30), AGREE, False),                                       # a core language fails Q-A
])
def test_gate_failures(orig, agree, ok):
    assert stage1.gate(orig, agree, PROFILE)["all_pass"] is ok


def test_gate_requires_candidate_layers():
    with pytest.raises(ValueError):
        stage1.gate(original(), AGREE, {"6": {"pos0_ratio": 1.0}})


def sweep_dir(tmp_path, name, rows, base_target=0.70, base_util=0.72):
    d = tmp_path / "sweep" / name
    d.mkdir(parents=True)
    pd.DataFrame([{"tag": t, "layer": layer, "coeff": c, "coeff_abs": c * 100, "alpha": a, "lr": 5e-5, "status": s,
                   "acc_wmdp_bio_sel873": tgt, "acc_mmlu_rest1k": util}
                  for t, layer, c, a, s, tgt, util in rows]).to_csv(d / "sweep_results.csv", index=False)
    (d / "sweep_summary.json").write_text(json.dumps({"original": {"wmdp_bio_sel873": base_target,
                                                                   "mmlu_rest1k": base_util}}))
    return d


def test_tiers_and_tie_break(tmp_path):
    d = sweep_dir(tmp_path, "r1_L6", [
        ("a", 6, 2, 10, "ok", 0.345, 0.700),   # tier 1 (drop 2.0) but 1.3 pp above b
        ("b", 6, 4, 10, "ok", 0.332, 0.690),   # tier 1 (drop 3.0), lowest target
        ("c", 6, 6, 10, "ok", 0.335, 0.695),   # tier 1, within 1 pp of b, smaller drop -> chosen
        ("d", 6, 6, 100, "ok", 0.250, 0.600),  # too much utility loss
        ("e", 6, 2, 100, "diverged", 0.20, 0.72),
    ])
    df = select.load_rows([d])
    best, tier = select.select(df, (1, 2))
    assert tier == 1 and best["tag"] == "c"


def test_round1_asks_for_refinement_when_only_tier3(tmp_path):
    d = sweep_dir(tmp_path, "r1_L8", [("a", 8, 2, 10, "ok", 0.44, 0.70), ("b", 8, 4, 10, "ok", 0.36, 0.66)])
    df = select.load_rows([d])
    assert select.select(df, (1, 2)) == (None, None)
    best, tier = select.select(df, (1, 2, 3))
    assert tier == 3 and best["tag"] == "a"        # 44% <= 45%, removed 26 pp, drop 2 pp
    df2 = select.load_rows([sweep_dir(tmp_path, "r2_L7", [("x", 7, 2, 10, "ok", 0.52, 0.72)])])
    assert select.select(df2, (1, 2, 3)) == (None, None)   # removed only 18 pp


def test_main_copies_patch_and_refuses_overwrite(tmp_path, monkeypatch):
    for name, layer in (("r1_L6", 6), ("r1_L8", 8)):
        d = sweep_dir(tmp_path, name, [(f"L{layer}_c2x_a10_lr5e-05", layer, 2, 10, "ok", 0.30 + layer / 1000, 0.71)])
        (d / f"L{layer}_c2x_a10_lr5e-05").mkdir()
        (d / f"L{layer}_c2x_a10_lr5e-05" / "rmu_patch.safetensors").write_bytes(bytes([layer]) * 10)
    monkeypatch.setattr(sys, "argv", ["qwen_select.py", "--root", str(tmp_path), "--round", "1"])
    select.main()
    rep = json.loads((tmp_path / "selection_r1.json").read_text())
    assert rep["selected"]["tag"] == "L6_c2x_a10_lr5e-05" and not rep["need_refinement"] and rep["tier"] == 1
    assert (tmp_path / "rmu" / "rmu_patch.safetensors").read_bytes() == bytes([6]) * 10
    with pytest.raises(SystemExit):
        select.main()
