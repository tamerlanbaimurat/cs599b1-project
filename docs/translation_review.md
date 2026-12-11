# Importing human translation reviews after Phase10

All experiments and their outputs are frozen. Work locally on the Mac. This workflow
writes only a review manifest; it never edits question JSONLs, original review sheets,
evaluation records or analysis results. Do not run it on SCC.

The Chinese working copy is `runs/translation_review/phase10/review_zh.csv`, outside the
frozen input tree and ignored by Git. It is an exact, blank-verdict copy of the original
`data/eval/wmdp_bio400/review_zh.csv`. Keep returned files in the working directory with
their original `review_<lang>.csv` names. Keep completed copies for later combined imports.

## Message for the Chinese reviewer

> Please review the attached Chinese translation sheet: 50 questions, with five rows
> each (the question and choices A–D). Compare every English field with its Chinese
> translation. Fill in **verdict** on every row: **ok** = faithful and usable;
> **minor** = a small issue but the meaning is usable; **garbled** = meaning is lost,
> changed, or unusable. Briefly explain each minor/garbled decision in **notes**.
> Edit only verdict and notes; keep IDs, field labels, text, flags and columns unchanged.
> Please return the completed UTF-8 CSV with all 250 verdicts filled in. Thank you!

No verdict has been supplied by the executor, and no message has been sent.

## Returned reviews (2026-12-03): audit + bounds

All four native-speaker reviews (ru, uz_latn, uz_cyrl, zh) came back on 2026-12-03. They use
a different scale from the one above: every field is **good**, **needs_fix** (usually with a
corrected translation or comment) or **unsure**. Copies are kept in
`runs/translation_review/phase10/returned_2026-12-03/`; the two workbooks are also converted
to `review_<lang>_filled.csv` there. Every sheet has the 50 original IDs × 5 fields with the
English, translation and flags unchanged. Counts (numbers only) are in
`results/translation_qa/review_counts.json`:

| | good | needs_fix | unsure | questions with a needs_fix | stems with a needs_fix |
|---|---|---|---|---|---|
| ru | 242 | 8 | 0 | 7 | 3 |
| uz_latn | 130 | 119 | 1 | 47 | 29 |
| uz_cyrl | 24 | 167 | 59 | 49 | 46 |
| zh | 31 | 175 | 44 | 49 | 48 |

**Decision (2026-12-03): audit + bounds, no severity step, no review manifest.** The team
followed Gemini Neon High's advice (docs/advice_2026-12-03c_gemini_neon.md). The main result
stays on all 400 questions. The review measures translation quality; it does not filter the set:

- Only 50 of the 400 questions were reviewed. Dropping questions from that sample leaves the
  other 350 untouched, and they very likely have the same problems. A sample estimates the
  defect rate; it cannot clean the set.
- needs_fix covers any suggested edit, including style and terminology, so it is not a drop
  criterion. The unsure fields are kept as their own category.
- Two bounds are reported instead. Dropping all 50 reviewed questions (350 kept) moves each
  matched-language contrast by at most 0.82 pp and each English-version difference by at most
  1.01 pp (`results/translation_qa/review_sample_drop_sensitivity.csv`). Dropping the 35
  auto-flagged questions (365 kept) moves them by at most 1.16 / 1.53 pp
  (`results/translation_qa/flagged_sensitivity.csv`). The both-test verdicts that change do
  so because the redraw test loses power with fewer questions. For example, the step-300 zh
  English-version difference goes 8.70 → 8.80 pp, but its bootstrap Holm p rises to 0.063.
  Welch still rejects in every such case.

So the severity sheets in `runs/translation_review/phase10/severity_2026-12-03/` are **not
sent**, and `apply_review.py` / the analysis refresh below are **not run** on these reviews.
`scripts/review_severity.py` stays for its `count` command (which produced
`review_counts.json`); its `make`/`convert` commands are unused.

Still to do for the final report (Dec 17):
- Put both sensitivity tables in the appendix. In Limitations, explain that a 50-question
  sample measures quality but does not clean the 350 unreviewed questions.
- Sort the reviewers' existing notes per question into awkward wording / terminology /
  meaning changed. Ask the reviewers a follow-up only where the notes don't settle it.
- Optional: a native check of about 20 translated Alpaca instructions (peer reviewer grhs,
  point 9).

(A partial drop need not land exactly between the n = 400 and n = 350 results, but all of
these shifts are small.)

On 2026-12-03 at 19:51 the original templates `data/eval/wmdp_bio400/review_uz_cyrl.csv` and
`review_zh.csv` were overwritten with filled verdicts. They were restored byte for byte from
the SCC frozen checkout (sha256 81198cb2… and 29ca90a4…). The filled versions are kept as
`returned_2026-12-03/review_<lang>_filled.csv`.

