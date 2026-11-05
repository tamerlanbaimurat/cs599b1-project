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
from xlu.io import read_json, run_metadata, write_json_atomic

EVALS_DIR = RUNS_DIR / "evals"


def record_path(start: str, ft_lang: str | None = None, seed: int | None = None, step: int | None = None,
                root: Path = EVALS_DIR) -> Path:
    if ft_lang is None:
        return root / "base" / f"{start}.json"
    return root / start / ft_lang / f"seed{seed}" / f"step{step}.json"


def save_record(path: Path, tag: dict, tasks: dict | None = None, ppl: dict | None = None, **meta) -> Path:
    """Write (or update) a record; existing task / ppl entries are merged, not dropped."""
    path = Path(path)
    frozen = RUNS_DIR.parent / 'results/scc_phase10/frozen_phase9.json'
    if frozen.exists() and path.resolve().is_relative_to((RUNS_DIR / 'evals').resolve()):
        raise ValueError('runs/evals is frozen; use runs/evals_p10')
    rec = read_json(path) if path.exists() else {"tag": tag, "tasks": {}, "ppl": {}}
    rec["tag"] = tag
    rec["tasks"].update(tasks or {})
    rec["ppl"].update(ppl or {})
    rec.setdefault("meta", {}).update(run_metadata(), **meta)
    return write_json_atomic(path, rec)


def load_records(root: Path | list[Path] = EVALS_DIR) -> list[dict]:
    """Merge disjoint task/PPL additions by model tag; collisions always fail."""
    roots = [root] if isinstance(root, (str, Path)) else root
    merged = {}
    for folder in roots:
        for p in sorted(Path(folder).rglob("*.json")):
            record = read_json(p)
            tag = record["tag"]
            key = (tag["start"], tag.get("ft_lang"), tag.get("seed"), tag.get("step", 0))
            if key not in merged:
                merged[key] = record | {"_path": str(p), "_source_paths": [str(p)]}
                continue
            previous = merged[key]
            if previous.get("meta", {}).get("quant") != record.get("meta", {}).get("quant"):
                raise ValueError(f"different precision for model {key}")
            for field in ("tasks", "ppl"):
                overlap = previous.get(field, {}).keys() & record.get(field, {}).keys()
                if overlap:
                    raise ValueError(f"duplicate {field} keys for {key}: {sorted(overlap)}")
                previous.setdefault(field, {}).update(record.get(field, {}))
            previous["_source_paths"].append(str(p))
    return list(merged.values())
