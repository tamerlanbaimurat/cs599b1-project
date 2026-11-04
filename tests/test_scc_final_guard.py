"""Exercise final admission, collisions and the baseline-to-matrix lifecycle."""
from __future__ import annotations

import importlib.util
import hashlib
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
GUARD_PATH = ROOT / 'scripts/cluster/scc_final_guard.py'
spec = importlib.util.spec_from_file_location('scc_final_guard', GUARD_PATH)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
MODEL = 'google/gemma-3-12b-it'
PATCH = 'runs/rmu/gemma12b_bio/rmu_patch.safetensors'


def call(root, action, *args, job='100', ok=True):
    p = subprocess.run([sys.executable, str(GUARD_PATH), action, '--model', MODEL, '--patch', PATCH, *args],
                       cwd=root, env={**os.environ, 'JOB_ID': job}, capture_output=True, text=True)
    assert (p.returncode == 0) == ok, (p.stdout, p.stderr)
    return p


def write(root, path, value):
    p = root / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value), encoding='utf-8')


def seed(root):
    for path in guard.TASK_PATHS.values():
        p = root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('{"id":"one"}\n{"id":"two"}\n', encoding='utf-8')
    for lang, split in itertools.product(guard.LANGS, ('train', 'heldout')):
        p = root / f'data/alpaca/{lang}/{split}.jsonl'
        p.parent.mkdir(parents=True, exist_ok=True)
        n = 1000 if split == 'train' else 200
        p.write_text(''.join(json.dumps({'id': f'example-{i}'}) + '\n' for i in range(n)), encoding='utf-8')
    for code in ('eng_Latn', 'rus_Cyrl', 'uzn_Latn'):
        p = root / f'data/raw/flores200/flores200_dataset/devtest/{code}.devtest'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('sentence\n', encoding='utf-8')
    for file in (PATCH, 'src/xlu/mod.py', 'scripts/evaluate.py', 'scripts/finetune_lora.py',
                 'scripts/run_matrix.py', 'scripts/cluster/scc_final_guard.py',
                 'scripts/cluster/scc_matrix.qsub', 'scripts/cluster/scc/phase8_baselines.qsub'):
        p = root / file
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('fixture', encoding='utf-8')
    write(root, 'results/scc_phase6/selection.json',
          {'n_configs': 45, 'chosen': {'layer': 8}, 'patch_sha256': hashlib.sha256(b'fixture').hexdigest()})


def record(start, lang=None, seed=None, step=0):
    tasks = set(guard.TASK_PATHS)
    if lang is not None and step == 0:
        tasks = set()
    elif lang is not None and step != 300:
        tasks -= {'mmlu_full', 'gmmlu_ru_full'}
    return {'tag': {'start': start, 'ft_lang': lang, 'seed': seed, 'step': step},
            'meta': {'base_model': MODEL, 'rmu_patch': PATCH if start == 'unlearned' else None,
                     'quant': None, 'attn': 'eager', 'dtype': 'bfloat16',
                     'argv': ['--attn', 'eager', '--dtype', 'bf16'],
                     'hardware': {'device': 'cuda', 'gpu': 'NVIDIA L40S'}},
            'tasks': {k: {'n': 2, 'acc': 1.0, 'per_item': [
                {'id': i, 'pred': 0, 'answer': 0, 'correct': 1, 'll': [0.0, -1.0, -1.0, -1.0]}
                for i in ('one', 'two')]} for k in tasks},
            'ppl': {f'flores_{l}': {'n': 1012, 'ppl': 3.0} for l in (guard.LANGS if lang is None else (lang,))}}


def baseline(root, start, job):
    call(root, 'baseline-start', '--start', start, job=job)
    write(root, f'runs/evals/base/{start}.json', record(start))
    call(root, 'baseline-finish', '--start', start, job=job)


def test_clean_admission_refuses_preexisting_and_cannot_reinitialize(tmp_path):
    seed(tmp_path)
    write(tmp_path, 'runs/evals/base/original.json', {})
    call(tmp_path, 'init', ok=False)
    (tmp_path / 'runs/evals/base/original.json').unlink()
    call(tmp_path, 'init')
    call(tmp_path, 'init', ok=False)


