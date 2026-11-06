import importlib.util
from pathlib import Path
from datetime import datetime, timedelta, timezone

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('a4_watch', ROOT / 'results/scc_phase10/a4_watch.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
NOW = datetime(2026, 11, 6, 4, tzinfo=timezone.utc)


def state():
    ledger = {'jobs': [{'id': 10, 'kind': 'matrix_remaining', 'tasks': list(range(2,17)), 'gpu_type': 'L40S'}],
              'verified_targets': ['matrix-0', 'addon-0', 'addon-1'], 'resumed_at_utc': NOW.isoformat(),
              'resource_progress_at_utc': NOW.isoformat()}
    observation = {'verified_new': {}, 'accounting': [], 'scheduler': [], 'analyses': {}}
    return ledger, {'jobs': []}, observation


def failure(ident):
    return {'id': ident, 'task_id': 2, 'wall_seconds': 20, 'gpu_hours': 20/3600, 'gpu': 'L40S',
            'failed': 0, 'exit_status': 1, 'end_time': '2026-11-06T03:59:59+00:00'}


def test_failed_primary_requests_one_retry_then_failed_retry_is_hard_stop():
    ledger, accounting, obs = state()
    obs['accounting'] = [failure(10)]
    assert module.assess(ledger, accounting, obs, NOW)['event'] == 'needs_retry'
    ledger['jobs'].append({'id': 11, 'kind': 'matrix_retry', 'tasks': [2], 'gpu_type': 'L40S', 'retry_for_target': 'matrix-1'})
    assert module.assess(ledger, accounting, obs, NOW)['event'] == 'watching'
    obs['accounting'].append(failure(11))
    assert module.assess(ledger, accounting, obs, NOW)['condition'] == 2


def test_queue_behind_running_slice_is_not_external_six_hour_wait():
    ledger, accounting, obs = state()
    ledger['resource_progress_at_utc'] = (NOW - timedelta(hours=7)).isoformat()
    obs['scheduler'] = [{'JB_job_number': '10', 'state': 'qw', 'tasks': '3-16:1'}]
    assert module.assess(ledger, accounting, obs, NOW)['condition'] == 4
    obs['scheduler'].append({'JB_job_number': '10', 'state': 'r', 'tasks': '2', 'JAT_start_time': (NOW-timedelta(minutes=20)).isoformat()})
    assert module.assess(ledger, accounting, obs, NOW)['event'] == 'watching'


def test_wall_and_budget_thresholds_are_hard_conditions():
    ledger, accounting, obs = state()
    obs['accounting'] = [{**failure(10), 'wall_seconds': 5401, 'exit_status': 0}]
    assert module.assess(ledger, accounting, obs, NOW)['condition'] == 7
    obs['accounting'] = [{**failure(10), 'gpu_hours': 20.01}]
    assert module.assess(ledger, accounting, obs, NOW)['condition'] == 3


def test_transport_and_hash_failures_are_scoped():
    assert module.transport_condition(255, 'Permission denied') == 5
    assert module.transport_condition(1, 'Phase10 input/code fingerprints changed') == 1
    assert module.transport_condition(23, 'missing optional local file') is None


def test_gpu_projection_uses_observed_successful_training_duration():
    ledger, accounting, obs = state()
    accounting['jobs'] = [{**failure(99), 'gpu_hours': 2.5, 'failed': 0, 'exit_status': 0}]
    obs['accounting'] = [{**failure(10), 'wall_seconds': 4200, 'gpu_hours': 4200/3600, 'exit_status': 0}]
    obs['verified_new'] = {'matrix-1': {'full_wall_seconds': 4200}}
    result = module.assess(ledger, accounting, obs, NOW)
    assert result['condition'] == 3 and result['projected_gpu_hours'] > 20
