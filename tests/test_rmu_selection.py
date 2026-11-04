import importlib.util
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