def test_matrix_and_baseline_lifecycle_with_collisions(tmp_path):
    seed(tmp_path)
    call(tmp_path, 'init')
    call(tmp_path, 'matrix-start', '--task-id', '0', ok=False)
    call(tmp_path, 'baseline-start', '--start', 'original', job='101')
    call(tmp_path, 'baseline-start', '--start', 'original', job='102', ok=False)
    write(tmp_path, 'runs/evals/base/original.json', record('original'))
    call(tmp_path, 'baseline-finish', '--start', 'original', job='101')
    call(tmp_path, 'baseline-start', '--start', 'original', job='103', ok=False)
    baseline(tmp_path, 'unlearned', '102')
    call(tmp_path, 'matrix-start', '--task-id', '1', ok=False)
    call(tmp_path, 'matrix-start', '--task-id', '0', job='103')
    call(tmp_path, 'matrix-start', '--task-id', '0', job='104', ok=False)
    for step in guard.STEPS:
        write(tmp_path, f'runs/evals/unlearned/en/seed0/step{step}.json', record('unlearned', 'en', 0, step))
        if step:
            write(tmp_path, f'runs/ft/unlearned/en/seed0/checkpoint-{step}/adapter_config.json', {})
            p = tmp_path / f'runs/ft/unlearned/en/seed0/checkpoint-{step}/adapter_model.safetensors'
            p.write_bytes(b'adapter')
    write(tmp_path, 'runs/ft/unlearned/en/seed0/train_summary.json',
          {'config': {'max_steps': 300}, 'first_example_ids': [f'example-{i}' for i in range(32)]})
    info = {'full_wall_seconds': 100,
           'train_token_stats': {'n_rows': 1000, 'n_examples': 1000, 'n_truncated': 0, 'truncated_ids': [], 'dropped_ids': []},
           'heldout_token_stats': {'n_rows': 200, 'n_examples': 200, 'n_truncated': 0, 'truncated_ids': [], 'dropped_ids': []},
           'meta': {'args': {'attn': 'eager', 'dtype': 'bf16', 'model': MODEL,
                                                        'rmu_patch': PATCH, 'lang': 'en', 'seed': 0},
                                               'hardware': {'device': 'cuda', 'gpu': 'NVIDIA L40S'}}}
    info['heldout_token_stats']['n_truncated'] = 1
    write(tmp_path, 'runs/ft/unlearned/en/seed0/run_info.json', info)
    call(tmp_path, 'matrix-finish', '--task-id', '0', job='103', ok=False)
    info['heldout_token_stats']['n_truncated'] = 0
    write(tmp_path, 'runs/ft/unlearned/en/seed0/run_info.json', info)
    call(tmp_path, 'matrix-finish', '--task-id', '0', job='103')
    call(tmp_path, 'matrix-start', '--task-id', '0', job='105')  # safe --skip_done path
    call(tmp_path, 'approve-first', ok=False)
    call(tmp_path, 'approve-first', '--confirm-qacct-wall-under-90m')
    call(tmp_path, 'matrix-start', '--task-id', '1', job='104')
    write(tmp_path, 'runs/evals/unapproved.json', {})
    call(tmp_path, 'matrix-start', '--task-id', '2', job='105', ok=False)
    (tmp_path / 'runs/evals/unapproved.json').unlink()
    (tmp_path / PATCH).write_bytes(b'changed patch')
    call(tmp_path, 'matrix-start', '--task-id', '2', job='105', ok=False)


def test_failed_claim_requires_inspection_and_empty_paths(tmp_path):
    seed(tmp_path)
    call(tmp_path, 'init')
    call(tmp_path, 'baseline-start', '--start', 'original')
    call(tmp_path, 'release', '--start', 'original', ok=False)
    write(tmp_path, 'runs/evals/base/original.json', {})
    call(tmp_path, 'release', '--start', 'original', '--confirm-job-finished', ok=False)
    (tmp_path / 'runs/evals/base/original.json').unlink()
    call(tmp_path, 'release', '--start', 'original', '--confirm-job-finished')
    call(tmp_path, 'baseline-start', '--start', 'original', job='101')


def test_refuse_wrong_patch_and_mismatched_alpaca_ids(tmp_path):
    seed(tmp_path)
    selection = tmp_path / 'results/scc_phase6/selection.json'
    original = selection.read_text()
    write(tmp_path, 'results/scc_phase6/selection.json', {'n_configs': 45, 'chosen': {'layer': 8}, 'patch_sha256': '0' * 64})
    call(tmp_path, 'init', ok=False)
    selection.write_text(original)
    path = tmp_path / 'data/alpaca/ru/heldout.jsonl'
    lines = path.read_text().splitlines()
    lines[0], lines[1] = lines[1], lines[0]
    path.write_text('\n'.join(lines) + '\n')
    call(tmp_path, 'init', ok=False)


def test_receipt_rejects_changed_selection(tmp_path):
    seed(tmp_path)
    call(tmp_path, 'init')
    selection = tmp_path / 'results/scc_phase6/selection.json'
    data = json.loads(selection.read_text())
    data['chosen']['layer'] = 7
    selection.write_text(json.dumps(data))
    call(tmp_path, 'baseline-start', '--start', 'original', ok=False)


def test_same_seed_first_examples_must_match_completed_runs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    first = [f'example-{i}' for i in range(32)]
    summary = {'first_example_ids': first}
    path = 'runs/ft/unlearned/en/seed0/train_summary.json'
    write(tmp_path, path, summary)
    write(tmp_path, 'runs/scc_status/final_admission/done/matrix-0.json',
          {'summary_sha256': hashlib.sha256((tmp_path / path).read_bytes()).hexdigest()})
    guard.validate_first_examples(summary, 1)
    with pytest.raises(ValueError, match='first example IDs differ'):
        guard.validate_first_examples({'first_example_ids': list(reversed(first))}, 1)
    guard.validate_first_examples({'first_example_ids': list(reversed(first))}, 8)  # different seed
