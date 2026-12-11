#!/usr/bin/env bash
# Rebuild the poster: figures + numbers + HTML (build_poster.py), then the PDF and a PNG preview.
# Run from anywhere; needs Google Chrome (macOS path) and poppler's pdftoppm for the preview.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
uv run python scripts/poster/build_poster.py >/dev/null
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
"$CHROME" --headless --disable-gpu --no-pdf-header-footer --run-all-compositor-stages-before-draw \
  --virtual-time-budget=5000 --print-to-pdf="$ROOT/docs/poster/poster.pdf" "file://$ROOT/docs/poster/poster.html" 2>/dev/null
pdfinfo docs/poster/poster.pdf | grep -E "Pages|Page size"
pdftoppm -png -r 50 -singlefile docs/poster/poster.pdf docs/poster/poster_preview
echo "wrote docs/poster/poster.pdf and docs/poster/poster_preview.png"