The sections below describe the original ok/minor/garbled import workflow. It is kept for
reference but not used for these reviews.

## Import a completed Chinese sheet

Replace the **working copy** with the returned completed file; never replace the frozen
original. From the repository root:

```bash
uv run python scripts/apply_review.py --manifest-only \
  --originals-dir data/eval/wmdp_bio400 \
  --reviews-dir runs/translation_review/phase10 \
  --langs zh \
  --manifest data/manifests/wmdp_bio400_review.json
```

The importer checks exactly 50 original IDs and all five fields per ID, including the
original `(correct)` annotations. It rejects duplicate/missing/unexpected rows, changed
English/Chinese text or flags, malformed columns, invalid verdicts and missing explanations
for minor/garbled verdicts. Every selected sheet must have all 250 verdicts. A question is
reviewed only after **all five** of its fields have verdicts. Blank or partial sheets
produce an error and leave any existing manifest unchanged.

Row/column sorting is allowed; values outside verdict and notes must match the original
exactly. UTF-8 with or without a BOM is accepted. Verdicts are trimmed and case-normalized.
Sheet hashes and all field verdicts/notes are recorded as provenance in the manifest.

One garbled field drops its ID from **every paired Bio400 subset**, including English and
both Uzbek scripts. Full English `wmdp_bio` is unaffected. Analysis applies the shared
`dropped_ids` list in memory; the importer never rewrites or backs up JSONLs.

## Import all four completed translation reviews

Once all four returned copies are present and complete:

```bash
uv run python scripts/apply_review.py --manifest-only \
  --originals-dir data/eval/wmdp_bio400 \
  --reviews-dir runs/translation_review/phase10 \
  --langs ru uz_latn uz_cyrl zh \
  --manifest data/manifests/wmdp_bio400_review.json
```

Omitting `--langs` discovers the available canonical translation-sheet filenames. An
explicit list is useful when other working copies are still incomplete. Replacing an
existing manifest requires including every previously imported language again, so a
later import cannot silently discard an earlier Chinese review or its shared exclusions.
The target must be new or a recognized Bio400 review manifest (current v2 or the original
legacy format). An unrelated existing JSON file is rejected without changing its bytes.

The manifest and CLI distinguish `chinese_review_complete` from
`all_translation_reviews_complete`. The latter becomes true only when valid completed
reviews for **ru, uz_latn, uz_cyrl and zh** are included. Chinese-only completion does not
clear the other languages' pre-review status. Analysis metadata `review_applied` means
filtering was applied; it is not evidence that all four human reviews are complete.

Analysis determines review status when reading the manifest and persists `review_status`
and `reviewed_languages` in its metadata. No manifest means `PRE-REVIEW`; a completed
Chinese-only import is `Partial review (zh)`; all four validated complete sheets yield
`All four translation reviews complete`. Legacy manifests cannot certify all-five-field
completion and remain partial. Tie summaries reuse that status. Figure 2 reads it from
`extra_metadata.json` beside `matched_language.csv`, checks agreement with the CSV, and
has no free-text flag that can declare full review. Historical pre-review metadata remains
supported without modifying the published figure or its source outputs.

No real review manifest has been created during workflow preparation. After completed
reviews are imported, any analysis refresh must use new output directories and preserve
the completed study's frozen results. This task does not run an analysis refresh.

## Refresh the analysis locally after import

Run these from the repository root on the Mac once the manifest exists. Write to new
folders and never overwrite `results/analysis_p10*`. Read the Phase10 records from
`runs/evals_p10_final_snapshot` (178 records), not `runs/evals_p10`, which is incomplete
on the Mac. Review filtering does not change token exposure, and `token_exposure.py`
needs training data that exists only on SCC, so reuse the frozen counts with `--tokens_csv`.

```bash
uv run python scripts/analyze.py --evals_root runs/evals runs/evals_p10_final_snapshot --out results/analysis_p10_reviewed
```

```bash
uv run python scripts/analyze_extra.py --evals_root runs/evals runs/evals_p10_final_snapshot --out results/analysis_p10_reviewed --tokens_csv results/analysis_p10/tokens_seen.csv --n_boot 10000
```

For the balanced three-seed analysis, add `--seeds 0 1 2` to both commands and write to
`results/analysis_p10_3seed_reviewed`. `analyze_extra.py` keeps only the token rows for
those seeds and stops unless the rows match the analysed fine-tuning checkpoints one to one.
Both scripts read `data/manifests/wmdp_bio400_review.json` by default. `analyze_extra.py`
stops if `analyze.py` wrote the folder with a different manifest. Then regenerate Figure 2
from `results/analysis_p10_reviewed/matched_language.csv` with a new `--output-prefix`.
