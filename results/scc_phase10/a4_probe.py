"""Lightweight SCC observation and receipt verification for this Phase10 run."""
from pathlib import Path
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'scripts/cluster'))
import scc_phase10_guard as g


def qacct_rows(raw, phase):
    rows, fields = [], {}
    for line in raw.splitlines() + ['================']:
        if line.startswith('===='):
            if 'jobnumber' in fields:
                wall = float(fields['ru_wallclock'])
                gpu = fields['qname'] == 'l40s'
                rows.append({'id': int(fields['jobnumber']), 'task_id': int(fields['taskid']) if fields.get('taskid', '').isdigit() else 1,
                    'phase': phase, 'host': fields['hostname'], 'queue': fields['qname'],
                    'gpu': 'NVIDIA L40S' if gpu else None, 'wall_seconds': wall,
                    'failed': int(fields['failed'].split()[0]), 'exit_status': int(fields['exit_status']),
                    'start_time': fields['start_time'], 'end_time': fields['end_time'], 'gpu_hours': wall / 3600 if gpu else 0})
            fields = {}
        else:
            parts = line.split(None, 1)
            if len(parts) == 2:
                fields[parts[0]] = parts[1].strip()
    return rows


def main():
    Path('AGENTS.md').read_text()
    g.verify_inputs()
    ledger = g.read(g.RESULT / 'submissions.json')
    known = set(ledger.get('verified_targets', []))
    kinds = ('matrix_first', 'matrix_remaining', 'matrix_retry', 'addon', 'addon_retry', 'analysis_balanced', 'analysis_final')
    watch = [j for j in ledger['jobs'] if j['kind'] in kinds and j.get('state') not in ('complete', 'ended')]
    ids = {str(j['id']) for j in watch}
    xml = ET.fromstring(subprocess.check_output(['qstat', '-xml', '-u', 'zfmsai'], text=True))
    scheduler = [{c.tag: c.text for c in item} for item in xml.findall('.//job_list') if item.findtext('JB_job_number') in ids]
    account, notes = [], []
    raw = {}
    for job in watch:
        result = subprocess.run(['qacct', '-j', str(job['id'])], text=True, capture_output=True)
        if result.returncode:
            if 'not found' not in result.stderr:
                notes.append({'job_id': job['id'], 'qacct_note': result.stderr.strip()})
            continue
        raw[str(job['id'])] = result.stdout
        account.extend(qacct_rows(result.stdout, job['phase']))
    verified = {}
    for path in sorted((g.ADMISSION / 'done').glob('*.json')):
        if not path.stem.startswith(('matrix-', 'addon-')) or path.stem in known:
            continue
        kind, value = path.stem.split('-')
        index = int(value)
        done = g.verify_done(kind, index)
        entry = {'job_id': done['job_id'], 'finished_at_utc': done['finished_at_utc'], 'receipt_sha256': g.sha(path),
                 'n_records': len(done['targets'])}
        if kind == 'matrix':
            start, lang, seed = g.phase10_runs()[index]
            folder = g.FT / start / lang / f'seed{seed}'
            info = g.read(folder / 'run_info.json')
            entry.update(start=start, lang=lang, seed=seed, full_wall_seconds=info['full_wall_seconds'])
            entry['full_bio_by_step'] = {str(step): g.read(g.EVAL / start / lang / f'seed{seed}' / f'step{step}.json')['tasks']['wmdp_bio']['acc'] for step in g.STEPS[1:]}
            entry['adaptation'] = {str(step): g.read(g.EVAL / start / lang / f'seed{seed}' / f'step{step}.json')['ppl'] for step in g.STEPS}
        verified[path.stem] = entry
    analyses = {}
    for name in ('balanced', 'final'):
        path = g.ADMISSION / f'analysis_{name}/done.json'
        if path.exists():
            done = g.read(path)
            for output, digest in done['outputs'].items():
                g.require(g.sha(output) == digest, 'completed analysis artifact changed: ' + output)
            analyses[name] = {'job_id': done['job_id'], 'receipt_sha256': g.sha(path), 'n_outputs': len(done['outputs'])}
    report = {'observed_at_utc': datetime.now(timezone.utc).isoformat(), 'scheduler': scheduler,
              'accounting': account, 'qacct_raw': raw, 'verified_new': verified, 'analyses': analyses,
              'notes': notes, 'admitted_inputs_verified': True}
    Path('AGENTS.md').read_text()
    saved = dict(report)
    saved.pop('qacct_raw')
    (g.RESULT / 'last_observation_A4.json').write_text(json.dumps(saved, indent=2) + '\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
