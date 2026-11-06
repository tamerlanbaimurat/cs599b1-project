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
