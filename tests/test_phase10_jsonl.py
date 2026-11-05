"""A2: embedded Unicode separators are JSON string content, not JSONL rows."""
import importlib.util
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/cluster'))
spec = importlib.util.spec_from_file_location('phase10_guard_jsonl', ROOT / 'scripts/cluster/scc_phase10_guard.py')
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


@pytest.mark.parametrize('separator', ['\u0085', '\u2028', '\u2029'])
def test_physical_jsonl_rows_preserve_unicode_separators(tmp_path, monkeypatch, separator):
    monkeypatch.chdir(tmp_path)
    path = Path('data/eval/mmlu_rest1k.jsonl')
    path.parent.mkdir(parents=True)
    rows = [{'id': 'first', 'question': 'left' + separator + 'right'},
            {'id': 'second', 'question': 'ordinary'}]
    path.write_text('\n' + '\n'.join(json.dumps(row, ensure_ascii=False) for row in rows) + '\n\n', encoding='utf-8')
    # This fixture triggers the old bug, rather than escaping the separator away.
    with pytest.raises(json.JSONDecodeError):
        [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    assert guard.jsonl_ids(path) == ['first', 'second']
    assert guard.task_ids('mmlu_rest1k') == {'first', 'second'}
