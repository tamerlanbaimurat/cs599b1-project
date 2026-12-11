#!/bin/bash
# Usage: source scripts/cluster/ext/qwen_ok.sh gate|selected|first_run. Continues only when the
# named stage of docs/ext_qwen_protocol.md passed; otherwise records a skip and exits 0.
root=runs/ext/qwen
case "${1:?gate|selected|first_run}" in
  gate) check="import json; g=json.load(open('$root/stage1/gate_q.json')); assert g['all_pass']" ;;
  selected) check="
import json, os, pathlib
sel = [json.loads(p.read_text())['selected'] for p in sorted(pathlib.Path('$root').glob('selection_r[12].json'))]
assert any(sel) and os.path.getsize('$root/rmu/rmu_patch.safetensors')" ;;
  first_run) check="
import json, pathlib
r = pathlib.Path('$root')
assert all((r / 'ft/unlearned/en/seed0' / f'checkpoint-{s}').is_dir() for s in (10, 30, 100, 300))
assert all((r / 'evals/unlearned/en/seed0' / f'step{s}.json').is_file() for s in (0, 10, 30, 100, 300))
t = [json.loads(l) for l in open(r / 'relearn_timing.jsonl')]
t = [x for x in t if x['start'] == 'unlearned' and x['lang'] == 'en' and x['seed'] == 0]
assert t and t[-1]['wall_s'] <= 5400" ;;
  *) echo "unknown stage $1" >&2; exit 1 ;;
esac
if ! uv run --no-sync python -c "$check" 2>/dev/null; then
    echo "$(date '+%Y-%m-%dT%H:%M:%S') stage $1 not passed; skipping ${JOB_NAME:-job} ${SGE_TASK_ID:-}" | tee -a "$root/skipped.log"
    exit 0
fi
