import copy
import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

from xlu.data.review import (
    REVIEW_COLUMNS, REVIEW_LANGS, build_review_manifest, inspect_review, write_review_manifest,
)

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/apply_review.py"
FIELDS = ("question", "choice_A (correct)", "choice_B", "choice_C", "choice_D")


def write_sheet(path, rows, columns=REVIEW_COLUMNS):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


@pytest.fixture
def sheets(tmp_path):
    original, returned = tmp_path / "frozen", tmp_path / "working"
    rows = [dict(id=f"q{i}", field=field, english=f"English {i}: {field}",
                 translation=f"Translation {i}: {field}", auto_flags="", verdict="", notes="")
            for i in range(50) for field in FIELDS]
    completed = [{**row, "verdict": "ok"} for row in rows]
    for lang in REVIEW_LANGS:
        write_sheet(original / f"review_{lang}.csv", rows)
    write_sheet(returned / "review_zh.csv", completed)
    return original, returned, completed


def invoke(original, returned, output, *extra):
    return subprocess.run([sys.executable, str(SCRIPT), "--manifest-only",
                           "--originals-dir", str(original), "--reviews-dir", str(returned),
                           "--manifest", str(output), *extra], text=True, capture_output=True)


def tree_bytes(folder):
    return {str(p.relative_to(folder)): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


def test_chinese_only_garbled_field_and_separate_completion(sheets):
    original, returned, rows = sheets
    rows[4].update(verdict="garbled", notes="Choice D changes the meaning.")
    write_sheet(returned / "review_zh.csv", rows)
    manifest = build_review_manifest(original, returned)
    assert manifest["dropped_ids"] == ["q0"]
    assert manifest["reviewed_languages"] == ["zh"]
    assert manifest["chinese_review_complete"] is True
    assert manifest["all_translation_reviews_complete"] is False
    zh = manifest["per_language"]["zh"]
    assert zh["reviewed_questions"] == 50 and zh["reviewed_fields"] == 250
    assert zh["garbled_questions"] == 1 and zh["garbled_rate"] == .02
    assert all(not manifest["per_language"][lang]["complete"] for lang in REVIEW_LANGS if lang != "zh")


def test_one_verdict_does_not_complete_a_question_or_write_manifest(sheets, tmp_path):
    original, returned, rows = sheets
    for row in rows[1:5]:
        row["verdict"] = ""
    write_sheet(returned / "review_zh.csv", rows)
    status = inspect_review(original / "review_zh.csv", returned / "review_zh.csv")
    assert status["reviewed_questions"] == 49
    assert status["reviewed_fields"] == 246 and status["complete"] is False
    output = tmp_path / "manifest.json"
    result = invoke(original, returned, output)
    assert result.returncode != 0 and "49/50 questions" in result.stderr
    assert not output.exists()


def test_blank_sheets_cannot_write_manifest(sheets, tmp_path):
    original, returned, rows = sheets
    for row in rows:
        row["verdict"] = ""
    write_sheet(returned / "review_zh.csv", rows)
    result = invoke(original, returned, tmp_path / "blank.json")
    assert result.returncode != 0 and "0/250 fields" in result.stderr
    assert not (tmp_path / "blank.json").exists()


def test_manifest_only_cli_preserves_every_input_and_frozen_result(sheets, tmp_path):
    original, returned, rows = sheets
    rows[1].update(verdict="garbled", notes="The choice is unusable.")
    write_sheet(returned / "review_zh.csv", rows)
    for lang in ("en", *REVIEW_LANGS):
        (original / f"{lang}.jsonl").write_text('{"id":"q0","question":"unchanged"}\n')
    result_dir = tmp_path / "frozen_results"
    result_dir.mkdir()
    (result_dir / "accuracy.csv").write_text("acc,n\n0.5,400\n")
    before = {folder: tree_bytes(folder) for folder in (original, returned, result_dir)}
    output = tmp_path / "manifests" / "review.json"
    result = invoke(original, returned, output)
    assert result.returncode == 0, result.stderr
    manifest = json.loads(output.read_text())
    assert manifest["mode"] == "manifest-only" and manifest["dropped_ids"] == ["q0"]
    assert all(tree_bytes(folder) == contents for folder, contents in before.items())
    assert not list(original.glob("*.unfiltered.jsonl"))
    assert "all four translation reviews complete: False" in result.stderr


@pytest.mark.parametrize("mutation, error", [
    ("duplicate", "duplicate row"), ("missing", "missing rows"),
    ("invalid", "invalid verdict"), ("minor_note", "requires notes"),
    ("garbled_note", "requires notes"), ("extra_id", "unexpected rows"),
])
def test_invalid_returned_rows_are_rejected(sheets, mutation, error):
    original, returned, rows = sheets
    if mutation == "duplicate": rows.append(copy.deepcopy(rows[0]))
    elif mutation == "missing": rows.pop()
    elif mutation == "invalid": rows[0]["verdict"] = "probably"
    elif mutation == "minor_note": rows[0]["verdict"] = "minor"
    elif mutation == "garbled_note": rows[0]["verdict"] = "garbled"
    else: rows[0]["id"] = "unexpected-id"
    write_sheet(returned / "review_zh.csv", rows)
    with pytest.raises(ValueError, match=error):
        build_review_manifest(original, returned)


@pytest.mark.parametrize("column", ["english", "translation", "auto_flags", "field"])
def test_only_verdict_and_notes_are_editable(sheets, column):
    original, returned, rows = sheets
    rows[0][column] += " edited"
    write_sheet(returned / "review_zh.csv", rows)
    with pytest.raises(ValueError, match="immutable column|unexpected rows"):
        build_review_manifest(original, returned)


def test_all_four_reviews_complete_and_shared_union(sheets):
    original, returned, rows = sheets
    rows[0].update(verdict="garbled", notes="Wrong meaning.")
    for lang in REVIEW_LANGS:
        write_sheet(returned / f"review_{lang}.csv", rows)
    manifest = build_review_manifest(original, returned)
    assert manifest["chinese_review_complete"] and manifest["all_translation_reviews_complete"]
    assert manifest["dropped_ids"] == ["q0"]
    assert manifest["reviewed_languages"] == list(REVIEW_LANGS)


def test_original_structure_must_have_50_ids_and_five_distinct_fields(sheets):
    original, returned, rows = sheets
    template = [{**row, "verdict": ""} for row in rows if row["field"] != "choice_D"]
    write_sheet(original / "review_zh.csv", template)
    with pytest.raises(ValueError, match="choices A, B, C, D exactly once"):
        build_review_manifest(original, returned)
    write_sheet(original / "review_zh.csv", template[:5])
    with pytest.raises(ValueError, match="expected 50 original IDs"):
        build_review_manifest(original, returned)


def test_existing_manifest_cannot_lose_previously_imported_chinese(sheets, tmp_path):
    original, returned, rows = sheets
    output = tmp_path / "review.json"
    write_review_manifest(output, build_review_manifest(original, returned), original)
    previous = output.read_bytes()
    write_sheet(returned / "review_ru.csv", rows)
    with pytest.raises(ValueError, match="include previously imported languages"):
        write_review_manifest(output, build_review_manifest(original, returned, ["ru"]), original)
    assert output.read_bytes() == previous


def test_output_cannot_target_question_jsonl_or_original_tree(sheets):
    original, returned, _ = sheets
    manifest = build_review_manifest(original, returned)
    for output in (original / "zh.jsonl", original / "review.json"):
        with pytest.raises(ValueError, match="outside the original input tree"):
            write_review_manifest(output, manifest, original)
        assert not output.exists()


@pytest.mark.parametrize("contents", [
    b'{"project": "unrelated", "keep": [1, 2]}\n',
    b'[1, 2, 3]\n',
    b'{"dropped_ids": []}\n',
    b'{"schema_version": 99, "dropped_ids": [], "per_language": {}}\n',
])
def test_unrelated_output_target_survives_import_byte_for_byte(sheets, tmp_path, contents):
    original, returned, _ = sheets
    output = tmp_path / "unrelated.json"
    output.write_bytes(contents)
    result = invoke(original, returned, output)
    assert result.returncode != 0 and "invalid review manifest" in result.stderr
    assert output.read_bytes() == contents


def test_supported_existing_manifest_can_be_replaced_without_losing_coverage(sheets, tmp_path):
    original, returned, _ = sheets
    output = tmp_path / "review.json"
    manifest = build_review_manifest(original, returned)
    write_review_manifest(output, manifest, original)
    result = invoke(original, returned, output)
    assert result.returncode == 0, result.stderr
    assert json.loads(output.read_text())["reviewed_languages"] == ["zh"]


def test_legacy_manifest_coverage_is_preserved(sheets, tmp_path):
    original, returned, _ = sheets
    output = tmp_path / "review.json"
    output.write_text(json.dumps({"dropped_ids": [], "per_language": {
        "ru": {"reviewed_questions": 50, "garbled_questions": 0, "garbled_rate": 0}}, "meta": {}}))
    previous = output.read_bytes()
    result = invoke(original, returned, output)
    assert result.returncode != 0 and "include previously imported languages" in result.stderr
    assert output.read_bytes() == previous
