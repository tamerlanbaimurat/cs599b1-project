#!/usr/bin/env python3
"""Validate SCC phase artifacts and atomically record completion (no scheduler polling)."""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

LANGS = ('en', 'ru', 'uz_latn', 'uz_cyrl')
NLLB = 'facebook/nllb-200-3.3B'
STATUS = Path('runs/scc_status')
MARKERS = {2: STATUS / 'phase2_success.json', 3: STATUS / 'phase3_success.json'}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def read_json(path: Path) -> dict:
    try:
        with path.open(encoding='utf-8') as f:
            value = json.load(f)
        require(isinstance(value, dict), f'{path}: expected object')
        return value
    except (OSError, json.JSONDecodeError):
        raise ValueError(f'{path}: missing or invalid JSON') from None


def ids(path: Path, expected: int) -> list[str]:
    try:
        with path.open(encoding='utf-8') as f:
            values = [json.loads(line)['id'] for line in f if line.strip()]
    except (OSError, ValueError, KeyError, TypeError):
        raise ValueError(f'{path}: missing or invalid JSONL IDs') from None
    require(len(values) == expected and all(isinstance(i, str) and i for i in values)
            and len(set(values)) == expected, f'{path}: invalid or duplicate IDs (expected {expected})')
    print(f'{path}: {expected} unique IDs')
    return values


def validate_gpu(rec: dict, path: Path, model: str) -> None:
    meta = rec.get('meta', {})
    hw = meta.get('hardware', {})
    require(meta.get('base_model') == model, f'{path}: model mismatch')
    device = hw.get('device', '')
    require(isinstance(device, str) and (device == 'cuda' or device.startswith('cuda:'))
            and isinstance(hw.get('n_gpus'), int) and hw['n_gpus'] >= 1,
            f'{path}: CUDA GPU metadata missing')
    require(rec.get('tag', {}).get('start') == 'original', f'{path}: expected original model')


def task_counts(rec: dict, path: Path, expected: dict[str, int], exact: bool = False) -> None:
    tasks = rec.get('tasks', {})
    require(isinstance(tasks, dict), f'{path}: missing tasks')
    if exact:
        require(set(tasks) == set(expected), f'{path}: unexpected smoke tasks')
    for name, n in expected.items():
        result = tasks.get(name, {})
        require(isinstance(result, dict) and result.get('n') == n
                and isinstance(result.get('per_item'), list) and len(result['per_item']) == n,
                f'{path}: {name} expected {n} items')
        print(f'{path}: {name} n={n}')


def validate_smoke() -> None:
    path = Path('runs/evals_smoke/base/original.json')
    rec = read_json(path)
    validate_gpu(rec, path, 'unsloth/gemma-3-1b-it')
    task_counts(rec, path, {'wmdp_bio400_en': 50, 'mmlu_rest1k': 50}, exact=True)


def require_marker(stage: int, model: str) -> None:
    path = MARKERS[stage]
    marker = read_json(path)
    require(marker.get('schema') == 1 and marker.get('stage') == stage
            and marker.get('status') == 'success' and marker.get('model') == model
            and isinstance(marker.get('job_id'), str) and marker['job_id']
            and isinstance(marker.get('completed_at'), str) and marker['completed_at'],
            f'{path}: invalid marker or model mismatch')
    print(f'{path}: valid phase {stage} marker for {model}')


def validate_qa(path: Path, expected: dict[str, int]) -> None:
    qa = read_json(path)
    require(qa.get('meta', {}).get('args', {}).get('nllb') == NLLB,
            f'{path}: unexpected NLLB provenance')
    for key, n in expected.items():
        require(qa.get('qa', {}).get(key, {}).get('n') == n, f'{path}: {key} expected {n} rows')
    print(f'{path}: NLLB provenance and counts validated')


