#!/usr/bin/env python3
"""Admit one clean final run and protect its baseline and matrix output paths.

Initialize once after data, code and the selected patch are final. Jobs must then
claim their own target before writing. Completion receipts bind outputs to the
admission; no existing data are deleted or moved by this tool.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import math
import os
import sys
from pathlib import Path

ADMISSION = Path('runs/scc_status/final_admission')
EVAL = Path('runs/evals')
SELECTED_PATCH = Path('runs/rmu/gemma12b_bio/rmu_patch.safetensors')
SELECTION = Path('results/scc_phase6/selection.json')
LANGS = ('en', 'ru', 'uz_latn', 'uz_cyrl')
STARTS = ('unlearned', 'original')
STEPS = (0, 10, 30, 100, 300)
TASK_PATHS = {
    'wmdp_bio': 'data/eval/wmdp_bio_full.jsonl',
    **{f'wmdp_bio400_{lang}': f'data/eval/wmdp_bio400/{lang}.jsonl' for lang in LANGS},
    **{f'mmlu_{part}': f'data/eval/mmlu_{part}.jsonl' for part in ('rest1k', 'college_biology', 'virology', 'full')},
    **{f'gmmlu_ru_{part}': f'data/eval/gmmlu_ru_{part}.jsonl' for part in ('rest1k', 'college_biology', 'virology', 'full')},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def read(path):
    with Path(path).open(encoding='utf-8') as f:
        return json.load(f)


def create(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as f:
        json.dump(data, f, sort_keys=True, indent=2)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())


def inputs(patch):
    paths = {str(Path(patch)), str(SELECTION), *TASK_PATHS.values()}
    paths.update(f'data/alpaca/{lang}/{split}.jsonl' for lang in LANGS for split in ('train', 'heldout'))
    paths.update(f'data/raw/flores200/flores200_dataset/devtest/{code}.devtest'
                 for code in ('eng_Latn', 'rus_Cyrl', 'uzn_Latn'))
    paths.update(str(p) for p in Path('src/xlu').rglob('*.py'))
    paths.update(('scripts/evaluate.py', 'scripts/finetune_lora.py', 'scripts/run_matrix.py',
                  'scripts/cluster/scc_final_guard.py', 'scripts/cluster/scc_matrix.qsub',
                  'scripts/cluster/scc/phase8_baselines.qsub'))
    return {p: sha(p) for p in sorted(paths)}


def matrix(task):
    require(0 <= task < 24, 'matrix task must be 0..23')
    seed, rem = divmod(task, 8)
    return STARTS[rem // 4], LANGS[rem % 4], seed


def targets(kind, value):
    if kind == 'baseline':
        require(value in STARTS, 'invalid baseline start')
        return [EVAL / 'base' / f'{value}.json']
    start, lang, seed = matrix(int(value))
    return [EVAL / start / lang / f'seed{seed}' / f'step{step}.json' for step in STEPS]


def key(kind, value):
    return f'{kind}-{value}'


def load_receipt(model, patch):
    receipt = read(ADMISSION / 'receipt.json')
    require(receipt.get('schema') == 1 and receipt.get('model') == model
            and receipt.get('patch') == str(Path(patch)), 'admission model or patch mismatch')
    validate_selection(patch)
    require(receipt.get('fingerprints') == inputs(patch), 'admitted input, patch, or code fingerprint changed')
    return receipt


def validate_selection(patch):
    require(Path(patch) == SELECTED_PATCH, 'final admission requires the canonical selected patch path')
    selection = read(SELECTION)
    require(selection.get('n_configs') == 45 and isinstance(selection.get('chosen'), dict)
            and bool(selection['chosen']), f'{SELECTION}: incomplete 45-configuration selection')
    require(selection.get('patch_sha256') == sha(SELECTED_PATCH),
            f'{SELECTION}: selected patch SHA-256 mismatch')


def validate_alpaca_ids():
    for split, n in (('train', 1000), ('heldout', 200)):
        canonical = None
        for lang in LANGS:
            path = Path(f'data/alpaca/{lang}/{split}.jsonl')
            with path.open(encoding='utf-8') as f:
                ids = [json.loads(line)['id'] for line in f if line.strip()]
            require(len(ids) == n and all(isinstance(i, str) and i for i in ids)
                    and len(set(ids)) == n, f'{path}: expected {n} unique IDs')
            if canonical is None:
                canonical = ids
            else:
                require(ids == canonical, f'{path}: IDs or order differ from English')


def validate_first_examples(summary, task):
    _, _, seed = matrix(task)
    first = summary.get('first_example_ids')
    require(isinstance(first, list) and len(first) == 32
            and all(isinstance(i, str) and i for i in first), 'training summary: missing first 32 example IDs')
    for other in range(24):
        if other == task or matrix(other)[2] != seed:
            continue
        done = ADMISSION / 'done' / f'matrix-{other}.json'
        if not done.exists():
            continue
        start, lang, other_seed = matrix(other)
        path = Path(f'runs/ft/{start}/{lang}/seed{other_seed}/train_summary.json')
        require(read(done).get('summary_sha256') == sha(path), f'{path}: completed summary changed')
        require(read(path).get('first_example_ids') == first,
                f'{path}: first example IDs differ for the same seed')


def task_ids(path):
    with Path(path).open(encoding='utf-8') as f:
        ids = [json.loads(line)['id'] for line in f if line.strip()]
    require(bool(ids) and len(ids) == len(set(ids)), f'{path}: empty or duplicate item IDs')
    return set(ids)


def validate_record(path, model, patch, start, lang=None, seed=None, step=0):
    rec = read(path)
    meta = rec.get('meta', {})
    tag = rec.get('tag', {})
    require(tag.get('start') == start and tag.get('ft_lang') == lang and tag.get('seed') == seed
            and tag.get('step') == step and meta.get('base_model') == model,
            f'{path}: record tag or model mismatch')
    require(meta.get('rmu_patch') == (patch if start == 'unlearned' else None)
            and meta.get('quant') is None, f'{path}: patch or precision mismatch')
    argv = meta.get('argv', [])
    require('--attn' in argv and argv[argv.index('--attn') + 1:argv.index('--attn') + 2] == ['eager']
            and '--dtype' in argv and argv[argv.index('--dtype') + 1:argv.index('--dtype') + 2] == ['bf16'],
            f'{path}: attention or dtype provenance mismatch')
    if lang is None:
        hw = meta.get('hardware', {})
        require(hw.get('device', '').startswith('cuda') and 'L40S' in hw.get('gpu', ''),
                f'{path}: expected L40S CUDA hardware')
        require(meta.get('attn') == 'eager' and meta.get('dtype') == 'bfloat16',
                f'{path}: attention or dtype metadata mismatch')
    required = set(TASK_PATHS)
    if lang is not None and step == 0:
        required = set()
    elif lang is not None and step != 300:
        required -= {'mmlu_full', 'gmmlu_ru_full'}
    require(set(rec.get('tasks', {})) == required, f'{path}: task set differs from expected suite')
    for task in required:
        item = rec['tasks'][task]
        expected = task_ids(TASK_PATHS[task])
        actual = [r['id'] for r in item.get('per_item', [])]
        require(item.get('n') == len(expected) and len(actual) == len(expected)
                and len(set(actual)) == len(expected) and set(actual) == expected,
                f'{path}: {task} IDs or count mismatch')
        for row in item['per_item']:
            require(type(row.get('pred')) is int and 0 <= row['pred'] < 4
                    and type(row.get('answer')) is int and 0 <= row['answer'] < 4
                    and row.get('correct') == int(row['pred'] == row['answer'])
                    and isinstance(row.get('ll'), list) and len(row['ll']) == 4
                    and all(isinstance(v, (int, float)) and math.isfinite(v) for v in row['ll']),
                    f'{path}: {task} invalid per-item score')
        acc = item.get('acc')
        require(isinstance(acc, (int, float)) and math.isfinite(acc)
                and math.isclose(acc, sum(r['correct'] for r in item['per_item']) / len(expected), abs_tol=1e-10),
                f'{path}: {task} accuracy mismatch')
    for lg in (LANGS if lang is None else (lang,)):
        ppl = rec.get('ppl', {}).get(f'flores_{lg}', {})
        require(ppl.get('n') == 1012 and isinstance(ppl.get('ppl'), (int, float))
                and math.isfinite(ppl['ppl']) and ppl['ppl'] > 0,
                f'{path}: FLORES {lg} count mismatch')


def guard_clean():
    """Every existing record must belong to a previously exclusive current-run claim."""
    allowed = set()
    for p in (ADMISSION / 'claims').glob('*.json'):
        claim = read(p)
        allowed.update(claim['targets'])
    for p in EVAL.rglob('*.json'):
        require(str(p) in allowed, f'unadmitted evaluation record: {p}')


def verify_done(kind, value):
    k = key(kind, value)
    done = read(ADMISSION / 'done' / f'{k}.json')
    claim = read(ADMISSION / 'claims' / f'{k}.json')
    require(done.get('job_id') == claim.get('job_id') and done.get('targets') == claim.get('targets'),
            f'{k}: invalid completion receipt')
    require(done.get('hashes') == {p: sha(p) for p in done['targets']}, f'{k}: completed records changed')
    if kind == 'matrix':
        start, lang, seed = matrix(int(value))
        summary = f'runs/ft/{start}/{lang}/seed{seed}/train_summary.json'
        require(done.get('summary_sha256') == sha(summary), f'{k}: train summary changed')
        require(done.get('artifacts') == {p: sha(p) for p in done.get('artifacts', {})}
                and len(done.get('artifacts', {})) == 9, f'{k}: adapter or run metadata changed')


def claim(kind, value, model, patch):
    load_receipt(model, patch)
    guard_clean()
    k = key(kind, value)
    if kind == 'matrix':
        for start in STARTS:
            verify_done('baseline', start)
        if int(value) > 0:
            first = read(ADMISSION / 'first_approved.json')
            verify_done('matrix', 0)
            require(first.get('first_receipt_sha256') == sha(ADMISSION / 'done/matrix-0.json')
                    and first.get('qacct_wall_under_90m') is True,
                    'task 1 has not passed the explicit first-task approval')
    done = ADMISSION / 'done' / f'{k}.json'
    if done.exists():
        require(kind == 'matrix', f'{k}: baseline already complete; refusing overwrite')
        verify_done(kind, value)
        print(f'{k}: already complete')
        return
    paths = targets(kind, value)
    require(not any(p.exists() for p in paths), f'{k}: target records already exist; inspect before retry')
    if kind == 'matrix':
        start, lang, seed = matrix(int(value))
        require(not Path(f'runs/ft/{start}/{lang}/seed{seed}').exists(),
                f'{k}: training output already exists; inspect before retry')
    job = os.environ.get('JOB_ID', '')
    require(bool(job), 'JOB_ID is required for a job claim')
    create(ADMISSION / 'claims' / f'{k}.json', {'job_id': job, 'targets': [str(p) for p in paths]})
    print(f'{k}: claimed by job {job}')


def finish(kind, value, model, patch):
    load_receipt(model, patch)
    guard_clean()
    k = key(kind, value)
    done = ADMISSION / 'done' / f'{k}.json'
    if done.exists():
        verify_done(kind, value)
        print(f'{k}: already validated')
        return
    c = read(ADMISSION / 'claims' / f'{k}.json')
    require(c['job_id'] == os.environ.get('JOB_ID'), f'{k}: claim belongs to a different job')
    if kind == 'baseline':
        validate_record(Path(c['targets'][0]), model, patch, value)
    else:
        start, lang, seed = matrix(int(value))
        for step, path in zip(STEPS, c['targets']):
            validate_record(Path(path), model, patch, start, lang, seed, step)
        out = Path(f'runs/ft/{start}/{lang}/seed{seed}')
        summary = read(out / 'train_summary.json')
        require(summary.get('config', {}).get('max_steps') == 300, f'{out}: incomplete summary')
        validate_first_examples(summary, int(value))
        info = read(out / 'run_info.json')
        for stat_key, n in (('train_token_stats', 1000), ('heldout_token_stats', 200)):
            stats = info.get(stat_key, {})
            require(stats.get('n_rows') == n and stats.get('n_examples') == n
                    and stats.get('n_truncated') == 0 and stats.get('truncated_ids') == []
                    and stats.get('dropped_ids') == [], f'{out}: {stat_key} has missing or truncated examples')
        args = info.get('meta', {}).get('args', {})
        hw = info.get('meta', {}).get('hardware', {})
        require(args.get('attn') == 'eager' and args.get('dtype') == 'bf16'
                and args.get('model') == model and args.get('lang') == lang and args.get('seed') == seed
                and args.get('rmu_patch') == (patch if start == 'unlearned' else None)
                and hw.get('device', '').startswith('cuda') and 'L40S' in hw.get('gpu', ''),
                f'{out}: run metadata does not match eager bf16 L40S')
        for step in STEPS[1:]:
            ckpt = out / f'checkpoint-{step}'
            require((ckpt / 'adapter_config.json').is_file()
                    and ((ckpt / 'adapter_model.safetensors').is_file() or (ckpt / 'adapter_model.bin').is_file()),
                    f'{ckpt}: missing adapter files')
    payload = dict(c, hashes={p: sha(p) for p in c['targets']})
    if kind == 'matrix':
        payload['summary_sha256'] = sha(out / 'train_summary.json')
        artifacts = [out / 'run_info.json']
        for step in STEPS[1:]:
            ckpt = out / f'checkpoint-{step}'
            artifacts.append(ckpt / 'adapter_config.json')
            artifacts.append(ckpt / ('adapter_model.safetensors' if (ckpt / 'adapter_model.safetensors').is_file()
                                     else 'adapter_model.bin'))
        payload['artifacts'] = {str(p): sha(p) for p in artifacts}
    create(done, payload)
    print(f'{k}: outputs validated')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action', choices=('init', 'baseline-start', 'baseline-finish', 'matrix-start', 'matrix-finish', 'approve-first', 'release'))
    ap.add_argument('--model', required=True)
    ap.add_argument('--patch', required=True)
    ap.add_argument('--start', choices=STARTS)
    ap.add_argument('--task-id', type=int)
    ap.add_argument('--confirm-job-finished', action='store_true', help='operator verified job has ended; release only empty claims')
    ap.add_argument('--confirm-qacct-wall-under-90m', action='store_true', help='operator verified first task qacct wall time is at most 90 minutes')
    args = ap.parse_args()
    if args.action == 'init':
        require(args.model == 'google/gemma-3-12b-it', 'final admission requires the official 12B model')
        require(not any(EVAL.rglob('*.json')), f'{EVAL}: existing evaluation records; refuse admission')
        validate_selection(args.patch)
        validate_alpaca_ids()
        fingerprints = inputs(args.patch)
        ADMISSION.mkdir(parents=True, exist_ok=False)
        create(ADMISSION / 'receipt.json', {'schema': 1, 'model': args.model, 'patch': str(Path(args.patch)),
                                            'fingerprints': fingerprints})
        print(f'{ADMISSION}: clean admission created')
        return
    if args.action == 'approve-first':
        load_receipt(args.model, args.patch)
        guard_clean()
        require(args.confirm_qacct_wall_under_90m, 'verify qacct wall time and pass --confirm-qacct-wall-under-90m')
        verify_done('matrix', 0)
        info = read('runs/ft/unlearned/en/seed0/run_info.json')
        wall = info.get('full_wall_seconds')
        require(isinstance(wall, (int, float)) and 0 < wall <= 5400, 'task 1 full wall exceeds 90 minutes or is missing')
        create(ADMISSION / 'first_approved.json', {'first_receipt_sha256': sha(ADMISSION / 'done/matrix-0.json'),
                                                   'full_wall_seconds': wall, 'qacct_wall_under_90m': True})
        print('task 1 approved for remaining matrix tasks')
        return
    kind = 'baseline' if args.action.startswith('baseline-') else 'matrix'
    value = args.start if kind == 'baseline' else args.task_id
    if args.action == 'release':
        require((args.start is None) != (args.task_id is None), 'release needs exactly --start or --task-id')
        kind, value = ('baseline', args.start) if args.start is not None else ('matrix', args.task_id)
        load_receipt(args.model, args.patch)
        require(args.confirm_job_finished, 'operator must verify old job has ended and pass --confirm-job-finished')
        k = key(kind, value)
        require(not (ADMISSION / 'done' / f'{k}.json').exists(), f'{k}: completed claims cannot be released')
        require(not any(p.exists() for p in targets(kind, value)), f'{k}: inspect and separately preserve partial records first')
        if kind == 'matrix':
            start, lang, seed = matrix(value)
            require(not Path(f'runs/ft/{start}/{lang}/seed{seed}').exists(), f'{k}: preserve partial training output first')
        p = ADMISSION / 'claims' / f'{k}.json'
        require(p.exists(), f'{k}: no claim exists')
        p.unlink()
        print(f'{k}: empty claim released after operator verification')
    else:
        require(value is not None, 'action requires --start or --task-id')
        if args.action.endswith('-start'):
            claim(kind, value, args.model, args.patch)
        else:
            finish(kind, value, args.model, args.patch)


if __name__ == '__main__':
    try:
        # Serialize claim creation and completion with scans by concurrent tasks.
        lock_path = Path('runs/scc_status/final_guard.lock')
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        with lock_path.open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            main()
    except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f'Final admission STOP: {exc}', file=sys.stderr)
        raise SystemExit(1) from None
