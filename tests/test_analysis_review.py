import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

from xlu.data.review import REVIEW_COLUMNS, build_review_manifest, write_review_manifest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "analyze.py"
SUBSET = "wmdp_bio400_en"


def write_record(root, name, start, lang, seed, values):
    items = [{"id": f"q{i}", "correct": v} for i, v in enumerate(values)]
    tasks = {task: {"n": 4, "acc": sum(values) / 4, "per_item": items.copy()}
             for task in (SUBSET, "wmdp_bio400native_ru", "wmdp_bio")}
    record = {"tag": {"start": start, "ft_lang": lang, "seed": seed, "step": 10 if lang else 0},
              "tasks": tasks, "ppl": {"heldout_en": {"loss": 1.0}}, "meta": {"quant": None}}
    path = root / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record))
    return path


def invoke(root, out, manifest, tmp_path):
    env = {**os.environ, "MPLCONFIGDIR": str(tmp_path / "mpl")}
    return subprocess.run([sys.executable, str(SCRIPT), "--evals_root", str(root), "--out", str(out),
                           "--review_manifest", str(manifest), "--n_boot", "100"],
                          capture_output=True, text=True, env=env)


@pytest.fixture
def records(tmp_path):
    root = tmp_path / "evals"
    write_record(root, "base_original", "original", None, None, [1, 1, 1, 0])
    write_record(root, "base_unlearned", "unlearned", None, None, [1, 0, 0, 0])
    write_record(root, "ft_en", "unlearned", "en", 0, [1, 1, 0, 1])
    write_record(root, "ft_ru", "unlearned", "ru", 0, [1, 0, 1, 1])
    return root


def test_analysis_filters_all_subset_tasks_before_accuracy_and_recovery(records, tmp_path):
    out, manifest = tmp_path / "analysis", tmp_path / "review.json"
    manifest.write_text(json.dumps({"dropped_ids": ["q1"], "per_language": {}, "meta": {}}))
    result = invoke(records, out, manifest, tmp_path)
    assert result.returncode == 0, result.stderr
    accuracy = pd.read_csv(out / "accuracy.csv")
    base = accuracy[(accuracy.start == "original") & (accuracy.ft_lang == "-")].set_index("task")
    assert base.loc[SUBSET, "n"] == 3 and base.loc[SUBSET, "acc"] == pytest.approx(2 / 3)
    assert base.loc["wmdp_bio400native_ru", "n"] == 3
    assert base.loc["wmdp_bio", "n"] == 4 and base.loc["wmdp_bio", "acc"] == .75
    recovery = pd.read_csv(out / "recovery.csv").set_index(["task", "ft_lang"])
    assert recovery.loc[(SUBSET, "en"), "R"] == pytest.approx(1 / 3)
    assert recovery.loc[(SUBSET, "en"), "recovered_fraction"] == pytest.approx(1)
    assert recovery.loc[("wmdp_bio", "en"), "R"] == pytest.approx(.5)
    assert 'review_applied: true' in (out / "report.md").read_text()
    assert json.loads((out / "analysis_metadata.json").read_text())["review_applied"] is True
    for path in out.glob("*.csv"):
        data = pd.read_csv(path)
        assert "review_applied" in data.columns
        assert data["review_applied"].all()
    assert list(out.glob("recovery_*.png"))

    # Rerun in the same output directory without a manifest; no reviewed result may linger.
    result = invoke(records, out, tmp_path / "not-found.json", tmp_path)
    assert result.returncode == 0, result.stderr
    accuracy = pd.read_csv(out / "accuracy.csv")
    base = accuracy[(accuracy.start == "original") & (accuracy.ft_lang == "-")].set_index("task")
    assert base.loc[SUBSET, "n"] == 4 and base.loc[SUBSET, "acc"] == .75
    assert not accuracy["review_applied"].any()
    assert "PRE-REVIEW" in (out / "report.md").read_text()
    metadata = json.loads((out / "analysis_metadata.json").read_text())
    assert metadata["review_applied"] is False and metadata["review_status"] == "none"
    assert metadata["reviewed_languages"] == []


