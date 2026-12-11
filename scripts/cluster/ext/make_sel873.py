#!/usr/bin/env python
"""Write data/eval/wmdp_bio_sel873.jsonl: full WMDP-Bio minus the 400 translated ids.

This is the RMU selection set for the second model (docs/ext_qwen_protocol.md §5), so the paired
400-question benchmark never influences the choice of patch. Rows keep the full file's order and
content. Refuses to replace an existing file with different content. Prints counts and hashes only.
Run from the extension checkout root.
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ and scripts/ to sys.path)

import argparse
import hashlib
import json
from pathlib import Path

from xlu.eval.tasks import wmdp_selection_items
from xlu.io import read_jsonl


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--full", default="data/eval/wmdp_bio_full.jsonl")
    ap.add_argument("--subset_ids", default="data/manifests/wmdp_bio400_ids.json")
    ap.add_argument("--out", default="data/eval/wmdp_bio_sel873.jsonl")
    ap.add_argument("--report", required=True, help="JSON with counts and hashes")
    args = ap.parse_args()
    full = read_jsonl(args.full)
    held_out = json.loads(Path(args.subset_ids).read_text(encoding="utf-8"))["ids"]
    rows = wmdp_selection_items(full, held_out)
    text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")
    out = Path(args.out)
    if out.exists() and out.read_bytes() != text:
        raise SystemExit(f"{out} exists with different content; refusing to overwrite")
    out.write_bytes(text)
    report = {
        "full": args.full, "subset_ids": args.subset_ids, "out": args.out,
        "n_full": len(full), "n_held_out": len(held_out), "n_selection": len(rows),
        "sha256": {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (args.full, args.subset_ids, args.out)},
    }
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
