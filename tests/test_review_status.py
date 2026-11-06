"""Review coverage is decided at manifest load and carried to downstream output."""
import csv
import importlib.util
import json
from pathlib import Path
import sys

import pandas as pd
import pytest

from xlu.data.review import (
    REVIEW_COLUMNS, REVIEW_LANGS, ReviewState, ReviewStatus,
    build_review_manifest, parse_review_manifest,
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import apply_review


def load_script(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


plot = load_script("paper_review_status", "scripts/paper/plot_matched_language.py")
controller = load_script("tie_review_status", "results/scc_phase10/a1_a2_analysis.py")


@pytest.fixture
def sheets(tmp_path):
    originals, returned = tmp_path / "originals", tmp_path / "returned"
    originals.mkdir()
    returned.mkdir()
    rows = [dict(id=f"q{i}", field=field, english="English", translation="Translation",
                 auto_flags="", verdict="", notes="")
            for i in range(50) for field in ("question", "choice_A", "choice_B", "choice_C", "choice_D")]
    for lang in REVIEW_LANGS:
        for folder, verdict in ((originals, ""), (returned, "ok")):
            with (folder / f"review_{lang}.csv").open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=REVIEW_COLUMNS)
                writer.writeheader()
                writer.writerows({**row, "verdict": verdict} for row in rows)
    return originals, returned


@pytest.mark.parametrize("languages,state,label", [
    (None, ReviewState.NONE, "PRE-REVIEW"),
    (["zh"], ReviewState.PARTIAL, "Partial review (zh)"),
    (list(REVIEW_LANGS), ReviewState.COMPLETE, "All four translation reviews complete"),
])
def test_analysis_status_reaches_tie_summary_and_figure(sheets, tmp_path, languages, state, label):
    manifest_path = tmp_path / "review.json"
    if languages is not None:
        manifest_path.write_text(json.dumps(build_review_manifest(*sheets, languages)))
    metadata, status = apply_review([], manifest_path)
    assert status.state == state and status.label == label
    assert ReviewStatus.from_metadata(metadata) == status

    # Synthetic analysis outputs stay in the temporary directory.
    rows = []
    for evaluation, training in (("ru", ("ru",)), ("uz_latn", ("uz_latn", "uz_cyrl")),
                                 ("uz_cyrl", ("uz_latn", "uz_cyrl")), ("zh", ("zh",))):
        for language in training:
            for step in (10, 30, 100, 300):
                rows.append(dict(task=f"wmdp_bio400_{evaluation}", ft_lang=language, step=step,
                    delta_pp=1, hierarchical_ci_low_pp=-1, hierarchical_ci_high_pp=2,
                    hierarchical_p_holm=.5, holm_family_size=24, language_n_seeds=5,
                    english_n_seeds=5, n_questions=400, review_applied=metadata["review_applied"]))
    csv_path = tmp_path / "matched_language.csv"
    pd.DataFrame(rows).to_csv(csv_path, index=False)
    (tmp_path / "extra_metadata.json").write_text(json.dumps(metadata))
    data = plot.load_plot_data(csv_path)
    assert data.review_status == status
    figure = plot.make_figure(data)
    assert any(label in text.get_text() for text in figure.texts)
    plot.plt.close(figure)

    tie_row = dict(ft_lang="en", step=300, tie_robust_R_n_seeds=5,
                   tie_robust_original_change_n_seeds=3)
    for mode in ("standard", "tie_robust"):
        for metric in ("R", "recovered_fraction"):
            tie_row[f"{mode}_{metric}_mean"] = .1
            tie_row[f"{mode}_{metric}_std"] = .01
    pd.DataFrame([tie_row]).to_csv(tmp_path / "headline_full_bio_tie_robust.csv", index=False)
    assert f"Review status: **{label}**" in controller.tie_summary(tmp_path, status)

    if state == ReviewState.NONE:
        # Published metadata predates explicit coverage and must still reproduce PRE-REVIEW.
        (tmp_path / "extra_metadata.json").write_text('{"review_applied": false}')
        assert plot.load_plot_data(csv_path).review_status.label == "PRE-REVIEW"
    else:
        pd.DataFrame(rows).assign(review_applied=False).to_csv(csv_path, index=False)
        with pytest.raises(ValueError, match="disagrees with its analysis metadata"):
            plot.load_plot_data(csv_path)


def test_inconsistent_completion_is_rejected_at_boundary(sheets):
    manifest = build_review_manifest(*sheets, ["zh"])
    manifest["all_translation_reviews_complete"] = True
    with pytest.raises(ValueError, match="inconsistent completion flags"):
        parse_review_manifest(manifest)
    with pytest.raises(ValueError, match="inconsistent analysis review status"):
        ReviewStatus.from_metadata({"review_applied": True, "review_status": "complete",
                                    "reviewed_languages": ["zh"]})


def test_legacy_applied_flag_or_question_counts_cannot_certify_full_review():
    assert ReviewStatus.from_metadata({"review_applied": True}).state == ReviewState.PARTIAL
    manifest = {"dropped_ids": [], "meta": {}, "per_language": {
        lang: {"reviewed_questions": 50, "garbled_questions": 0, "garbled_rate": 0}
        for lang in REVIEW_LANGS}}
    assert parse_review_manifest(manifest).status.state == ReviewState.PARTIAL
