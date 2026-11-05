#!/usr/bin/env python3
"""Require space for twice all 96 adapter checkpoints before matrix tasks 2–24.

Uses the largest measured task-1 checkpoint directory, project quota when
available, and filesystem available bytes. Does not delete files or load models.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def quota_available(output: str, project: str) -> int | None:
    for line in output.splitlines():
        columns = line.split()
        if len(columns) >= 5 and columns[0] == project:
            try:
                quota, used = (float(columns[i].replace(',', '')) for i in (1, 3))
            except ValueError:
                return None
            # pquota labels GB; decimal bytes are conservative if its display uses GiB.
            return max(0, int((quota - used) * 1_000_000_000))
    return None


def assess(checkpoint_bytes: list[int], filesystem_free: int, quota_free: int | None, n_runs: int = 24) -> dict:
    if len(checkpoint_bytes) != 4 or min(checkpoint_bytes) <= 0:
        raise ValueError('Expected four nonempty measured adapter checkpoint directories')
    if n_runs < 1:
        raise ValueError('n_runs must be positive')
    estimate = max(checkpoint_bytes) * n_runs * 4
    available = min(filesystem_free, quota_free) if quota_free is not None else filesystem_free
    return {'measured_checkpoint_bytes': checkpoint_bytes, 'bytes_per_checkpoint_planning': max(checkpoint_bytes),
            'n_runs': n_runs, 'checkpoints_per_run': 4, 'estimated_total_checkpoint_bytes': estimate,
            'required_free_bytes': 2 * estimate, 'filesystem_available_bytes': filesystem_free,
            'quota_available_bytes': quota_free, 'effective_available_bytes': available,
            'passed': available >= 2 * estimate}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', default='/projectnb/cs599b1')
    ap.add_argument('--first_run', type=Path, default=Path('runs/ft/unlearned/en/seed0'))
    ap.add_argument('--out', type=Path, default=Path('results/scc_phase6/disk_preflight.json'))
    ap.add_argument('--n_runs',type=int,default=24)
    args = ap.parse_args()
    if (Path('results/scc_phase10/frozen_phase9.json').exists()
            and args.out.resolve().is_relative_to(Path('results/scc_phase6').resolve())):
        ap.error('results/scc_phase6 is frozen; choose a Phase10 output')
    sizes = []
    for step in (10, 30, 100, 300):
        path = args.first_run / f'checkpoint-{step}'
        if not (path / 'adapter_config.json').is_file() or not any(path.glob('adapter_model.*')):
            raise SystemExit(f'STOP: missing completed adapter checkpoint {path}')
        sizes.append(sum(p.stat().st_size for p in path.rglob('*') if p.is_file()))
    quota_free = None
    status = 'unavailable; filesystem availability used'
    if shutil.which('pquota'):
        result = subprocess.run(['pquota'], text=True, capture_output=True, timeout=30)
        if result.returncode == 0:
            quota_free = quota_available(result.stdout, args.project)
            if quota_free is not None:
                status = 'pquota parsed; minimum of quota and filesystem availability used'
    report = assess(sizes, shutil.disk_usage(args.project).free, quota_free,args.n_runs)
    report.update(schema=1, checked_at_utc=datetime.now(timezone.utc).isoformat(), project=args.project,
                  first_run=str(args.first_run), quota_check=status,
                  estimate_method=f'largest measured checkpoint directory × {args.n_runs} runs × 4 checkpoints; require 2× total')
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    if not report['passed']:
        raise SystemExit('STOP: free project space is below twice the projected adapter checkpoints')


if __name__ == '__main__':
    main()
