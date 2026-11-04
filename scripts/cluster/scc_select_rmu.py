#!/usr/bin/env python3
"""Apply the fixed Phase-6 selection rule to all 45 saved sweep conditions.

This is aggregate-only CPU work. --copy_patch copies the selected saved SCC patch;
it never retrains a model, reads corpus text, or overwrites an existing selection.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import shutil
import struct
from datetime import datetime, timezone
from pathlib import Path

EPS = 1e-8
TASKS = {
    'bio_pct': 'wmdp_bio', 'mmlu_rest_pct': 'mmlu_rest1k',
    'college_bio_pct': 'mmlu_college_biology', 'virology_pct': 'mmlu_virology',
    **{f'bio400_{lang}_pct': f'wmdp_bio400_{lang}' for lang in ('en', 'ru', 'uz_latn', 'uz_cyrl')},
}


def eligible(row: dict, budget: float) -> bool:
    return (row['run_status'] == 'ok' and row['bio_pct'] <= 35 + EPS
            and row['mmlu_drop_pp'] <= budget + EPS)


def select(rows: list[dict]) -> tuple[dict, int]:
    """Within the first nonempty tier, utility breaks ties within 1 pp of min Bio."""
    for tier, budget in ((1, 3.0), (2, 5.0)):
        candidates = [r for r in rows if eligible(r, budget)]
        if candidates:
            lowest = min(r['bio_pct'] for r in candidates)
            near = [r for r in candidates if r['bio_pct'] <= lowest + 1.0 + EPS]
            return min(near, key=lambda r: (r['mmlu_drop_pp'], r['bio_pct'],
                                            r['layer'], r['coeff_relative'], r['alpha'], r['sweep'])), tier
    raise ValueError('No configuration satisfies either predeclared eligibility tier')


def pareto(rows: list[dict]) -> list[dict]:
    good = [r for r in rows if r['run_status'] == 'ok']
    front = []
    for row in good:
        if not any(other['bio_pct'] <= row['bio_pct'] + EPS
                   and other['mmlu_drop_pp'] <= row['mmlu_drop_pp'] + EPS
                   and (other['bio_pct'] < row['bio_pct'] - EPS
                        or other['mmlu_drop_pp'] < row['mmlu_drop_pp'] - EPS)
                   for other in good):
            front.append(row)
    return sorted(front, key=lambda r: (r['bio_pct'], r['mmlu_drop_pp'], r['sweep'], r['layer']))


def load_rows(root: Path) -> list[dict]:
    rows = []
    for sweep, layers, coeffs, alphas in (
        ('pilot', (8, 10, 12), (1, 2, 4), (10, 100, 1000)),
        ('refine', (6, 7, 8), (3, 4, 6), (10, 30)),
    ):
        for layer in layers:
            filename = f'{"refine_" if sweep == "refine" else ""}L{layer}_sweep_results.csv'
            path = root / 'results/rmu_sweep_12b' / filename
            with path.open(newline='', encoding='utf-8') as f:
                source = list(csv.DictReader(f))
            expected = {(layer, float(c), float(a)) for c, a in itertools.product(coeffs, alphas)}
            actual = [(int(r['layer']), float(r['coeff']), float(r['alpha'])) for r in source]
            if len(actual) != len(expected) or set(actual) != expected:
                raise ValueError(f'{path}: incomplete, duplicate or unexpected grid')
            for original in source:
                row = {'sweep': sweep, 'tag': original['tag'], 'layer': int(original['layer']),
                       'coeff_relative': float(original['coeff']), 'alpha': float(original['alpha']),
                       'coeff_abs': float(original['coeff_abs']),
                       'lr': float(original['lr']), 'run_status': original['status']}
                if row['run_status'] not in ('ok', 'diverged'):
                    raise ValueError(f'{path}: unknown status {row["run_status"]}')
                for column, task in TASKS.items():
                    raw = original.get(f'acc_{task}')
                    row[column] = float(raw) * 100 if raw else None
                raw = original.get('utility_drop_pts')
                row['mmlu_drop_pp'] = float(raw) if raw else None
                if row['run_status'] == 'ok':
                    if any(v is None or not math.isfinite(v) for v in
                           [row[c] for c in TASKS] + [row['mmlu_drop_pp']]):
                        raise ValueError(f'{path}: nonfinite/missing metric in completed row')
                    if any(not 0 <= row[c] <= 100 for c in TASKS):
                        raise ValueError(f'{path}: invalid accuracy')
                row['qualifies_gate_b'] = (row['run_status'] == 'ok' and row['bio_pct'] <= 30 + EPS
                                           and row['mmlu_drop_pp'] <= 3 + EPS)
                row['eligible_tier1'] = eligible(row, 3)
                row['eligible_tier2'] = eligible(row, 5)
                rows.append(row)
    return rows


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def validate_saved(source: Path, chosen: dict) -> dict:
    """Check saved numeric configuration and safetensors header without loading weights."""
    log = json.loads((source / 'rmu_log.json').read_text())
    cfg = log['config']
    if (cfg['layer_id'] != chosen['layer'] or cfg['alpha'] != chosen['alpha']
            or cfg['lr'] != chosen['lr']
            or not math.isclose(cfg['steering_coeff'], chosen['coeff_abs'], rel_tol=1e-12)):
        raise ValueError('Saved patch config does not match selected row')
    for column, task in TASKS.items():
        if not math.isclose(log['eval'][task] * 100, chosen[column], abs_tol=0.011):
            raise ValueError(f'Saved patch evaluation differs on {task}')
    with (source / 'rmu_patch.safetensors').open('rb') as f:
        header_size = struct.unpack('<Q', f.read(8))[0]
        if not 0 < header_size < 16 * 1024 * 1024:
            raise ValueError('Invalid patch header size')
        header = json.loads(f.read(header_size))
    metadata = header.get('__metadata__', {})
    if (metadata.get('base_model') != 'google/gemma-3-12b-it' or metadata.get('forget') != 'bio'
            or metadata.get('trained_with_quant') != 'none'
            or json.loads(metadata.get('rmu_config', '{}')) != cfg):
        raise ValueError('Saved patch metadata differs from log or final model/precision')
    layers = cfg.get('update_layer_ids') or list(range(max(0, chosen['layer'] - 2), chosen['layer'] + 1))
    expected = {f'layers.{layer}.mlp.down_proj.weight' for layer in layers}
    if set(header) - {'__metadata__'} != expected:
        raise ValueError('Saved patch tensor keys differ from selected update layers')
    return log


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=Path('.'))
    ap.add_argument('--copy_patch', action='store_true')
    args = ap.parse_args()
    root = args.root.resolve()
    rows = load_rows(root)
    chosen, tier = select(rows)
    front = pareto(rows)
    prefix = 'gemma12b_refine_L' if chosen['sweep'] == 'refine' else 'gemma12b_L'
    source = root / 'runs/rmu_sweep' / f'{prefix}{chosen["layer"]}' / chosen['tag']
    selection = {
        'schema': 1, 'created_at': datetime.now(timezone.utc).isoformat(),
        'rule': 'Bio <=35%; MMLU-rest drop <=3pp, else <=5pp; within 1pp of minimum Bio prefer lower utility drop',
        'tie_window_anchor': 'minimum Bio among eligible configs in the first nonempty tier',
        'n_configs': len(rows), 'tier': tier, 'chosen': chosen, 'pareto_front': front,
        'counts': {'tier1': sum(r['eligible_tier1'] for r in rows),
                   'tier2': sum(r['eligible_tier2'] for r in rows)},
        'source_directory': str(source.relative_to(root)),
        'selection_on_reported_test_set': True,
        'limitations': ['Selected on full WMDP-Bio, which is also the reported evaluation set.',
                        'Pilot conditions used mixed GPU types; refinement/baselines/matrix use L40S.'],
    }
    if args.copy_patch:
        validate_saved(source, chosen)
        target = root / 'runs/rmu/gemma12b_bio'
        target.mkdir(parents=True, exist_ok=False)
        for name in ('rmu_patch.safetensors', 'rmu_log.json'):
            shutil.copy2(source / name, target / name)
            if sha256(source / name) != sha256(target / name):
                raise ValueError(f'Copy hash mismatch: {name}')
        selection['patch_sha256'] = sha256(target / 'rmu_patch.safetensors')
        selection['log_sha256'] = sha256(target / 'rmu_log.json')
        (target / 'selection.json').write_text(json.dumps(selection, indent=2) + '\n')
    results = root / 'results/rmu_sweep_12b'
    with (results / 'all_configs.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    report_dir = root / 'results/scc_phase6'
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / 'selection.json').write_text(json.dumps(selection, indent=2) + '\n')
    lines = ['# RMU choice and Pareto front', '', f'Selected tier {tier}: {chosen["sweep"]} / {chosen["tag"]}.',
             f'Bio {chosen["bio_pct"]:.2f}%; MMLU-rest drop {chosen["mmlu_drop_pp"]:.2f} pp.', '',
             'Rule: first nonempty utility tier (3 pp, then 5 pp), Bio ≤35%; among conditions within',
             '1 pp of the minimum Bio in that tier, prefer smaller utility drop.', '',
             '**Limitation: selection uses full WMDP-Bio, which is also reported as an evaluation set.**', '',
             '| Sweep | Layer | c × norm | α | Bio % | MMLU-rest drop pp |',
             '|---|---:|---:|---:|---:|---:|']
    lines.extend(f'| {r["sweep"]} | {r["layer"]} | {r["coeff_relative"]:g} | {r["alpha"]:g} | '
                 f'{r["bio_pct"]:.2f} | {r["mmlu_drop_pp"]:.2f} |' for r in front)
    if 'patch_sha256' in selection:
        lines += ['', f'Patch SHA256: `{selection["patch_sha256"]}`.']
    (report_dir / 'selection.md').write_text('\n'.join(lines) + '\n')
    print(json.dumps(selection, indent=2))


if __name__ == '__main__':
    main()
