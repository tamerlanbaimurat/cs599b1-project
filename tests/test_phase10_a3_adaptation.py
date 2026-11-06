import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('a3_adaptation', ROOT / 'results/scc_phase10/a3_adaptation_report.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def records(include100=True):
    rows = []
    for step, loss, ppl in [(0, 4., 60.), (10, 3., 40.), (30, 2., 45.), (100, 2.5, 35.), (300, 5., 120.)]:
        if step == 100 and not include100:
            continue
        rows.append({'tag': {'start': 'unlearned', 'ft_lang': 'zh', 'seed': 0, 'step': step},
                     'ppl': {'heldout_zh': {'loss': loss}, 'flores_zh': {'ppl': ppl}}})
    return rows


def test_best_early_is_metric_specific_and_step300_is_report_only():
    frame, notes = module.summarize(records())
    heldout = frame[frame.metric == 'loss'].iloc[0]
    flores = frame[frame.metric == 'ppl'].iloc[0]
    assert heldout.best_early_step == 30 and heldout.best_early_value == 2
    assert flores.best_early_step == 100 and flores.best_early_value == 35
    assert heldout.early_relative_drop_pct == 50
    assert flores.step300_over_best_early == pytest.approx(120/35)
    assert heldout.step300 == 5 and not notes


def test_missing_intermediate_is_a_report_note_not_a_stop():
    frame, notes = module.summarize(records(include100=False))
    assert len(frame) == 2 and len(notes) == 2
    assert frame[frame.metric == 'ppl'].iloc[0].best_early_step == 10
