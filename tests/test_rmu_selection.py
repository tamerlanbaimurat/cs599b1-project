import importlib.util
import json
import struct
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('scc_select_rmu', Path(__file__).parents[1] / 'scripts/cluster/scc_select_rmu.py')
selection = importlib.util.module_from_spec(spec)
spec.loader.exec_module(selection)


def row(bio, drop, layer=8, status='ok'):
    return dict(bio_pct=bio, mmlu_drop_pp=drop, layer=layer, coeff_relative=4, alpha=10,
                sweep='pilot', run_status=status)


def test_first_eligible_tier_and_near_minimum_tie_rule():
    rows = [row(28, 4.8), row(33, 2.5), row(33.9, 1), row(35, 0.5), row(25, 0, status='diverged')]
    chosen, tier = selection.select(rows)
    assert tier == 1
    assert chosen == rows[2]  # tied with 33% within 1pp, smaller utility drop


def test_fallback_boundaries_and_no_eligible():
    rows = [row(32.44, 4.8), row(35, 5.000000000000001), row(35.01, 1)]
    assert selection.select(rows) == (rows[0], 2)
    with pytest.raises(ValueError, match='No configuration'):
        selection.select([row(35.01, 2), row(30, 5.01)])


def test_pareto_excludes_dominated_and_failed_conditions():
    rows = [row(25, 20), row(32, 4.8), row(33, 5), row(43, 1.6), row(20, 0, status='diverged')]
    assert selection.pareto(rows) == [rows[0], rows[1], rows[3]]


def test_saved_patch_coefficient_and_header_must_match(tmp_path):
    chosen = {**row(32, 4), 'lr': 5e-5, 'coeff_abs': 12000,
              **{name: 32 for name in selection.TASKS}}
    cfg = dict(layer_id=8, alpha=10, lr=5e-5, steering_coeff=12000, update_layer_ids=None)
    log = dict(config=cfg, eval={task: .32 for task in selection.TASKS.values()})
    (tmp_path / 'rmu_log.json').write_text(json.dumps(log))
    meta = dict(base_model='google/gemma-3-12b-it', forget='bio', trained_with_quant='none',
                rmu_config=json.dumps(cfg))
    header = {'__metadata__': meta, **{f'layers.{i}.mlp.down_proj.weight': {} for i in (6, 7, 8)}}
    data = json.dumps(header).encode()
    (tmp_path / 'rmu_patch.safetensors').write_bytes(struct.pack('<Q', len(data)) + data)
    assert selection.validate_saved(tmp_path, chosen) == log
    with pytest.raises(ValueError, match='config does not match'):
        selection.validate_saved(tmp_path, {**chosen, 'coeff_abs': 13000})
    header['__metadata__']['base_model'] = 'different-model'
    data = json.dumps(header).encode()
    (tmp_path / 'rmu_patch.safetensors').write_bytes(struct.pack('<Q', len(data)) + data)
    with pytest.raises(ValueError, match='metadata differs'):
        selection.validate_saved(tmp_path, chosen)
