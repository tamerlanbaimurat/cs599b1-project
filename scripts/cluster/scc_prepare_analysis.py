#!/usr/bin/env python3
"""Verify admitted final-run outputs and prepare a stable seed-0 analysis snapshot."""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import scc_final_guard as guard

SNAPSHOT = Path('runs/evals_seed0_snapshot')
METADATA = Path('runs/scc_status/evals_seed0_snapshot.json')


def expected_records(tasks):
    sources = []
    for start in guard.STARTS:
        guard.verify_done('baseline', start)
        sources.extend(guard.targets('baseline', start))
    for task in tasks:
        guard.verify_done('matrix', task)
        sources.extend(guard.targets('matrix', task))
    expected_count = 2 + len(tasks) * len(guard.STEPS)
    guard.require(len(sources) == expected_count and len(set(sources)) == expected_count,
                  'unexpected evaluation target count')
    for start in guard.STARTS:
        done = guard.read(guard.ADMISSION / 'done' / f'baseline-{start}.json')
        guard.require(done['targets'] == [str(p) for p in guard.targets('baseline', start)],
                      f'baseline {start}: completion targets mismatch')
    for task in tasks:
        done = guard.read(guard.ADMISSION / 'done' / f'matrix-{task}.json')
        guard.require(done['targets'] == [str(p) for p in guard.targets('matrix', task)],
                      f'matrix {task}: completion targets mismatch')
    hashes = {}
    for start in guard.STARTS:
        hashes.update(guard.read(guard.ADMISSION / 'done' / f'baseline-{start}.json')['hashes'])
    for task in tasks:
        hashes.update(guard.read(guard.ADMISSION / 'done' / f'matrix-{task}.json')['hashes'])
    guard.require(set(hashes) == {str(p) for p in sources}, 'completion receipt hashes do not match expected records')
    return {p: hashes[str(p)] for p in sources}


def snapshot_files(snapshot):
    guard.require(snapshot.is_dir() and not snapshot.is_symlink(), f'{snapshot}: invalid snapshot directory')
    files = {}
    for p in snapshot.rglob('*'):
        guard.require(not p.is_symlink(), f'{snapshot}: symbolic links are not allowed')
        if p.is_file():
            files[str(p.relative_to(snapshot))] = guard.sha(p)
        else:
            guard.require(p.is_dir(), f'{snapshot}: unexpected filesystem entry')
    return files


def write_metadata(data):
    METADATA.parent.mkdir(parents=True, exist_ok=True)
    # Keep incomplete temporary metadata on failure for inspection.
    with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=METADATA.parent,
                                     prefix='.seed0-metadata-', delete=False) as f:
        json.dump(data, f, sort_keys=True, indent=2)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())
        name = f.name
    os.replace(name, METADATA)


def prepare_seed0(sources):
    hashes = {str(p.relative_to(guard.EVAL)): digest for p, digest in sources.items()}
    guard.require(len(hashes) == 42, 'seed-0 snapshot requires exactly 42 records')
    if SNAPSHOT.exists() or SNAPSHOT.is_symlink():
        guard.require(snapshot_files(SNAPSHOT) == hashes,
                      f'{SNAPSHOT}: existing snapshot has changed, missing or extra files')
        state = 'reused'
    else:
        SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
        tmp = Path(tempfile.mkdtemp(prefix='.evals-seed0-snapshot-', dir=SNAPSHOT.parent))
        print(f'Building snapshot in {tmp}; partial files are preserved if preparation fails.')
        for source in sources:
            relative = source.relative_to(guard.EVAL)
            target = tmp / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            guard.require(guard.sha(target) == hashes[str(relative)], f'{target}: copied record hash mismatch')
        guard.require(snapshot_files(tmp) == hashes, 'temporary snapshot contents do not match receipts')
        guard.require(not SNAPSHOT.exists() and not SNAPSHOT.is_symlink(), f'{SNAPSHOT}: already exists')
        # All cooperating preparation/guard operations share the final_guard.lock.
        os.rename(tmp, SNAPSHOT)
        state = 'created'
    write_metadata({'schema': 1, 'snapshot': str(SNAPSHOT), 'record_count': len(hashes),
                    'record_sha256': hashes, 'admission_sha256': guard.sha(guard.ADMISSION / 'receipt.json'),
                    'status': state, 'checked_at_utc': datetime.now(timezone.utc).isoformat()})
    print(f'{SNAPSHOT}: {state}, 42 verified records')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--mode', required=True, choices=('seed0', 'final'))
    ap.add_argument('--model', default='google/gemma-3-12b-it')
    ap.add_argument('--patch', default='runs/rmu/gemma12b_bio/rmu_patch.safetensors')
    args = ap.parse_args()
    lock_path = Path('runs/scc_status/final_guard.lock')
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        guard.load_receipt(args.model, args.patch)
        guard.guard_clean()
        if args.mode == 'seed0':
            prepare_seed0(expected_records(list(range(8))))
        else:
            sources = expected_records(list(range(24)))
            actual = set(guard.EVAL.rglob('*.json'))
            guard.require(actual == set(sources), 'final evaluation tree has missing or extra JSON records')
            print(f'{guard.EVAL}: all 122 final records and 26 completion receipts verified')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f'Analysis preparation STOP: {exc}', file=sys.stderr)
        raise SystemExit(1) from None
