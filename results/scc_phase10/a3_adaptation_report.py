"""A3: describe adaptation at step0, best early checkpoint, and step300.

CPU only, without changing records, admitted sources, or continuation gates.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'scripts'))
import pandas as pd
from analyze import filter_seeds
from xlu.eval.records import load_records


def summarize(records):
    groups = {}
    for record in records:
        tag = record['tag']
        if tag.get('ft_lang') is None:
            continue
        for name, result in record.get('ppl', {}).items():
            metric = 'loss' if name.startswith('heldout_') else 'ppl'
            group = (tag['start'], tag['ft_lang'], tag['seed'], name, metric)
            step = tag['step']
            if step in groups.setdefault(group, {}):
                raise ValueError('Duplicate adaptation step for the same model and metric')
            groups[group][step] = result.get(metric)
    rows, notes = [], []
    for (start, lang, seed, name, metric), values in sorted(groups.items()):
        ident = {'start': start, 'ft_lang': lang, 'seed': seed, 'metric_name': name, 'metric': metric}
        usable = {step: value for step, value in values.items()
                  if isinstance(value, (int, float)) and math.isfinite(value)}
        early = [step for step in (10, 30, 100) if step in usable]
        row = {**ident, **{f'step{step}': usable.get(step) for step in (0, 10, 30, 100, 300)},
               'policy': 'A3 report-only; never a continuation gate'}
        if len(early) != 3 or 0 not in usable or 300 not in usable:
            notes.append({**ident, 'note': 'Missing/nonfinite adaptation values; reported without stopping',
                          'available_steps': sorted(usable)})
        if early:
            best = min(early, key=lambda step: (usable[step], step))
            row.update(best_early_step=best, best_early_value=usable[best])
            if usable.get(0, 0) > 0:
                row['early_relative_drop_pct'] = 100 * (1 - usable[best] / usable[0])
                row['step300_over_step0'] = usable.get(300, float('nan')) / usable[0]
            if usable[best] > 0:
                row['step300_over_best_early'] = usable.get(300, float('nan')) / usable[best]
        rows.append(row)
    return pd.DataFrame(rows), notes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evals_root', type=Path, nargs='+', required=True)
    parser.add_argument('--seeds', type=int, nargs='+')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if any(args.out.resolve().is_relative_to((ROOT / folder).resolve()) for folder in ('results/analysis', 'results/scc_phase6')):
        raise ValueError('Frozen output is not a destination')
    inputs = {str(path): hashlib.sha256(path.read_bytes()).hexdigest()
              for folder in args.evals_root for path in folder.rglob('*.json')}
    frame, notes = summarize(filter_seeds(load_records(args.evals_root), args.seeds))
    args.out.mkdir(parents=True, exist_ok=True)
    output = args.out / 'adaptation_report_only.csv'
    if output.exists():
        raise ValueError('Preserve prior adaptation report before an audited rerun')
    frame.to_csv(output, index=False)
    if any(hashlib.sha256(Path(p).read_bytes()).hexdigest() != h for p, h in inputs.items()):
        raise ValueError('Input record changed during CPU reporting')
    metadata = {'decision_file': 'docs/scc_executor_prompt_phase10e_decision.md', 'decision': 'A3',
                'adaptation_is_a_gate': False, 'notes': notes, 'metric_rows': len(frame),
                'inputs_sha256': inputs, 'records_unchanged': True,
                'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (args.out / 'adaptation_report_metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps({'adaptation_metric_rows': len(frame), 'notes': len(notes), 'report_only': True}))


if __name__ == '__main__':
    main()
