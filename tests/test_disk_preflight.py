import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('scc_disk_preflight', Path(__file__).parents[1] / 'scripts/cluster/scc_disk_preflight.py')
disk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(disk)


def test_project_quota_parsing_and_binding_limit():
    output = 'project space quota GB files usage GB files\n/projectnb/cs599b1 5000 33554432 1283.58 2978154\n'
    available = disk.quota_available(output, '/projectnb/cs599b1')
    assert available == 3_716_420_000_000
    report = disk.assess([100, 110, 105, 100], 1_000_000, 20_000)
    assert report['estimated_total_checkpoint_bytes'] == 110 * 96
    assert report['required_free_bytes'] == 110 * 192
    assert report['effective_available_bytes'] == 20_000
    assert not report['passed']


def test_exact_space_boundary_and_incomplete_measurement():
    assert disk.assess([100] * 4, 19_200, None)['passed']
    assert not disk.assess([100] * 4, 19_199, None)['passed']
    with pytest.raises(ValueError, match='four nonempty'):
        disk.assess([100] * 3, 100_000, None)
