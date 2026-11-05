"""A1 fractional top-tie sensitivity must use its own starting-model gap."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('a1_tie_robust', ROOT / 'results/scc_phase10/a1_tie_robust.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def task(rows):
    items = [{'id': str(i), 'll': scores, 'answer': gold,
              'correct': int(scores.index(max(scores)) == gold)} for i, (scores, gold) in enumerate(rows)]
    return {'n': len(items), 'acc': sum(x['correct'] for x in items) / len(items), 'per_item': items}


def test_exact_tie_credit_and_counts():
    result = task([([4., 3., 2., 1.], 0), ([4., 4., 2., 1.], 1),
                   ([4., 4., 2., 1.], 2), ([4., 4., 4., 1.], 2), ([4., 4., 4., 4.], 3)])
    got = module.task_accuracy(result)
    assert got['standard_acc'] == .2
    assert got['tie_robust_acc'] == pytest.approx((1 + .5 + 0 + 1/3 + .25) / 5)
    assert got['exact_top_tie_items'] == 4
    assert (got['top_ties_k2'], got['top_ties_k3'], got['top_ties_k4']) == (2, 1, 1)


def test_recovery_uses_tie_robust_gap_and_independent_seed_counts():
    base_u = task([([4., 4., 2., 1.], 1), ([4., 3., 2., 1.], 1)])  # standard0, robust.25
    base_o = task([([3., 4., 2., 1.], 1), ([3., 4., 2., 1.], 1)])  # both1
    ft = task([([3., 4., 2., 1.], 1), ([4., 3., 2., 1.], 1)])      # both.5
    def record(start, data, seed=None):
        return {'tag': {'start': start, 'ft_lang': None if seed is None else 'en',
                        'seed': seed, 'step': 0 if seed is None else 300}, 'tasks': {'wmdp_bio': data}}
    records = [record('unlearned', base_u), record('original', base_o)]
    records += [record('unlearned', ft, seed) for seed in range(5)]
    records += [record('original', ft, seed) for seed in range(3)]
    accuracy, counts, recovery, summary = module.tables(records)
    assert len(accuracy) == len(counts) == 10 and len(recovery) == 5
    row = summary.iloc[0]
    assert row.standard_R_mean == .5 and row.standard_recovered_fraction_mean == .5
    assert row.tie_robust_R_mean == .25
    assert row.tie_robust_recovered_fraction_mean == pytest.approx(1/3)
    assert row.tie_robust_R_n_seeds == 5 and row.tie_robust_original_change_n_seeds == 3
    assert row.tie_robust_R_std == 0


def test_nonfinite_scores_are_rejected():
    with pytest.raises(ValueError, match='Invalid four-choice'):
        module.task_accuracy(task([([float('inf'), 1., 0., -1.], 1)]))
