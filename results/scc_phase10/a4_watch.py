"""Current-chat monitor, not a scheduled automation. No qsub or model loads.

Observe every15min; return to the executor for isolated retries/analysis submission.
Stop transport immediately on SSH loss. Persist all job IDs/accounting/progress.
"""
from pathlib import Path
import argparse
import json
import re
import shlex
import subprocess
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
RESULT = ROOT / 'results/scc_phase10'
REMOTE = '/projectnb/cs599b1/projects/zfmsai/xlu_private/cs599b1-project'
NY = ZoneInfo('America/New_York')


def transport_condition(returncode, error):
    if returncode == 255 or re.search(r'Permission denied|Connection .*closed|Connection reset|Broken pipe|ControlSocket|kex_exchange', error, re.I):
        return 5
    if any(text in error for text in ('fingerprint', 'frozen file changed', 'patch hash changed', 'artifact changed', 'frozen data changed', 'frozen eval tree changed', 'frozen result tree changed')):
        return 1
    return None


def timestamp(value):
    try:
        result = datetime.fromisoformat(value)
    except ValueError:
        result = datetime.strptime(value, '%a %b %d %H:%M:%S %Y')
    return (result.replace(tzinfo=NY) if result.tzinfo is None else result).astimezone(timezone.utc)


def target(job, task):
    if job['kind'].startswith('matrix'):
        return 'matrix-' + str(task - 1)
    if job['kind'].startswith('addon'):
        return 'addon-' + str(task - 1)
    return job['kind']


def assess(ledger, accounting, observation, now):
    verified = set(ledger.get('verified_targets', [])) | set(observation['verified_new'])
    matrix = {x for x in verified if x.startswith('matrix-')}
    rows = {(r['id'], r['task_id']): r for r in accounting['jobs']}
    for row in observation['accounting']:
        rows[row['id'], row['task_id']] = row
    total = sum(row['gpu_hours'] for row in rows.values())
    by_job = {job['id']: job for job in ledger['jobs']}
    finished = [row['wall_seconds'] for row in rows.values() if by_job.get(row['id'], {}).get('kind', '').startswith('matrix') and row['failed'] == row['exit_status'] == 0]
    seconds_per_run = max(2640, sum(finished) / len(finished) if finished else 0)
    if any(row['wall_seconds'] > 5400 for row in rows.values()):
        return {'event': 'hard_stop', 'condition': 7, 'reason': 'A completed task wall exceeds90min'}
    if any(item.get('full_wall_seconds', 0) > 5400 for item in observation['verified_new'].values()):
        return {'event': 'hard_stop', 'condition': 7, 'reason': 'A completed CLI wall exceeds90min'}
    progress = timestamp(ledger.get('resource_progress_at_utc', ledger['resumed_at_utc']))
    running_gpu = False
    for row in observation['scheduler']:
        start = row.get('JAT_start_time')
        if row.get('state') in ('r', 't') and start:
            began = timestamp(start)
            if (now - began).total_seconds() > 5400:
                return {'event': 'hard_stop', 'condition': 7, 'reason': 'A running task wall exceeds90min', 'scheduler': row}
            if by_job[int(row['JB_job_number'])].get('gpu_type') == 'L40S':
                running_gpu = True
                seconds_per_run = max(seconds_per_run, (now - began).total_seconds())
                progress = max(progress, began)
    for row in rows.values():
        if row['gpu']:
            progress = max(progress, timestamp(row['end_time']))
    forecast = total + (16 - len(matrix)) * seconds_per_run / 3600 * 1.1
    if forecast > 20:
        return {'event': 'hard_stop', 'condition': 3, 'reason': 'Projected Phase10 GPU time over20h', 'projected_gpu_hours': forecast}
    waiting_gpu = any(row.get('state') == 'qw' and by_job[int(row['JB_job_number'])].get('gpu_type') == 'L40S' for row in observation['scheduler'])
    if waiting_gpu and not running_gpu and (now - progress).total_seconds() > 21600:
        return {'event': 'hard_stop', 'condition': 4, 'reason': 'L40S resource wait exceeds6h'}
    failures = []
    for row in rows.values():
        job = by_job.get(row['id'])
        if not job or not job['kind'].startswith(('matrix', 'addon', 'analysis_')) or row['failed'] == row['exit_status'] == 0:
            continue
        name = target(job, row['task_id'])
        if name in verified:
            continue
        if job.get('retry_for_target'):
            return {'event': 'hard_stop', 'condition': 2, 'reason': 'Isolated retry also failed', 'target': name, 'accounting': row}
        if not any(j.get('retry_for_target') == name for j in ledger['jobs']):
            failures.append({'target': name, 'accounting': row})
    if failures:
        return {'event': 'needs_retry', 'failures': failures}
    if all('matrix-' + str(i) in verified for i in range(6)) and all('addon-' + str(i) in verified for i in range(2)) and not any(j['kind'] == 'analysis_balanced' for j in ledger['jobs']):
        return {'event': 'balanced_ready'}
    if len(matrix) == 16 and all('addon-' + str(i) in verified for i in range(2)) and not any(j['kind'] == 'analysis_final' for j in ledger['jobs']):
        return {'event': 'final_ready'}
    if 'final' in observation['analyses']:
        return {'event': 'final_analysis_done'}
    return {'event': 'watching', 'verified_matrix_runs': len(matrix), 'completed_gpu_hours': total,
            'projected_gpu_hours': forecast, 'forecast_minutes_per_remaining_run': seconds_per_run / 60 * 1.1, 'resource_progress_at_utc': progress.isoformat()}


