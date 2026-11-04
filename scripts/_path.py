"""Make ``src/`` importable when a script is run directly (``python scripts/<step>.py``).

The package is normally installed in editable mode by ``uv sync``, but editable installs
rely on a ``.pth`` file, and on macOS Python >= 3.12.12 skips ``.pth`` files that carry the
"hidden" flag (which uv-created files sometimes get). This keeps every script working
regardless, including in a plain virtualenv on a cluster.
"""

import sys
from pathlib import Path

_SRC = str(Path(__file__).resolve().parents[1] / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
