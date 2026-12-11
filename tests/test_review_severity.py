"""good / needs_fix / unsure sheets -> severity sheet -> standard review copy the importer accepts."""

import csv
import importlib.util
import io
import sys
from pathlib import Path

import pytest

from xlu.data.review import REVIEW_COLUMNS, inspect_review

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("review_severity", ROOT / "scripts/review_severity.py")
sev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sev)

FIELDS = ("question", "choice_A", "choice_B (correct)", "choice_C", "choice_D")


def write(path: Path, rows: list[dict], columns) -> Path:
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=list(columns))
    w.writeheader()
    w.writerows(rows)
    path.write_text(buf.getvalue(), encoding="utf-8")
    return path


@pytest.fixture
def sheets(tmp_path):
    orig = [dict(id=f"wmdp-bio-{i:04d}", field=f, english=f"en {i} {f}\r\nline", translation=f"tr {i} {f}",
                 auto_flags="", verdict="", notes="") for i in range(50) for f in FIELDS]
    (tmp_path / "orig").mkdir()
    write(tmp_path / "orig/review_uz_latn.csv", orig, REVIEW_COLUMNS)
    returned = [dict(r, english=r["english"].replace("\r\n", "\n"), verdict="good") for r in orig]
    returned[0] |= dict(verdict="needs_fix", notes="better wording")      # id 0 question
    returned[7] |= dict(verdict="needs_fix", notes="wrong term")          # id 1 choice_B
    returned[12] |= dict(verdict="unsure", notes="")                      # id 2 choice_B
    write(tmp_path / "returned.csv", returned, REVIEW_COLUMNS)
    return tmp_path


def test_make_then_convert_is_accepted_by_importer(sheets):
    original, rows = sev.load("uz_latn", sheets / "returned.csv", sheets / "orig")
    todo = sev.make(original, rows)
    assert [(r["id"], r["reviewer_verdict"]) for r in todo] == [
        ("wmdp-bio-0000", "needs_fix"), ("wmdp-bio-0001", "needs_fix"), ("wmdp-bio-0002", "unsure")]
    filled = [dict(todo[0], severity="minor"), dict(todo[1], severity="Garbled"), dict(todo[2], severity="ok")]
    out = sev.convert(original, rows, filled)
    sev.write_csv(sheets / "review_uz_latn.csv", REVIEW_COLUMNS, out, bom=False)
    rep = inspect_review(sheets / "orig/review_uz_latn.csv", sheets / "review_uz_latn.csv")
    assert rep["complete"] and rep["garbled_ids"] == ["wmdp-bio-0001"]
    assert rep["verdict_counts"] == {"garbled": 1, "minor": 1, "ok": 248}


def test_convert_rejects_missing_severity_and_unexplained_minor(sheets):
    original, rows = sev.load("uz_latn", sheets / "returned.csv", sheets / "orig")
    todo = sev.make(original, rows)
    with pytest.raises(ValueError, match="exactly"):
        sev.convert(original, rows, todo[:2])
    with pytest.raises(ValueError, match="must be one of"):
        sev.convert(original, rows, todo)                               # blank severity
    with pytest.raises(ValueError, match="needs a reviewer note"):
        sev.convert(original, rows, [dict(todo[0], severity="ok"), dict(todo[1], severity="ok"),
                                     dict(todo[2], severity="minor")])  # unsure field has no note


def test_load_rejects_changed_text_and_unknown_verdict(sheets, tmp_path):
    rows = sev.read(sheets / "returned.csv")
    write(tmp_path / "bad1.csv", [dict(rows[0], translation="edited"), *rows[1:]], REVIEW_COLUMNS)
    with pytest.raises(ValueError, match="translation changed"):
        sev.load("uz_latn", tmp_path / "bad1.csv", sheets / "orig")
    write(tmp_path / "bad2.csv", [dict(rows[0], verdict="garbled"), *rows[1:]], REVIEW_COLUMNS)
    with pytest.raises(ValueError, match="not good/needs_fix/unsure"):
        sev.load("uz_latn", tmp_path / "bad2.csv", sheets / "orig")


def test_count(sheets):
    original, rows = sev.load("uz_latn", sheets / "returned.csv", sheets / "orig")
    c = sev.count(original, rows)
    assert c["verdicts"] == {"good": 247, "needs_fix": 2, "unsure": 1}
    assert (c["questions_any_needs_fix"], c["questions_stem_needs_fix"], c["questions_all_fields_assessed"]) == (2, 1, 49)
