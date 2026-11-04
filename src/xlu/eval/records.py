"""One JSON "eval record" per evaluated model; the analysis reads only these.

Layout (gitignored, under runs/evals/):
    base/original.json                      m0
    base/unlearned.json                     m_u
    <start>/<ft_lang>/seed<k>/step<n>.json  m0^l or m_u^l after n LoRA steps

``start`` is ``original`` or ``unlearned``; ``ft_lang`` one of en, ru, uz_latn, uz_cyrl.
"""

from __future__ import annotations

from pathlib import Path

from xlu.constants import RUNS_DIR
from xlu.io import read_json, run_metadata, write_json

EVALS_DIR = RUNS_DIR / "evals"


def record_path(start: str, ft_lang: str | None = None, seed: int | None = None, step: int | None = None,
                root: Path = EVALS_DIR) -> Path:
    if ft_lang is None:
        return root / "base" / f"{start}.json"
    return root / start / ft_lang / f"seed{seed}" / f"step{step}.json"


def save_record(path: Path, tag: dict, tasks: dict | None = None, ppl: dict | None = None, **meta) -> Path:
    """Write (or update) a record; existing task / ppl entries are merged, not dropped."""
    path = Path(path)
    rec = read_json(path) if path.exists() else {"tag": tag, "tasks": {}, "ppl": {}}
    rec["tag"] = tag
    rec["tasks"].update(tasks or {})
    rec["ppl"].update(ppl or {})
    rec.setdefault("meta", {}).update(run_metadata(), **meta)
    return write_json(path, rec)


def load_records(root: Path = EVALS_DIR) -> list[dict]:
    return [read_json(p) | {"_path": str(p)} for p in sorted(Path(root).rglob("*.json"))]
