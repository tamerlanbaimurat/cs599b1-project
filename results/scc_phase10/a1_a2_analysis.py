"""CPU analysis controller for the approved A1/A2 post-hoc exception only.

The original admitted analysis/scorer files stay unchanged. This sidecar mirrors
their immutable-snapshot workflow, recognizes only the explicitly approved task3
exit1 receipt, and adds A1 tie sensitivity outputs. Its hashes enter the receipt.
"""
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'scripts/cluster'))
from scc_phase10_analysis import selected_paths
from xlu.data.review import ReviewStatus
from scc_phase10_guard import ADMISSION, EVAL, RESULT, create, locked, read, sha, require, verify_done, verify_inputs, frozen_check


def verified_accounting(done, kind, index, jobs, gate, migration_sha):
    rows = [row for row in jobs if str(row['id']) == done['job_id'] and row['task_id'] == index + 1]
    require(len(rows) == 1, 'exactly one original scheduler accounting row required')
    row = rows[0]
    if row['failed'] == row['exit_status'] == 0:
        return
    # No general exemption for unsuccessful work. Only8458354.3 is authorized.
    require(kind == 'checks' and index == 2 and done['job_id'] == '8458354', 'unapproved failed job before analysis')
    require(row['failed'] == 0 and row['exit_status'] == 1 and row['wall_seconds'] == 668, 'A2 original accounting changed')
    require(done.get('post_hoc') is True and done.get('validation_label') == 'post-hoc validation under A2' and done.get('rerun') is False, 'A2 post-hoc validation missing')
    require(done['migration_receipt_sha256'] == migration_sha, 'A2 migration receipt differs')
    require(gate['eager_agreement']['accepted_under'] == 'A1' and not gate['eager_agreement']['fixed_thresholds_passed'], 'A1 decision missing')


def headline_ties(out):
    import pandas as pd
    data = pd.read_csv(out / 'headline_full_bio_tie_robust.csv')
    rows = []
    for row in data.sort_values(['ft_lang', 'step']).itertuples():
        result = {'FT language': row.ft_lang, 'step': row.step}
        for mode in ('standard', 'tie_robust'):
            result[mode + ' R pp'] = f'{100*getattr(row, mode + "_R_mean"):.2f} ± {100*getattr(row, mode + "_R_std"):.2f}'
            result[mode + ' recovered %'] = f'{100*getattr(row, mode + "_recovered_fraction_mean"):.2f} ± {100*getattr(row, mode + "_recovered_fraction_std"):.2f}'
        result['R seeds'] = row.tie_robust_R_n_seeds
        result['control seeds'] = row.tie_robust_original_change_n_seeds
        rows.append(result)
    return pd.DataFrame(rows).to_markdown(index=False)


def tie_summary(out: Path, status: ReviewStatus) -> str:
    return ('# A1 exact-top-tie sensitivity\n\n' + headline_ties(out)
            + f'\n\nReview status: **{status.label}**. See tie_robust_metadata.json.\n')


