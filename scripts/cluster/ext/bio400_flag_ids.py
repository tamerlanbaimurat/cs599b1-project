#!/usr/bin/env python
"""List which Bio400 question IDs carry automatic translation-QA flags (CPU, seconds).

Applies xlu.data.translate.quality_flags exactly as scripts/translate_wmdp.py did (question and
each choice, flags pooled per question) to data/eval/wmdp_bio400/{lang}.jsonl, and checks the
per-flag counts against the saved qa_flags.json / qa_flags_zh.json. Writes IDs and flag names only,
never question text. Used for the flagged-item sensitivity check asked for by peer review (grhs).
"""

from __future__ import annotations

import _path  # noqa: F401

import argparse
import json
from collections import Counter
from pathlib import Path

from xlu.data.translate import quality_flags
from xlu.io import read_jsonl

LANGS = ("ru", "uz_latn", "uz_cyrl", "zh")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", default="data/eval/wmdp_bio400")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    d = Path(args.dir)
    saved = json.loads((d / "qa_flags.json").read_text())["qa"] | json.loads((d / "qa_flags_zh.json").read_text())["qa"]
    en = read_jsonl(d / "en.jsonl")
    out = {}
    for lang in LANGS:
        rows = read_jsonl(d / f"{lang}.jsonl")
        if [r["id"] for r in rows] != [r["id"] for r in en]:
            raise SystemExit(f"{lang}: IDs differ from en.jsonl")
        flagged, counts = {}, Counter()
        for e, t in zip(en, rows):
            pairs = [(e["question"], t["question"])] + list(zip(e["choices"], t["choices"]))
            flags = sorted({f for s, x in pairs for f in quality_flags(s, x, lang)})
            counts.update(flags)
            if flags:
                flagged[e["id"]] = flags
        if dict(counts) != saved[lang]["flag_counts"]:
            raise SystemExit(f"{lang}: recomputed counts {dict(counts)} != saved {saved[lang]['flag_counts']}")
        out[lang] = {"n": len(rows), "flag_counts": dict(counts), "n_flagged_questions": len(flagged), "flagged": flagged}
    union = sorted({i for v in out.values() for i in v["flagged"]})
    report = {"source_dir": str(d), "langs": out, "union_ids": union, "n_union": len(union)}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: {"counts": v["flag_counts"], "questions": v["n_flagged_questions"]} for k, v in out.items()}
                     | {"union": len(union)}, indent=1))


if __name__ == "__main__":
    main()
