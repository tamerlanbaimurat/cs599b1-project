"""Validate returned Bio400 review copies without editing benchmark inputs."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections import defaultdict
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from xlu.constants import LANGS, STRETCH_LANGS
from xlu.io import write_json_atomic

REVIEW_LANGS = tuple(lang for lang in (*LANGS, *STRETCH_LANGS) if lang != "en")
REVIEW_COLUMNS = ("id", "field", "english", "translation", "auto_flags", "verdict", "notes")
IMMUTABLE_COLUMNS = REVIEW_COLUMNS[:5]
EXPECTED_FIELDS = {"question", "choice_A", "choice_B", "choice_C", "choice_D"}
EXPECTED_QUESTIONS = 50
VERDICTS = {"ok", "minor", "garbled"}


class ReviewState(StrEnum):
    NONE = "none"
    PARTIAL = "partial"
    COMPLETE = "complete"


@dataclass(frozen=True)
class ReviewStatus:
    state: ReviewState
    languages: tuple[str, ...] = ()

    @property
    def label(self) -> str:
        if self.state == ReviewState.NONE:
            return "PRE-REVIEW"
        if self.state == ReviewState.COMPLETE:
            return "All four translation reviews complete"
        return f"Partial review ({', '.join(self.languages) or 'coverage unknown'})"

    @classmethod
    def from_metadata(cls, metadata: object) -> ReviewStatus:
        """Read persisted analysis status; historical booleans cannot certify completion."""
        if not isinstance(metadata, dict) or type(metadata.get("review_applied")) is not bool:
            raise ValueError("analysis metadata must contain a boolean review_applied")
        applied = metadata["review_applied"]
        if "review_status" not in metadata:
            return cls(ReviewState.PARTIAL if applied else ReviewState.NONE)
        state = ReviewState(metadata["review_status"])
        languages = _review_languages(metadata.get("reviewed_languages"))
        if ((state == ReviewState.NONE) != (not applied)
                or (state == ReviewState.NONE and languages)
                or (state == ReviewState.COMPLETE and set(languages) != set(REVIEW_LANGS))):
            raise ValueError("inconsistent analysis review status and language coverage")
        return cls(state, languages)


def _review_languages(value: object) -> tuple[str, ...]:
    if (not isinstance(value, list) or not all(isinstance(lang, str) and lang in REVIEW_LANGS for lang in value)
            or len(value) != len(set(value))):
        raise ValueError("review languages must be a unique list of supported translation languages")
    return tuple(lang for lang in REVIEW_LANGS if lang in value)


@dataclass(frozen=True)
class ReviewManifest:
    dropped_ids: frozenset[str]
    status: ReviewStatus


def parse_review_manifest(value: object) -> ReviewManifest:
    """Recognize v2 or original Bio400 manifests at the JSON input boundary."""
    if not isinstance(value, dict) or not isinstance(value.get("dropped_ids"), list):
        raise ValueError("invalid review manifest: dropped_ids must be a list")
    dropped = value["dropped_ids"]
    if not all(isinstance(i, str) and i.strip() for i in dropped) or len(set(dropped)) != len(dropped):
        raise ValueError("invalid review manifest: dropped_ids must be unique nonempty strings")
    reports = value.get("per_language")
    if not isinstance(reports, dict) or set(reports) - set(REVIEW_LANGS):
        raise ValueError("invalid review manifest: unsupported per_language coverage")
    if "schema_version" not in value:
        # The original importer counted a question after just one field. Preserve its
        # coverage on overwrite, but never certify all-four completion from that count.
        if not isinstance(value.get("meta"), dict):
            raise ValueError("invalid review manifest: unrecognized legacy Bio400 manifest")
        languages = []
        for lang, report in reports.items():
            if (not isinstance(report, dict) or type(report.get("reviewed_questions")) is not int
                    or not 0 <= report["reviewed_questions"] <= EXPECTED_QUESTIONS
                    or type(report.get("garbled_questions")) is not int
                    or not 0 <= report["garbled_questions"] <= report["reviewed_questions"]):
                raise ValueError("invalid review manifest: invalid legacy review counts")
            if report["reviewed_questions"]:
                languages.append(lang)
        status = ReviewStatus(ReviewState.PARTIAL, tuple(lang for lang in REVIEW_LANGS if lang in languages))
    else:
        if type(value["schema_version"]) is not int or value["schema_version"] != 2 or value.get("mode") != "manifest-only":
            raise ValueError("invalid review manifest: unsupported Bio400 schema or mode")
        languages = _review_languages(value.get("reviewed_languages"))
        if (not languages or set(_review_languages(value.get("required_translation_languages"))) != set(REVIEW_LANGS)
                or set(reports) != set(REVIEW_LANGS)):
            raise ValueError("invalid review manifest: incomplete Bio400 language schema")
        for lang, report in reports.items():
            complete = lang in languages
            if (not isinstance(report, dict) or report.get("complete") is not complete
                    or type(report.get("reviewed_questions")) is not int
                    or report["reviewed_questions"] != (EXPECTED_QUESTIONS if complete else 0)
                    or type(report.get("reviewed_fields")) is not int
                    or report["reviewed_fields"] != (EXPECTED_QUESTIONS * 5 if complete else 0)):
                raise ValueError("invalid review manifest: inconsistent field completeness")
        complete = set(languages) == set(REVIEW_LANGS)
        if (value.get("chinese_review_complete") is not ("zh" in languages)
                or value.get("all_translation_reviews_complete") is not complete):
            raise ValueError("invalid review manifest: inconsistent completion flags")
        status = ReviewStatus(ReviewState.COMPLETE if complete else ReviewState.PARTIAL, languages)
    return ReviewManifest(frozenset(dropped), status)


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
        previous = parse_review_manifest(json.loads(path.read_text(encoding="utf-8")))
        omitted = set(previous.status.languages) - set(manifest["reviewed_languages"])
        if omitted:
            raise ValueError(f"include previously imported languages before replacing the manifest: {sorted(omitted)}")
    write_json_atomic(path, manifest)