def persist(ledger, accounting, observation, event):
    agents = (ROOT / 'AGENTS.md').read_text()
    known = {(row['id'], row['task_id']): row for row in accounting['jobs']}
    for row in observation['accounting']:
        k = row['id'], row['task_id']
        if k in known:
            assert all(known[k][field] == row[field] for field in ('wall_seconds', 'failed', 'exit_status'))
        known[k] = row
    accounting['jobs'] = list(known.values())
    accounting['total_gpu_hours'] = sum(row['gpu_hours'] for row in known.values())
    accounting['complete'] = False
    accounting['note'] = 'A3/A4 execution; adaptation is report-only; all completed actual GPU time includes failures and retries. Future work remains.'
    for ident, raw in observation.get('qacct_raw', {}).items():
        (RESULT / f'accounting_{ident}.txt').write_text(raw)
    new = observation['verified_new']
    ledger.setdefault('verified_targets', [])
    ledger['verified_targets'] = sorted(set(ledger['verified_targets']) | set(new))
    ledger.setdefault('verified_matrix', {}).update({k: v for k, v in new.items() if k.startswith('matrix-')})
    for job in ledger['jobs']:
        rows = [row for row in known.values() if row['id'] == job['id']]
        if job['kind'].startswith(('matrix', 'addon', 'analysis_')) and {r['task_id'] for r in rows} >= set(job['tasks']):
            job['state'] = 'complete' if all(r['failed'] == r['exit_status'] == 0 for r in rows) else 'ended'
        if rows:
            job['tasks_state'] = {str(row['task_id']): {**job.get('tasks_state', {}).get(str(row['task_id']), {}), **row, 'completion_receipt': target(job, row['task_id']) in ledger['verified_targets']} for row in rows}
    accounting['active_or_unverified_jobs'] = [{k: job[k] for k in ('id', 'kind', 'tasks', 'state')} for job in ledger['jobs'] if job.get('state') not in ('complete', 'ended', 'complete_with_A1_A2_posthoc_exception', 'failed_validation_STOP')]
    accounting['executed_jobs_accounting_complete'] = not accounting['active_or_unverified_jobs']
    ledger['last_observed_at_utc'] = observation['observed_at_utc']
    ledger['completed_gpu_hours'] = accounting['total_gpu_hours']
    ledger['last_A4_event'] = event
    if 'resource_progress_at_utc' in event:
        ledger['resource_progress_at_utc'] = event['resource_progress_at_utc']
    if event['event'] == 'hard_stop':
        ledger.update(execution_stopped=True, stop_reason=event['reason'], status='A4 hard STOP: ' + event['reason'])
    else:
        count = sum(k.startswith('matrix-') for k in ledger['verified_targets'])
        ledger.update(status=f'{count}/16 matrix runs verified; A4 monitoring; adaptation report-only', execution_stopped=False)
    for name, value in [('submissions.json', ledger), ('job_accounting.json', accounting)]:
        (RESULT / name).write_text(json.dumps(value, indent=2) + '\n')
    saved = dict(observation)
    saved.pop('qacct_raw', None)
    (RESULT / 'last_observation_A4.json').write_text(json.dumps(saved, indent=2) + '\n')
    old = next(line for line in agents.splitlines() if line.startswith('| scc | Phase 10:'))
    agents = agents.replace(old, '| scc | Phase 10: Chinese + unlearned seeds3–4 + final analysis | ' + ledger['status'] + '; completed GPU' + f'{accounting["total_gpu_hours"]:.3f}h |')
    if new:
        stamp = datetime.now(NY).strftime('%Y-%m-%d %H:%M ET')
        items = '; '.join(k + '/job' + v['job_id'] + ('/Bio300=' + f'{100*v["full_bio_by_step"]["300"]:.3f}%' if 'full_bio_by_step' in v else '') for k, v in new.items())
        agents = agents.replace('## 6. Results log\n', '## 6. Results log\n- ' + stamp + ' — **New Phase10 receipts verified:** ' + items + '.\n  Actual completed GPU' + f'{accounting["total_gpu_hours"]:.6f}h; all admitted fingerprints match; adaptation report-only under A3.\n', 1)
        agents = agents.replace('## 9. Changelog\n', '## 9. Changelog\n- ' + datetime.now(NY).strftime('%Y-%m-%d') + ' — Verified new Phase10 completion receipts/accounting under A4: ' + ', '.join(new) + '.\n', 1)
    (ROOT / 'AGENTS.md').write_text(agents)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--once', action='store_true')
    parser.add_argument('--interval', type=int, default=900)
    args = parser.parse_args()
    while True:
        ledger = json.loads((RESULT / 'submissions.json').read_text())
        accounting = json.loads((RESULT / 'job_accounting.json').read_text())
        command = 'cd ' + shlex.quote(REMOTE) + ' && . scripts/cluster/scc_env.sh && uv run --no-sync python results/scc_phase10/a4_probe.py'
        result = subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=20', 'scc', command], text=True, capture_output=True)
        if result.returncode:
            error = (result.stdout + '\n' + result.stderr).strip()
            condition = transport_condition(result.returncode, error)
            event = {'event': 'hard_stop' if condition else 'monitor_note', 'condition': condition, 'reason': error, 'returncode': result.returncode}
            empty = {'accounting': [], 'verified_new': {}, 'scheduler': [], 'analyses': {}, 'observed_at_utc': datetime.now(timezone.utc).isoformat()}
            persist(ledger, accounting, empty, event)
            print(json.dumps(event), flush=True)
            if condition or args.once:
                return
        else:
            observation = json.loads(result.stdout)
            event = assess(ledger, accounting, observation, datetime.now(timezone.utc))
            persist(ledger, accounting, observation, event)
            # Ledger upload only; do not sync inference source while jobs run.
            synced = subprocess.run(['rsync', '-az', '-e', 'ssh -o BatchMode=yes', str(RESULT / 'submissions.json'), str(RESULT / 'job_accounting.json'), 'scc:' + REMOTE + '/results/scc_phase10/'], text=True, capture_output=True)
            if synced.returncode:
                condition = transport_condition(synced.returncode, synced.stderr)
                event = {'event': 'hard_stop' if condition else 'monitor_note', 'condition': condition, 'reason': 'Ledger transfer note: ' + synced.stderr}
                persist(ledger, accounting, observation, event)
                print(json.dumps(event), flush=True)
                if condition or args.once:
                    return
            print(json.dumps({**event, 'observed_at_utc': observation['observed_at_utc'], 'new_verified': list(observation['verified_new']), 'scheduler': observation['scheduler']}), flush=True)
            if args.once or event['event'] != 'watching':
                return
        time.sleep(args.interval)


if __name__ == '__main__':
    main()
