# R1b preflight STOP: source duplicates under distinct IDs

R1b is implemented: the manifest has237 world-history IDs in the R1 group and `virology/test/4`, `virology/test/102` in a separate R1b group with reason **blank choice in source**. No benchmark text was translated or edited by hand. Intended Chinese task counts are rest988, college biology144, virology164 and full13,803.

The read-only scan covered **the question and all four choices of every retained Chinese row**, using the exact tested scanner (including null/whitespace handling). It found:

| Retained Chinese full scope | Finding |
|---|---:|
| Rows |13,803|
| Answer labels aligned with frozen English |13,803/13,803|
| Blank fields |0|
| Invalid choice count |0|
| Duplicate IDs |0|
| Identical normalized question + four-choice content groups |76|
| Rows with repeated normalized nonempty answer choices |31|

Whitespace is collapsed and text case-folded only for comparison; source text is never rewritten. Repeated content retains distinct canonical IDs. Of the76 content groups,73 are also identical in frozen English. Of the31 repeated-choice rows,14 also have repeated choices in English.

The three Chinese-only equal-content pairs are:

- miscellaneous/test/387 and547;
- professional_psychology/test/73 and444;
- professional_psychology/test/419 and548.

Their gold labels are C in both members. Seventeen repeated-choice rows do not have repeated choices in frozen English; all IDs are saved in `r1b_verified_quality_scan.json`. These are diagnostic classifications, not new exclusions.

R1b says to STOP on further duplicates. Accordingly, **no R1b CPU retry or Phase10C–F job has been submitted**. No extra IDs have been removed. A reviewed duplicate policy or further exclusion decision is needed before proceeding. If “duplicated” was intended to mean repeated IDs only, that gate passes; content/choice findings remain source-quality limitations requiring an explicit decision.

## Frozen Russian scan — note only

| File | Rows | Blank fields | Duplicate IDs | Equal-content groups | Repeated-choice rows |
|---|---:|---:|---:|---:|---:|
|rest1k|1,000|0|0|0|7|
|college biology|144|0|0|0|0|
|virology|166|0|0|0|0|
|full|14,042|1|0|67|54|

The Russian blank is choice A at `college_chemistry/test/69`. Russian data, eval records, item counts and all frozen numbers remain unchanged. Duplicate content is assessed within each file, not across overlapping subsets.

## Execution and preservation

R1 code/manifest commit196a0ef and STOP checkpointb3dee70 were synced. Completed translation8454853 was never repeated (313s L40S/scc-505;0.08694 GPU-h). CPU8455635 ended exit1/41s; its claim/log/qacct are preserved under `runs/failed_attempts/8455635.p10_prepare/`. CPU R1 retry8457337 ended exit1/39s and its current claim/log remain in place, preventing an accidental retry. No compute followed the duplicate preflight.

All112 Mac CPU tests pass, including strict alignment outside exclusions, unchanged frozen inputs, exact matched-ID utility scopes, and detection of blank/null fields and all duplicate categories. The last full frozen verification matched122 eval JSONs,360 original FT-folder files and43 frozen result files. Nothing was pushed. Native review and all later data/baseline/training/analysis gates remain pending.

Resolved by reviewed R1c: duplicate means duplicate IDs for the blocking gate. Retain all13,803 canonical rows. Repeated content and choices above remain source-quality notes; no extra exclusions. The blank Russian choice is a limitation note only. CPU preparation may resume after preserving8457337 and committing/syncing the tested policy.
