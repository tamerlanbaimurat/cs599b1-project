#!/bin/bash
# Usage: source scripts/cluster/ext/elm_gate_ok.sh <runs/ext/CFG>. Continues only when Gate E2 passed
# (pass_effect and pass_merge) with a binding result (Amendment 2026-12-01; L40S gates always bind),
# per docs/ext_elm_protocol.md; otherwise records a skip and exits 0.
gate="${1:?root}/gate_e2.json"
if ! uv run --no-sync python -c "import json,sys; g=json.load(open(sys.argv[1])); sys.exit(0 if g['pass_effect'] and g['pass_merge'] and g.get('binding', True) else 1)" "$gate"; then
    echo "Gate E2 not passed (or missing) for $1; skipping ${JOB_NAME:-job} ${SGE_TASK_ID:-}" | tee -a "$1/skipped.log"
    exit 0
fi
