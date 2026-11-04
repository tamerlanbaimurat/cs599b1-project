#!/bin/bash
# Run on the Mac. Anchor data/run exclusions to the checkout root: macOS openrsync
# otherwise also excludes src/xlu/data/*. Never use --delete-excluded.
set -euo pipefail
cd "$(dirname "$0")/../.."
destination=${SCC_DESTINATION:-scc:/projectnb/cs599b1/projects/zfmsai/xlu_private/cs599b1-project/}
rsync -az --delete -e 'ssh -o BatchMode=yes' \
    --exclude '/.venv/' --exclude '__pycache__/' --exclude '/.pytest_cache/' \
    --include '/data/manifests/***' --include '/data/README.md' --exclude '/data/*' \
    --exclude '/runs/' --exclude '/results/' --exclude '/logs/' \
    "$@" ./ "$destination"