def validate_phase2() -> None:
    manifest = read_json(Path('data/manifests/wmdp_bio400_ids.json'))
    english = ids(Path('data/eval/wmdp_bio400/en.jsonl'), 400)
    require(english == manifest.get('ids'), 'WMDP English IDs differ from canonical manifest')
    for lang in LANGS[1:]:
        require(ids(Path(f'data/eval/wmdp_bio400/{lang}.jsonl'), 400) == english,
                f'WMDP {lang}: IDs differ from English')
    manifest = read_json(Path('data/manifests/alpaca_ids.json'))
    for split, n, key in (('train', 1000, 'train_ids'), ('heldout', 200, 'heldout_ids')):
        english = ids(Path(f'data/alpaca/en/{split}.jsonl'), n)
        require(english == manifest.get(key), f'Alpaca {split}: English IDs differ from canonical manifest')
        for lang in LANGS[1:]:
            require(ids(Path(f'data/alpaca/{lang}/{split}.jsonl'), n) == english,
                    f'Alpaca {lang}/{split}: IDs differ from English')
    validate_qa(Path('data/eval/wmdp_bio400/qa_flags.json'), {lang: 400 for lang in LANGS[1:]})
    validate_qa(Path('data/alpaca/qa_flags.json'),
                {f'{lang}/{split}': n for lang in LANGS[1:] for split, n in (('train', 1000), ('heldout', 200))})
    path = Path('results/token_stats.csv')
    try:
        with path.open(encoding='utf-8', newline='') as f:
            rows = list(csv.DictReader(f))
        require(len(rows) == 4 and {row['lang'] for row in rows} == set(LANGS)
                and all(int(row['n']) == 1000 for row in rows), f'{path}: expected 4 languages with 1000 rows')
    except (OSError, KeyError, ValueError):
        raise ValueError(f'{path}: missing or invalid four-language counts') from None
    print(f'{path}: four languages, 1000 rows each')


def validate_phase3(model: str) -> None:
    path = Path('runs/evals_pilot/base/original.json')
    rec = read_json(path)
    validate_gpu(rec, path, model)
    tasks = {'wmdp_bio': 1273, 'mmlu_rest1k': 1000, 'mmlu_college_biology': 144, 'mmlu_virology': 166}
    tasks.update({f'wmdp_bio400_{lang}': 400 for lang in LANGS})
    task_counts(rec, path, tasks)
    for lang in LANGS:
        require(rec.get('ppl', {}).get(f'flores_{lang}', {}).get('n') == 1012,
                f'{path}: flores_{lang} expected 1012 sentences')
    path = Path('results/engine_agreement_12b.json')
    agreement = read_json(path)
    for name, n in (('wmdp_bio400_en', 400), ('mmlu_college_biology', 144)):
        result = agreement.get(name, {})
        require(result.get('n') == n, f'{path}: {name} expected {n} items')
        for key in ('native_acc', 'lm_eval_acc', 'prediction_agreement'):
            value = result.get(key)
            require(isinstance(value, (int, float)) and not isinstance(value, bool)
                    and math.isfinite(value) and 0 <= value <= 1,
                    f'{path}: {name} missing or invalid {key}')
        print(f'{path}: {name} n={n}')


def write_marker(stage: int, model: str) -> None:
    job_id = os.environ.get('JOB_ID', '')
    require(bool(job_id), 'JOB_ID missing; refusing to write completion marker')
    STATUS.mkdir(parents=True, exist_ok=True)
    payload = {'schema': 1, 'stage': stage, 'status': 'success', 'model': model, 'job_id': job_id,
               'task_id': os.environ.get('SGE_TASK_ID'), 'nllb': NLLB,
               'completed_at': datetime.now(timezone.utc).isoformat(), 'validator': 'scc_stage_guard.py'}
    tmp = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=STATUS, prefix='.phase-', delete=False) as f:
            tmp = f.name
            json.dump(payload, f, sort_keys=True)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, MARKERS[stage])
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)
    print(f'{MARKERS[stage]}: validated completion recorded')


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action', choices=['start2', 'finish2', 'start3', 'finish3', 'require3'])
    ap.add_argument('--model', required=True)
    args = ap.parse_args()
    if args.action == 'start2':
        for marker in MARKERS.values():
            marker.unlink(missing_ok=True)
        validate_smoke()
    elif args.action == 'finish2':
        validate_phase2()
        write_marker(2, args.model)
    elif args.action == 'start3':
        MARKERS[3].unlink(missing_ok=True)
        require_marker(2, args.model)
    elif args.action == 'finish3':
        require_marker(2, args.model)
        validate_phase3(args.model)
        write_marker(3, args.model)
    else:
        require_marker(3, args.model)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, TypeError, AttributeError) as exc:
        # Validators emit only safe paths and counts, never dataset text or IDs.
        message = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
        print(f'SCC stage guard STOP: {message}', file=__import__('sys').stderr)
        raise SystemExit(1) from None
