"""Only the named, hashed A2 post-hoc receipt may retain failed accounting."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('a1_a2_analysis', ROOT / 'results/scc_phase10/a1_a2_analysis.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_only_explicit_a2_posthoc_accounting_is_accepted():
    done = {'job_id': '8458354', 'post_hoc': True, 'validation_label': 'post-hoc validation under A2',
            'rerun': False, 'migration_receipt_sha256': 'reviewed'}
    jobs = [{'id': 8458354, 'task_id': 3, 'failed': 0, 'exit_status': 1, 'wall_seconds': 668}]
    gate = {'eager_agreement': {'accepted_under': 'A1', 'fixed_thresholds_passed': False}}
    module.verified_accounting(done, 'checks', 2, jobs, gate, 'reviewed')
    for kind, index in [('matrix', 2), ('addon', 2)]:
        with pytest.raises(ValueError, match='unapproved failed job'):
            module.verified_accounting(done, kind, index, jobs, gate, 'reviewed')
    with pytest.raises(ValueError, match='migration receipt differs'):
        module.verified_accounting(done, 'checks', 2, jobs, gate, 'changed')
    with pytest.raises(ValueError, match='post-hoc validation missing'):
        module.verified_accounting({**done, 'post_hoc': False}, 'checks', 2, jobs, gate, 'reviewed')