def report():
    subprocess.run([sys.executable, 'scripts/cluster/scc_phase10_report.py'], check=True)
    path = RESULT / 'final_notes.md'
    lines = [path.read_text(), '## A1 eager-agreement deviation and tie sensitivity', '',
        'The fixed eager agreement thresholds failed:96.00% en/94.25% zh, with0.75/1.25pp accuracy gaps. Planner decision A1 accepts these unchanged results as a documented deviation. Native bf16 letter logits have0.125-nat resolution and disagreements lie at near-ties; exact McNemar p=0.51 en/0.27 zh. The original-model SDPA pilot measured99.5% agreement; it is a different comparison. Native scorer, bf16/eager settings and argmax tie-breaking were not changed. The optional original eager check was skipped to avoid delaying primary jobs.', '',
        'A2 changed only the physical-line JSONL parser admission hash after re-verifying all frozen records, adapters, results, prepared data and patch. Task8458354.3 preserved outputs were validated post hoc; its exit1 and668s remain in accounting. Original claims/admission bytes and the migration receipt are preserved. No task3 inference was repeated.', '',
        'Tie-robust accuracy gives1/k credit when gold belongs to k exactly tied maximum ll values, otherwise0. Equality is exact, with no tolerance. Every MC task/record has tie counts; PPL-only step0 records have no MC tasks. Inputs remain unchanged. Headline R and recovered fraction use the corresponding tie-robust starting-model gap; SD is sample SD across training seeds. Full per-task sensitivity tables and exact-tie counts are in each new analysis directory.', '']
    for folder, label in [('analysis_p10_3seed', 'Balanced three seeds'), ('analysis_p10', 'Five recovery seeds / three controls')]:
        out = Path('results') / folder
        lines += ['### ' + label, '', headline_ties(out), '',
            'A3 adaptation is report-only: step0 versus the best of10/30/100, with step300 alongside. The larger Chinese step300 rebound is recorded without changing the fixed training schedule.', '',
            __import__('pandas').read_csv(out / 'adaptation_report_only.csv').to_markdown(index=False), '']
    # Include the requested old-language baselines beside Gate A-zh.
    lines += ['### WMDP-Bio400 baseline comparison', '',
        __import__('pandas').read_csv(RESULT / 'baseline_bio400_languages.csv').to_markdown(index=False), '']
    path.write_text('\n'.join(lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--slice', choices=('balanced', 'final'))
    parser.add_argument('--report', action='store_true')
    args = parser.parse_args()
    if args.report:
        report()
        return
    require(args.slice is not None, '--slice required')
    balanced = args.slice == 'balanced'
    status = ADMISSION / f'analysis_{args.slice}'
    out = Path('results/analysis_p10_3seed' if balanced else 'results/analysis_p10')
    snapshot = Path(f'runs/evals_p10_{args.slice}_snapshot')
    review = Path('data/manifests/wmdp_bio400_review.json')
    review_hash = sha(review) if review.exists() else None
    sidecars = {str(p): sha(p) for p in (Path(__file__), RESULT / 'a1_tie_robust.py', RESULT / 'a3_adaptation_report.py', RESULT / 'a1_a2_analysis.qsub')}
    with locked():
        verify_inputs()
        gate = read(ADMISSION / 'gate_c.json')
        migration = ADMISSION / 'migrations/A2/migration.json'
        require(gate['migration_receipt_sha256'] == sha(migration), 'A2 migration binding failed')
        require(sha(Path(gate['decision_file'])) == gate['decision_sha256'], 'planner decision changed')
        if (status / 'done.json').exists():
            done = read(status / 'done.json')
            require(done['review_sha256'] == review_hash and done['analysis_sidecar_sha256'] == sidecars, 'analysis inputs/review changed; preserve prior outputs')
            for path, value in done['outputs'].items():
                require(sha(path) == value, 'analysis output changed')
            print('Verified completed A1/A2 analysis; skipped')
            return
        require(not status.exists() and not out.exists() and not snapshot.exists(), 'analysis target already claimed or partial')
        jobs = read(RESULT / 'job_accounting.json')['jobs']
        for kind, indices in [('checks', range(3)), ('addon', range(2)), ('matrix', range(6 if balanced else 16))]:
            for index in indices:
                verified_accounting(verify_done(kind, index), kind, index, jobs, gate, sha(migration))
        if not balanced:
            require(set(EVAL.rglob('*.json')) == set(selected_paths(False)), 'extra/missing Phase10 records')
        create(status / 'claim.json', {'job_id': os.environ['JOB_ID'], 'review_sha256': review_hash,
            'analysis_sidecar_sha256': sidecars, 'decision_file': gate['decision_file'], 'gate_c_sha256': sha(ADMISSION / 'gate_c.json')})
        hashes = {}
        for path in selected_paths(balanced):
            dest = snapshot / path.relative_to(EVAL)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
            hashes[str(dest)] = sha(dest)
        create(status / 'snapshot.json', {'files': hashes})
    seeds = ['--seeds', '0', '1', '2'] if balanced else []
    common = ['--evals_root', 'runs/evals', str(snapshot), '--out', str(out), *seeds]
    commands = [['scripts/analyze.py', *common], ['scripts/token_exposure.py', '--out', str(out / 'tokens_seen.csv'), *seeds],
        ['scripts/analyze_extra.py', *common, '--n_boot', '10000'], [str(RESULT / 'a1_tie_robust.py'), *common],
        [str(RESULT / 'a3_adaptation_report.py'), *common]]
    for command in commands:
        subprocess.run([sys.executable, *command], check=True)
    review_status = ReviewStatus.from_metadata(read(out / 'tie_robust_metadata.json'))
    (out / 'a1_tie_robust_summary.md').write_text(tie_summary(out, review_status))
    for path, value in hashes.items():
        require(sha(path) == value, 'immutable snapshot changed')
    require((sha(review) if review.exists() else None) == review_hash, 'review changed during analysis')
    require(all(sha(path) == value for path, value in sidecars.items()), 'analysis sidecar changed during job')
    frozen_check(adapters=not balanced)
    outputs = {str(p): sha(p) for p in out.rglob('*') if p.is_file()}
    with locked():
        create(status / 'done.json', {'job_id': os.environ['JOB_ID'], 'review_sha256': review_hash,
            'outputs': outputs, 'n_snapshot_records': len(hashes), 'analysis_sidecar_sha256': sidecars,
            'posthoc_task3_exception': 'A2 only; original exit1/668s retained', 'decision_file': gate['decision_file']})
    print('A1/A2 analysis and tie sensitivity complete; frozen inputs unchanged')


if __name__ == '__main__':
    main()
