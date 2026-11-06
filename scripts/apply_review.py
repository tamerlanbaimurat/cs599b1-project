#!/usr/bin/env python
"""Import completed working-copy reviews on the Mac; write only a shared manifest.

Original CSV templates and question JSONLs are read-only. Every returned sheet must
cover all 50 original IDs and all five fields, with a verdict on every field. A
garbled field drops its ID from every paired Bio400 task at analysis time. Chinese
completion is reported separately from completion of all four translation reviews.

Example
  uv run python scripts/apply_review.py --manifest-only \\
      --reviews-dir runs/translation_review/phase10 --langs zh
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import csv
import logging
from pathlib import Path

import xlu  # noqa: F401
from xlu.constants import DATA_DIR, MANIFEST_DIR
from xlu.data.review import REVIEW_LANGS, build_review_manifest, write_review_manifest
from xlu.io import run_metadata, setup_logging

log = logging.getLogger("apply_review")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest-only", action="store_const", const="manifest-only", dest="mode",
                    default="manifest-only", help="Default and only mode; never rewrites question JSONLs")
    ap.add_argument("--originals-dir", "--dir", dest="originals_dir", type=Path,
                    default=DATA_DIR / "eval" / "wmdp_bio400", help="Original CSV templates (read only)")
    ap.add_argument("--reviews-dir", type=Path, required=True, help="Directory of returned review_<lang>.csv working copies")
    ap.add_argument("--langs", nargs="+", choices=REVIEW_LANGS,
                    help="Languages to import; default discovers available translation sheets")
    ap.add_argument("--manifest", type=Path, default=MANIFEST_DIR / "wmdp_bio400_review.json")
    args = ap.parse_args()
    setup_logging()
    try:
        manifest = build_review_manifest(args.originals_dir, args.reviews_dir, args.langs)
        manifest["meta"] = run_metadata(args)
        write_review_manifest(args.manifest, manifest, args.originals_dir)
    except (ValueError, OSError, csv.Error) as exc:
        ap.error(str(exc))
    log.info("Chinese review complete: %s; all four translation reviews complete: %s",
             manifest["chinese_review_complete"], manifest["all_translation_reviews_complete"])
    log.info("wrote %s: %d shared dropped IDs; question JSONLs unchanged",
             args.manifest, len(manifest["dropped_ids"]))


if __name__ == "__main__":
    main()
