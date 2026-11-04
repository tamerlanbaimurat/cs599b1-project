"""The cluster matrix uses seed-major ordering without changing its run set."""
import importlib.util
import itertools
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location('run_matrix', SCRIPTS / 'run_matrix.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_seed_major_and_unlearned_first():
    starts = ['unlearned', 'original']
    langs = ['en', 'ru', 'uz_latn', 'uz_cyrl']
    seeds = [0, 1, 2]
    rows = mod.matrix(starts, langs, seeds)
    assert len(rows) == 24
    assert set(rows) == set(itertools.product(starts, langs, seeds))
    assert rows[0] == ('unlearned', 'en', 0)
    assert [r[2] for r in rows] == [0] * 8 + [1] * 8 + [2] * 8
    assert rows[:8] == [(s, l, 0) for s in starts for l in langs]


def test_default_first_task_is_unlearned(capsys, monkeypatch):
    monkeypatch.setattr(sys, 'argv', ['run_matrix.py', '--model', 'fixture-model', '--rmu_patch', 'fixture-patch',
                                      '--task_id', '0', '--dry_run'])
    mod.main()
    command = capsys.readouterr().out
    assert '--lang en' in command
    assert '--seed 0' in command
    assert '--rmu_patch fixture-patch' in command
