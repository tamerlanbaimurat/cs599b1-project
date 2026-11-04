#!/usr/bin/env python
"""Step 5: drop questions that reviewers marked as garbled (from every language).

Reviewers fill the ``verdict`` column of data/eval/wmdp_bio400/review_<lang>.csv with
``ok``, ``minor`` or ``garbled`` (one row per question field). A question is removed if
*any* of its fields is ``garbled`` in *any* language, so all languages keep the same
question set (needed for paired comparisons). The unfiltered files are kept as
``<lang>.unfiltered.jsonl``. Also reports the garbled rate per language (for the paper).

Example
  uv run python scripts/apply_review.py
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import csv
import logging
import shutil
from pathlib import Path

import xlu  # noqa: F401
from xlu.constants import DATA_DIR, LANGS, MANIFEST_DIR
from xlu.io import read_jsonl, run_metadata, setup_logging, write_json, write_jsonl

log = logging.getLogger("apply_review")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=str(DATA_DIR / "eval" / "wmdp_bio400"))
    args = ap.parse_args()
    setup_logging()
    d = Path(args.dir)

    garbled: dict[str, set[str]] = {}
    report = {}
    for lang in LANGS:
        sheet = d / f"review_{lang}.csv"
        if not sheet.exists():
            continue
        with open(sheet, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        reviewed = {r["id"] for r in rows if r["verdict"].strip()}
        bad = {r["id"] for r in rows if r["verdict"].strip().lower() == "garbled"}
        garbled[lang] = bad
        report[lang] = {"reviewed_questions": len(reviewed), "garbled_questions": len(bad),
                        "garbled_rate": len(bad) / max(1, len(reviewed))}
        if len(reviewed) < len({r["id"] for r in rows}):
            log.warning("%s: %d questions in the sheet have no verdict yet", lang, len({r['id'] for r in rows}) - len(reviewed))
    drop = set().union(*garbled.values()) if garbled else set()
    for lang in LANGS:
        path = d / f"{lang}.jsonl"
        if not path.exists():
            continue
        backup = d / f"{lang}.unfiltered.jsonl"
        if not backup.exists():
            shutil.copy(path, backup)
        rows = [r for r in read_jsonl(backup) if r["id"] not in drop]
        write_jsonl(path, rows)
        log.info("%s: kept %d questions", lang, len(rows))
    write_json(MANIFEST_DIR / "wmdp_bio400_review.json",
               {"dropped_ids": sorted(drop), "per_language": report, "meta": run_metadata(args)})
    log.info("dropped %d questions from all languages: %s", len(drop), report)


if __name__ == "__main__":
    main()
