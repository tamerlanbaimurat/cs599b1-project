"""Validate returned Bio400 review copies without editing benchmark inputs."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections import defaultdict
from pathlib import Path

from xlu.constants import LANGS, STRETCH_LANGS
from xlu.io import write_json_atomic

REVIEW_LANGS = tuple(lang for lang in (*LANGS, *STRETCH_LANGS) if lang != "en")
REVIEW_COLUMNS = ("id", "field", "english", "translation", "auto_flags", "verdict", "notes")
IMMUTABLE_COLUMNS = REVIEW_COLUMNS[:5]
EXPECTED_FIELDS = {"question", "choice_A", "choice_B", "choice_C", "choice_D"}
EXPECTED_QUESTIONS = 50
VERDICTS = {"ok", "minor", "garbled"}


def _read_sheet(path: Path) -> tuple[dict, str]:
    raw = path.read_bytes()
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        header = reader.fieldnames or []
        if len(header) != len(REVIEW_COLUMNS) or set(header) != set(REVIEW_COLUMNS):
            raise ValueError(f"{path}: expected exactly these columns: {', '.join(REVIEW_COLUMNS)}")
        rows = {}
        for line, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{path}: malformed CSV row {line}")
            key = row["id"], row["field"]
            if key in rows:
                raise ValueError(f"{path}: duplicate row for {key[0]}/{key[1]}")
            rows[key] = row
    except (UnicodeError, csv.Error) as exc:
        raise ValueError(f"{path}: invalid UTF-8 CSV: {exc}") from exc
    return rows, hashlib.sha256(raw).hexdigest()


def _original_ids(rows: dict, path: Path) -> set[str]:
    fields = defaultdict(list)
    for (ident, field), row in rows.items():
        if not ident.strip():
            raise ValueError(f"{path}: empty original question ID")
        if field != "question" and not re.fullmatch(r"choice_[ABCD](?: \(correct\))?", field):
            raise ValueError(f"{path}: invalid original field {field!r}")
        fields[ident].append(field.removesuffix(" (correct)"))
        if row["verdict"].strip() or row["notes"].strip():
            raise ValueError(f"{path}: original templates must keep verdict and notes blank")
    if len(fields) != EXPECTED_QUESTIONS:
        raise ValueError(f"{path}: expected {EXPECTED_QUESTIONS} original IDs, found {len(fields)}")
    for ident, names in fields.items():
        if len(names) != 5 or set(names) != EXPECTED_FIELDS:
            raise ValueError(f"{path}: {ident} must have question and choices A, B, C, D exactly once")
    return set(fields)


def inspect_review(original: Path, returned: Path) -> dict:
    """Report field/question completeness; blank verdicts are never counted as reviewed."""
    template, original_sha = _read_sheet(original)
    ids = _original_ids(template, original)
    rows, returned_sha = _read_sheet(returned)
    missing, extra = template.keys() - rows.keys(), rows.keys() - template.keys()
    if missing or extra:
        raise ValueError(f"{returned}: missing rows {sorted(missing)}; unexpected rows {sorted(extra)}")
    completed = defaultdict(int)
    counts = {value: 0 for value in sorted(VERDICTS)}
    bad = set()
    reviews = []
    for key in sorted(template):
        row = rows[key]
        for column in IMMUTABLE_COLUMNS:
            if row[column] != template[key][column]:
                raise ValueError(f"{returned}: immutable column {column!r} changed for {key[0]}/{key[1]}")
        verdict, notes = row["verdict"].strip().lower(), row["notes"].strip()
        if verdict and verdict not in VERDICTS:
            raise ValueError(f"{returned}: invalid verdict {row['verdict']!r} for {key[0]}/{key[1]}")
        if verdict in {"minor", "garbled"} and not notes:
            raise ValueError(f"{returned}: {verdict} requires notes for {key[0]}/{key[1]}")
        if verdict:
            completed[key[0]] += 1
            counts[verdict] += 1
        if verdict == "garbled":
            bad.add(key[0])
        reviews.append({"id": key[0], "field": key[1], "verdict": verdict, "notes": notes})
    reviewed_questions = sum(completed[ident] == 5 for ident in ids)
    return {
        "submitted": True, "complete": reviewed_questions == EXPECTED_QUESTIONS,
        "expected_questions": EXPECTED_QUESTIONS, "expected_fields_per_question": 5,
        "expected_rows": len(template), "reviewed_fields": sum(counts.values()),
        "reviewed_questions": reviewed_questions, "verdict_counts": counts,
        "garbled_questions": len(bad), "garbled_ids": sorted(bad),
        "garbled_rate": len(bad) / EXPECTED_QUESTIONS,
        "original_sheet": str(original.resolve()), "original_sha256": original_sha,
        "returned_sheet": str(returned.resolve()), "returned_sha256": returned_sha,
        "field_reviews": reviews,
    }


def build_review_manifest(originals_dir: Path, reviews_dir: Path, langs=None) -> dict:
    """Require complete returned sheets for every selected language before importing any."""
    originals_dir, reviews_dir = Path(originals_dir), Path(reviews_dir)
    if reviews_dir.resolve().is_relative_to(originals_dir.resolve()):
        raise ValueError("returned working copies must be outside the original input tree")
    selected = list(langs) if langs is not None else [
        lang for lang in REVIEW_LANGS if (reviews_dir / f"review_{lang}.csv").exists()
    ]
    if not selected or len(selected) != len(set(selected)) or set(selected) - set(REVIEW_LANGS):
        raise ValueError(f"select unique translation languages from {REVIEW_LANGS}; no returned sheets found or invalid selection")
    report = {
        lang: {"submitted": False, "complete": False, "expected_questions": EXPECTED_QUESTIONS,
               "expected_fields_per_question": 5, "expected_rows": 250,
               "reviewed_fields": 0, "reviewed_questions": 0}
        for lang in REVIEW_LANGS
    }
    for lang in selected:
        result = inspect_review(originals_dir / f"review_{lang}.csv", reviews_dir / f"review_{lang}.csv")
        if not result["complete"]:
            raise ValueError(f"{lang}: incomplete review: {result['reviewed_fields']}/250 fields, "
                             f"{result['reviewed_questions']}/50 questions; no manifest written")
        report[lang] = result
    drop = sorted({ident for lang in selected for ident in report[lang]["garbled_ids"]})
    return {
        "schema_version": 2, "mode": "manifest-only", "dropped_ids": drop,
        "drop_scope": "every paired wmdp_bio400* subset; full English wmdp_bio is unchanged",
        "required_translation_languages": list(REVIEW_LANGS),
        "reviewed_languages": [lang for lang in REVIEW_LANGS if lang in selected],
        "chinese_review_complete": report["zh"]["complete"],
        "all_translation_reviews_complete": all(result["complete"] for result in report.values()),
        "per_language": report,
    }


def write_review_manifest(path: Path, manifest: dict, originals_dir: Path) -> None:
    """Write only JSON, protect the original tree, and retain previous language coverage."""
    path = Path(path)
    if path.suffix.lower() != ".json" or path.resolve().is_relative_to(Path(originals_dir).resolve()):
        raise ValueError("manifest must be a .json file outside the original input tree")
    if path.exists():
        previous = json.loads(path.read_text(encoding="utf-8"))
        prior = previous.get("reviewed_languages")
        if prior is None:
            prior = [lang for lang, result in previous.get("per_language", {}).items()
                     if result.get("reviewed_questions", 0)]
        omitted = set(prior) - set(manifest["reviewed_languages"])
        if omitted:
            raise ValueError(f"include previously imported languages before replacing the manifest: {sorted(omitted)}")
    write_json_atomic(path, manifest)
