"""One-time, CPU-only A1/A2 migration; no model loading or task3 rerun.

This reviewed controller lives outside admitted source and never changes the
scorer. It updates exactly one hash in the existing admission, preserving its
original bytes and all claims/receipts, then validates the preserved outputs.
"""
from pathlib import Path
import difflib
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

Path('AGENTS.md').read_text()
sys.path.insert(0, 'scripts/cluster')
import scc_phase10_guard as g


def digest(data):
    return hashlib.sha256(data).hexdigest()


def accounting(text):
    rows = []
    fields = {}
    for line in text.splitlines():
        if line.startswith('===='):
            if fields:
                rows.append(fields)
            fields = {}
        else:
            parts = line.split(None, 1)
            if len(parts) == 2:
                fields[parts[0]] = parts[1].strip()
    if fields:
        rows.append(fields)
    return {int(row['taskid']): row for row in rows if row.get('jobnumber') == '8458354'}


def main():
    plan_path = g.RESULT / 'a2_migration_plan.json'
    plan = g.read(plan_path)
    decision = Path(plan['decision_file'])
    assert g.sha(decision) == plan['decision_sha256']
    source = Path(plan['admitted_file'])
    test = Path(plan['test_file'])
    assert g.sha(source) == plan['new_sha256']
    assert g.sha(test) == plan['test_new_sha256']
    old_source = subprocess.check_output(['git', 'show', plan['base_commit'] + ':' + str(source)])
    assert digest(old_source) == plan['old_sha256']
    diff = ''.join(difflib.unified_diff(old_source.decode().splitlines(keepends=True), source.read_text().splitlines(keepends=True), fromfile='a/' + str(source), tofile='b/' + str(source)))
    diff += ''.join(difflib.unified_diff([], test.read_text().splitlines(keepends=True), fromfile='/dev/null', tofile='b/' + str(test)))
    assert diff == plan['diff']
    qacct = subprocess.check_output(['qacct', '-j', '8458354'], text=True)
    rows = accounting(qacct)
    assert set(rows) == {1, 2, 3}
    assert [(int(rows[i]['failed'].split()[0]), int(rows[i]['exit_status']), int(rows[i]['ru_wallclock'])) for i in (1, 2, 3)] == [(0, 0, 461), (0, 0, 299), (0, 1, 668)]
    ledger = g.read(g.RESULT / 'job_accounting.json')
    task3 = [r for r in ledger['jobs'] if r['id'] == 8458354 and r['task_id'] == 3]
    assert len(task3) == 1 and task3[0]['exit_status'] == 1 and task3[0]['wall_seconds'] == 668
    assert not any('8458354' in line for line in subprocess.check_output(['qstat', '-u', 'zfmsai'], text=True).splitlines())
    with g.locked():
        assert not (g.ADMISSION / 'migrations/A2').exists()
        assert not (g.ADMISSION / 'gate_c.json').exists()
        assert not (g.ADMISSION / 'done/checks-2.json').exists()
        assert not any((g.ADMISSION / 'claims').glob('addon-*'))
        assert not any((g.ADMISSION / 'claims').glob('matrix-*'))
        receipt = g.ADMISSION / 'receipt.json'
        original_bytes = receipt.read_bytes()
        assert digest(original_bytes) == plan['old_admission_sha256']
        original = json.loads(original_bytes)
        actual = g.inputs()
        assert set(actual) == set(original['inputs'])
        changed = {p for p in actual if actual[p] != original['inputs'][p]}
        assert changed == {str(source)}
        assert original['inputs'][str(source)] == plan['old_sha256']
        frozen = g.frozen_check(adapters=True)
        assert len(frozen['eval_sha256']) == 122 and len(frozen['ft_tree_sha256']) == 360 and len(frozen['results_sha256']) == 43
        data = g.read(g.DATA)
        assert len(data['files_sha256']) == 12
        assert all(g.sha(p) == h for p, h in data['files_sha256'].items())
        assert g.sha(g.PATCH) == g.PATCH_SHA
        for i in (0, 1):
            g.verify_done('checks', i)
        claim = g.read(g.ADMISSION / 'claims/checks-2.json')
        assert claim['job_id'] == '8458354'
        assert claim['admission_sha256'] == plan['old_admission_sha256']
        assert claim['targets'] == [str(p) for p in g.targets('checks', 2)]
        # Only the admitted guard hash changes. All other receipt keys stay exact.
        updated = json.loads(original_bytes)
        updated['inputs'][str(source)] = plan['new_sha256']
        new_bytes = (json.dumps(updated, indent=2) + '\n').encode()
        migration = {'schema': 1, 'decision': 'A2', 'decision_file': str(decision), 'decision_sha256': g.sha(decision),
            'old_admission_sha256': digest(original_bytes), 'new_admission_sha256': digest(new_bytes),
            'admitted_files_changed': {str(source): {'old_sha256': plan['old_sha256'], 'new_sha256': plan['new_sha256']}},
            'test_files_changed': {str(test): {'old_sha256': None, 'new_sha256': plan['test_new_sha256']}},
            'unchanged_admitted_input_count': len(actual) - 1, 'diff': diff,
            'reverified': {'eval_records': 122, 'ft_folder_files': 360, 'result_files': 43, 'data_inputs': 12, 'patch_sha256': g.PATCH_SHA},
            'claims_and_prior_receipts_unchanged': True, 'task3_rerun': False,
            'controller_sha256': g.sha(Path(__file__)), 'plan_sha256': g.sha(plan_path),
            'created_at_utc': datetime.now(timezone.utc).isoformat()}
        archive = g.ADMISSION / 'migrations/A2'
        archive.mkdir(parents=True)
        with (archive / 'receipt.before.json').open('xb') as stream:
            stream.write(original_bytes)
        g.create(archive / 'migration.json', migration)
        with (archive / 'receipt.after.json').open('xb') as stream:
            stream.write(new_bytes)
        temporary = archive / 'receipt.update.tmp'
        with temporary.open('xb') as stream:
            stream.write(new_bytes)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, receipt)
        g.verify_inputs()
        reload = g.read(g.RESULT / 'reload_check.json')
        expected = {(lang, seed, step, task) for lang, seed, step in g.RELOAD for task in g.RELOAD_TASKS}
        assert {(r['lang'], r['seed'], r['step'], r['task']) for r in reload['comparisons']} == expected
        assert len(reload['comparisons']) == 16
        for lang, seed, step in g.RELOAD:
            g.validate_record(Path('runs/evals_reloadcheck/unlearned') / lang / f'seed{seed}' / f'step{step}.json', 'unlearned', lang, seed, step, g.RELOAD_TASKS, [])
        for row in reload['comparisons']:
            lang, seed, step, task = row['lang'], row['seed'], row['step'], row['task']
            frozen_path = Path('runs/evals/unlearned') / lang / f'seed{seed}' / f'step{step}.json'
            scratch_path = Path('runs/evals_reloadcheck/unlearned') / lang / f'seed{seed}' / f'step{step}.json'
            assert g.sha(frozen_path) == row['frozen_sha256'] and g.sha(scratch_path) == row['reload_sha256']
            a, b = (g.read(p)['tasks'][task] for p in (frozen_path, scratch_path))
            assert {x['id']: (x['pred'], x['answer']) for x in a['per_item']} == {x['id']: (x['pred'], x['answer']) for x in b['per_item']}
            assert a['acc'] == b['acc'] and row['prediction_agreement'] == 1 and row['accuracy_delta'] == 0
        agreement = g.read(g.RESULT / 'engine_agreement_eager.json')
        assert agreement['meta']['attn'] == 'eager' and agreement['meta']['model'] == g.MODEL
        eager = {}
        for lang, expected_acc, expected_harness, expected_agree in [('en', .335, .3275, .96), ('zh', .2625, .25, .9425)]:
            item = agreement['wmdp_bio400_' + lang]
            assert item['n'] == 400 and item['native_acc'] == expected_acc and item['lm_eval_acc'] == expected_harness and item['prediction_agreement'] == expected_agree
            eager[lang] = {'prediction_agreement': item['prediction_agreement'], 'native_acc': item['native_acc'], 'lm_eval_acc': item['lm_eval_acc'],
                'absolute_accuracy_gap_pp': 100 * abs(item['native_acc'] - item['lm_eval_acc']), 'fixed_thresholds_passed': False,
                'status': 'fails the fixed per-item thresholds; accepted by planner decision A1', 'mcnemar_p_planner': .51 if lang == 'en' else .27}
        coverage = {str(p): {task: value['n'] for task, value in g.read(p)['tasks'].items()} for p in g.targets('checks', 2) if str(p).startswith('runs/evals')}
        done = {**claim, 'hashes': {str(p): g.sha(p) for p in g.targets('checks', 2)}, 'artifacts': {}, 'record_task_counts': coverage,
            'finished_at_utc': datetime.now(timezone.utc).isoformat(), 'validation_label': 'post-hoc validation under A2',
            'post_hoc': True, 'decision_file': str(decision), 'decision_sha256': g.sha(decision),
            'migration_receipt_sha256': g.sha(archive / 'migration.json'), 'migrated_admission_sha256': g.sha(receipt),
            'original_scheduler_exit_status': 1, 'original_scheduler_failed': 0, 'original_scheduler_wall_seconds': 668, 'rerun': False}
        g.create(g.ADMISSION / 'done/checks-2.json', done)
        for i in range(3):
            g.verify_done('checks', i)
        original_zh = g.read(g.EVAL / 'base/original.json')['tasks']['wmdp_bio400_zh']['acc']
        assert original_zh >= .35
        gate = {'passed': True, 'decision_file': str(decision), 'decision_sha256': g.sha(decision),
            'original_zh_acc': original_zh, 'gate_a_zh': {'passed': True, 'threshold': .35, 'accuracy': original_zh},
            'reload': {'passed': True, 'comparisons': 16, 'prediction_agreement': 1.0, 'absolute_accuracy_delta': 0.0},
            'eager_agreement': {'fixed_thresholds_passed': False, 'accepted_under': 'A1', 'unchanged_thresholds': {'prediction_agreement_min': .98, 'absolute_accuracy_gap_max': .01}, 'tasks': eager},
            'post_hoc_task3_validation': 'post-hoc validation under A2', 'migration_receipt_sha256': g.sha(archive / 'migration.json'),
            'checks_sha256': {str(p): g.sha(p) for p in (g.RESULT / 'reload_check.json', g.RESULT / 'engine_agreement_eager.json')},
            'tie_robust_phase10f_required': True, 'created_at_utc': datetime.now(timezone.utc).isoformat()}
        g.create(g.ADMISSION / 'gate_c.json', gate)
        for name, value in [('a2_migration_receipt.json', migration), ('a2_posthoc_task3_receipt.json', done), ('gate_c_A1_A2.json', gate)]:
            g.create(g.RESULT / name, value)
        print(json.dumps({'migration': migration['admitted_files_changed'], 'new_admission_sha256': g.sha(receipt), 'post_hoc': done['validation_label'], 'gate_c': 'authorized under A1/A2; original thresholds remain failed'}))


if __name__ == '__main__':
    main()