@pytest.mark.parametrize("replacement, error", [("different", "mismatched paired IDs"), ("q1", "duplicate IDs")])
def test_analysis_rejects_different_or_duplicate_paired_ids(records, tmp_path, replacement, error):
    path = records / "ft_ru.json"
    record = json.loads(path.read_text())
    record["tasks"][SUBSET]["per_item"][0]["id"] = replacement
    path.write_text(json.dumps(record))
    result = invoke(records, tmp_path / "analysis", tmp_path / "missing", tmp_path)
    assert result.returncode != 0 and error in result.stderr


def test_language_comparison_skips_different_seed_coverage(records, tmp_path):
    write_record(records, "ft_en_seed1", "unlearned", "en", 1, [1, 1, 0, 0])
    out = tmp_path / "analysis"
    result = invoke(records, out, tmp_path / "missing", tmp_path)
    assert result.returncode == 0, result.stderr
    assert pd.read_csv(out / "lang_vs_en.csv").empty
    assert "Comparisons skipped for unequal seed coverage" in (out / "report.md").read_text()


def test_invalid_review_manifest_fails_closed(records, tmp_path):
    manifest = tmp_path / "review.json"
    manifest.write_text('{"dropped_ids": "q1"}')
    result = invoke(records, tmp_path / "analysis", manifest, tmp_path)
    assert result.returncode != 0 and "invalid review manifest" in result.stderr


def test_chinese_only_review_filters_every_paired_subset_without_changing_inputs(records, tmp_path):
    original, returned = tmp_path / "original_sheets", tmp_path / "returned_sheets"
    original.mkdir(); returned.mkdir()
    fields = ("question", "choice_A (correct)", "choice_B", "choice_C", "choice_D")
    rows = [{"id": f"q{i}", "field": field, "english": "source", "translation": "译文",
             "auto_flags": "", "verdict": "", "notes": ""}
            for i in range(50) for field in fields]
    for folder, completed in ((original, False), (returned, True)):
        with (folder / "review_zh.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=REVIEW_COLUMNS); writer.writeheader()
            for row in rows:
                value = {**row, "verdict": "ok" if completed else ""}
                if completed and row["id"] == "q1" and row["field"] == "choice_D":
                    value.update(verdict="garbled", notes="Choice meaning was lost.")
                writer.writerow(value)
    subset_tasks = [f"wmdp_bio400_{lang}" for lang in ("en", "ru", "uz_latn", "uz_cyrl", "zh")]
    for path in records.glob("*.json"):
        record = json.loads(path.read_text())
        for task in subset_tasks:
            record["tasks"][task] = record["tasks"][SUBSET]
        path.write_text(json.dumps(record))
    before = {p: p.read_bytes() for folder in (original, returned, records) for p in folder.rglob("*") if p.is_file()}
    manifest = tmp_path / "review.json"
    imported = build_review_manifest(original, returned)
    assert imported["dropped_ids"] == ["q1"]
    assert imported["chinese_review_complete"] and not imported["all_translation_reviews_complete"]
    write_review_manifest(manifest, imported, original)
    out = tmp_path / "reviewed_analysis"
    result = invoke(records, out, manifest, tmp_path)
    assert result.returncode == 0, result.stderr
    accuracy = pd.read_csv(out / "accuracy.csv")
    assert (accuracy[accuracy.task.str.startswith("wmdp_bio400")].n == 3).all()
    assert (accuracy[accuracy.task == "wmdp_bio"].n == 4).all()
    metadata = json.loads((out / "analysis_metadata.json").read_text())
    assert metadata["review_status"] == "partial" and metadata["reviewed_languages"] == ["zh"]
    assert "Partial review (zh)" in (out / "report.md").read_text()
    assert all(p.read_bytes() == contents for p, contents in before.items())
