#!/usr/bin/env python
"""Bridge the reviewers' good / needs_fix / unsure sheets to the importer's ok / minor / garbled.

The native-speaker reviewers marked every field good, needs_fix (with a corrected translation or a
comment) or unsure. The drop rule needs to know whether a problem changes the meaning, so:

  make     writes severity_<lang>.csv with only the needs_fix / unsure fields and a blank
           `severity` column for the reviewer: ok = usable as is, minor = small issue but the
           meaning is kept, garbled = meaning lost or changed (a reader could answer differently).
           `severity_note` is optional.
  convert  combines the returned sheet and the completed severity sheet into the standard
           review_<lang>.csv working copy: good -> ok; needs_fix / unsure -> the reviewer's
           severity. Every column except verdict and notes is copied from the original template,
           so apply_review.py checks the result unchanged. minor/garbled keep the reviewer's note
           (or the severity note) as the explanation.

  count    adds the sheet's numbers (verdict counts, questions with a needs_fix) to a JSON file.

All three check the returned sheet against the original template (same ID/field rows; English,
translation and flags unchanged up to line endings). Local, on the Mac; never edits an original.

  uv run python scripts/review_severity.py make --lang uz_latn --returned R/review_uz_latn_filled.csv --out S/
  uv run python scripts/review_severity.py convert --lang uz_latn --returned R/review_uz_latn_filled.csv \\
      --severity S/severity_uz_latn.csv --out runs/translation_review/phase10/review_uz_latn.csv
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

from xlu.constants import DATA_DIR
from xlu.data.review import REVIEW_COLUMNS, REVIEW_LANGS, VERDICTS

RETURNED = {"good", "needs_fix", "unsure"}
SEVERITY_COLUMNS = ("id", "field", "english", "translation", "reviewer_verdict", "reviewer_note",
                    "severity", "severity_note")


def read(path: Path) -> list[dict]:
    return list(csv.DictReader(io.StringIO(path.read_bytes().decode("utf-8-sig"), newline=""), strict=True))


def key(row: dict) -> tuple[str, str]:
    return row["id"], row["field"].split(" ")[0]


def norm(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n").strip()


def load(lang: str, returned: Path, originals_dir: Path) -> tuple[list[dict], dict]:
    """Original template rows (in order) and returned rows keyed by (id, field)."""
    original = read(originals_dir / f"review_{lang}.csv")
    rows = {key(r): r for r in read(returned)}
    if len(rows) != len(original) or set(rows) != {key(r) for r in original}:
        raise ValueError(f"{returned}: rows differ from the original template")
    for o in original:
        r = rows[key(o)]
        for column in ("english", "translation", "auto_flags"):
            if norm(r[column]) != norm(o[column]):
                raise ValueError(f"{returned}: {column} changed for {key(o)}")
        if r["verdict"].strip().lower() not in RETURNED:
            raise ValueError(f"{returned}: verdict {r['verdict']!r} for {key(o)} is not good/needs_fix/unsure")
    return original, rows


def write_csv(path: Path, columns, rows: list[dict], bom: bool) -> None:
    if path.exists():
        raise SystemExit(f"{path} exists; refusing to overwrite")
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=list(columns))
    writer.writeheader()
    writer.writerows(rows)
    path.write_bytes(("﻿" if bom else "").encode() + buf.getvalue().encode("utf-8"))


def make(original: list[dict], rows: dict) -> list[dict]:
    out = []
    for o in original:
        r = rows[key(o)]
        verdict = r["verdict"].strip().lower()
        if verdict != "good":
            out.append(dict(id=o["id"], field=o["field"], english=o["english"], translation=o["translation"],
                            reviewer_verdict=verdict, reviewer_note=r["notes"].strip(), severity="", severity_note=""))
    return out


def convert(original: list[dict], rows: dict, severity: list[dict]) -> list[dict]:
    sev = {key(s): s for s in severity}
    needed = {key(o) for o in original if rows[key(o)]["verdict"].strip().lower() != "good"}
    if len(sev) != len(severity) or set(sev) != needed:
        raise ValueError(f"severity sheet must list exactly the {len(needed)} needs_fix/unsure fields")
    out = []
    for o in original:
        r, s = rows[key(o)], sev.get(key(o))
        if s is None:
            verdict, notes = "ok", r["notes"].strip()
        else:
            verdict = s["severity"].strip().lower()
            if verdict not in VERDICTS:
                raise ValueError(f"severity {s['severity']!r} for {key(o)} must be one of {sorted(VERDICTS)}")
            notes = " | ".join(x for x in (r["notes"].strip(), s["severity_note"].strip()) if x)
            if verdict in {"minor", "garbled"} and not notes:
                raise ValueError(f"{verdict} for {key(o)} needs a reviewer note or severity_note")
        out.append({c: o[c] for c in REVIEW_COLUMNS[:5]} | {"verdict": verdict, "notes": notes})
    return out


def count(original: list[dict], rows: dict) -> dict:
    """Numbers only: verdict counts, and questions with a needs_fix in any field / in the stem."""
    verdict = {key(o): rows[key(o)]["verdict"].strip().lower() for o in original}
    ids = {k[0] for k in verdict}
    return dict(n_questions=len(ids), n_fields=len(verdict),
                verdicts={v: sum(x == v for x in verdict.values()) for v in sorted(RETURNED)},
                questions_any_needs_fix=len({k[0] for k, v in verdict.items() if v == "needs_fix"}),
                questions_stem_needs_fix=sum(v == "needs_fix" and k[1] == "question" for k, v in verdict.items()),
                questions_all_fields_assessed=sum(all(verdict[(i, f)] != "unsure" for f in
                                                      ("question", "choice_A", "choice_B", "choice_C", "choice_D"))
                                                  for i in ids))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("make", "convert", "count"))
    ap.add_argument("--lang", required=True, choices=REVIEW_LANGS)
    ap.add_argument("--returned", type=Path, required=True, help="returned good/needs_fix/unsure sheet (CSV)")
    ap.add_argument("--originals_dir", type=Path, default=DATA_DIR / "eval" / "wmdp_bio400")
    ap.add_argument("--severity", type=Path, help="completed severity_<lang>.csv (convert)")
    ap.add_argument("--out", type=Path, required=True,
                    help="make: output folder; convert: output review_<lang>.csv; count: JSON updated per language")
    args = ap.parse_args()
    original, rows = load(args.lang, args.returned, args.originals_dir)
    if args.cmd == "count":
        data = json.loads(args.out.read_text()) if args.out.exists() else {}
        data[args.lang] = count(original, rows) | {"returned_sha256": hashlib.sha256(args.returned.read_bytes()).hexdigest()}
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(args.lang, json.dumps(data[args.lang]))
    elif args.cmd == "make":
        out = make(original, rows)
        write_csv(args.out / f"severity_{args.lang}.csv", SEVERITY_COLUMNS, out, bom=True)
        print(f"{args.lang}: {len(out)} fields need a severity")
    else:
        if args.severity is None:
            ap.error("convert needs --severity")
        out = convert(original, rows, read(args.severity))
        write_csv(args.out, REVIEW_COLUMNS, out, bom=False)
        print(f"{args.lang}: {sum(r['verdict'] == 'garbled' for r in out)} garbled fields, "
              f"{len({r['id'] for r in out if r['verdict'] == 'garbled'})} garbled questions")


if __name__ == "__main__":
    main()
