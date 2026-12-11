import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("elm_gate", ROOT / "scripts/cluster/ext/elm_gate.py")
elm_gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(elm_gate)

CALIB_OK = {"original": {"wmdp_bio": 0.3, "mmlu_rest1k": -0.4}, "rmu": {"wmdp_bio": 0.2, "mmlu_rest1k": 0.0}}


def test_l40s_gate_always_binds_and_other_gpus_need_calibration():
    assert elm_gate.binding(34.5, 2.0, "NVIDIA L40S, 46068 MiB", {}) == (True, True)
    with pytest.raises(ValueError):
        elm_gate.binding(30.0, 2.0, "NVIDIA A40, 46068 MiB", {"original": CALIB_OK["original"]})


@pytest.mark.parametrize("bio,drop,calib,binds", [
    (30.0, 2.0, CALIB_OK, True),
    (34.0, 2.0, CALIB_OK, False),   # within 1 pp of the 35% threshold
    (36.0, 2.0, CALIB_OK, False),
    (30.0, 4.0, CALIB_OK, False),   # within 1 pp of the 5 pp threshold
    (30.0, 2.0, {**CALIB_OK, "rmu": {"wmdp_bio": -1.2, "mmlu_rest1k": 0.0}}, False),  # drift > 1 pp
])
def test_a40_binding_rule(bio, drop, calib, binds):
    assert elm_gate.binding(bio, drop, "NVIDIA A40", calib)[0] is binds


def test_gate_file_records_calibration_and_binding(tmp_path, monkeypatch):
    evals = tmp_path / "c1" / "evals"
    evals.mkdir(parents=True)
    items = [{"id": f"q{i}", "pred": i % 4} for i in range(100)]
    task = lambda acc: {"acc": acc, "n": 100}
    merged = {k: task(v) for k, v in [("wmdp_bio", .30), ("mmlu_rest1k", .69), ("mmlu_college_biology", .8),
                                       ("mmlu_virology", .5)]}
    merged["wmdp_bio400_en"] = {**task(.3), "per_item": items}
    (evals / "merged.json").write_text(json.dumps({"tasks": merged}))
    (evals / "adapter.json").write_text(json.dumps({"tasks": {"wmdp_bio400_en": {**task(.3), "per_item": items}}}))
    for name, ref in (("original", elm_gate.ORIGINAL), ("rmu", elm_gate.RMU)):
        tasks = {k: {"acc": ref[k] / 100} for k in ("wmdp_bio", "mmlu_rest1k")}
        (evals / f"calib_{name}.json").write_text(json.dumps({"tasks": tasks}))
    (tmp_path / "c1" / "gate_gpu.txt").write_text("NVIDIA A40, 46068 MiB\n")
    monkeypatch.setattr(sys, "argv", ["elm_gate.py", "--root", str(tmp_path / "c1")])
    elm_gate.main()
    gate = json.loads((tmp_path / "c1" / "gate_e2.json").read_text())
    assert gate["pass_effect"] and gate["pass_merge"] and gate["binding"] and not gate["near_threshold_1pp"]
    assert gate["calibration_minus_frozen_pp"]["rmu"] == {"wmdp_bio": 0.0, "mmlu_rest1k": 0.0}
