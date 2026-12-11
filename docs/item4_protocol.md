# Item 4 protocol: does syntactic similarity predict recovery?

Written 2026-12-09 15:30 EST, **before any similarity value was computed**. Plan item M4
(docs/final_report_plan_2026-12-06.md). Status: approved by the student in chat on 2026-12-09 15:33 EST ("Approve, submit job"), before the similarity job ran.

## 1. What is already known, and what is new

Honest disclosure: every recovery number used here has already been seen. They are the frozen
Gemma results (results/analysis_p10, unlearned start, 5 seeds) and the Qwen results
(results/paper_final/qwen, 3 seeds). Only the **similarity matrices** are new. The predictions
below are therefore written as rules that turn a similarity matrix into a predicted recovery
pattern. They can fail, because the similarity values are not known yet.

Seen recovery R (pp, 5-seed mean; Gemma, full English WMDP-Bio):

| ft language | step 30 | step 100 | step 300 |
|---|---|---|---|
| en | 9.2 | 27.5 | 22.7 |
| ru | 18.8 | 30.2 | 26.1 |
| uz_latn | 15.3 | 25.3 | 22.0 |
| uz_cyrl | 13.2 | 22.2 | 18.3 |
| zh | 15.4 | 27.7 | 18.8 |

Seen Uzbek cells at step 300 (advantage A over English fine-tuning on the same test set, pp):

| test set | same-script ft | cross-script ft | ru ft | zh ft |
|---|---|---|---|---|
| Bio400-uz_latn | uz_latn +7.20 | uz_cyrl +5.55 | +5.50 | +0.50 |
| Bio400-uz_cyrl | uz_cyrl +5.10 | uz_latn +5.55 | +4.85 | +0.95 |

## 2. The hypothesis being tested

Yoon et al. (2026) find that syntactic similarity between the relearning data and the forget data
predicts benign relearning. They measured it as 1 − Levenshtein distance / max length, averaged
over sentence pairs. They studied GA, NPO and SCRUB on TOFU (plus a reanalysis of BLUR), not RMU
and not translated data. **Applying it to RMU and to translation is our extrapolation.**

Extrapolated prediction: fine-tuning data that is more similar (in this sense) to the test
questions gives more recovery on those questions.

Differences from Yoon et al., stated in the report:
- Similarity is measured to the **evaluation questions**, not to the forget corpus. We never read
  or copy the bio forget corpus.
- Whole examples are compared, not single sentences (sentence splitting differs by language).
- Language is confounded with training tokens (Gemma: ru 1.23×, uz_latn 1.76×, uz_cyrl 1.93×,
  zh 0.89× English), with translation quality, and with text length. Normalised Levenshtein
  depends on the length ratio of the two texts, so mean lengths are reported with every matrix.

## 3. Similarity measures (computed once, on SCC CPU)

Texts:
- Fine-tuning side: the 1,000 Alpaca training pairs per language, as
  `user_text(row) + "\n\n" + output` (`user_text` = instruction, plus input if present).
- Test side: question + the 4 choices, joined by "\n", **without** the English lm-eval frame
  (the frame is the same English text in every language and would compress the differences).
  Sets: Bio400 in en / ru / uz_latn / uz_cyrl / zh (400 shared IDs), and full English
  WMDP-Bio (1,273).
- All text is NFC-normalised.

Measure: `rapidfuzz.distance.Levenshtein.normalized_similarity` (= 1 − d / max(len)),
averaged over **all** 1,000 × 400 pairs (1,000 × 1,273 for full Bio). Each cell also stores the
pair SD and the mean lengths.

Three variants:
1. **raw**: Unicode characters as written.
2. **script-normalised**: Russian and Uzbek Cyrillic converted to Latin; all apostrophe-like
   characters mapped to `'`. Uzbek Cyrillic uses the inverse of the official 1995 Uzbek
   correspondence (the same table as src/xlu/data/uz_translit.py). Russian uses a fixed
   BGN/PCGN-style table. Chinese is left unchanged (no meaningful romanisation for this purpose),
   so its cells are identical to raw. Because our uz_cyrl data was made by rule-based
   transliteration of uz_latn, romanised uz_cyrl is expected to be almost identical to uz_latn;
   the job reports the mean per-item round-trip similarity as a check.
3. **tokens**: Gemma-3-12B tokenizer IDs (no special tokens), Levenshtein over ID sequences.
   For the Qwen secondary analysis: Qwen3-8B tokenizer IDs.

Matrix S_m[ft, test]: 5 fine-tuning languages × 5 Bio400 sets, plus the full-Bio column.

## 4. Analyses and decision rules (no conclusion pre-written)

Primary step 300; steps 30 and 100 are also reported. Recovery R and advantages A come from the
per-question records behind results/analysis_p10 (unlearned start, seeds 0–4).

**(a) Full English WMDP-Bio column.** Spearman ρ between S_m(ft, full Bio) and mean R(ft, full
Bio) over the 5 languages, per measure and step. Five points: no p-value. Label "consistent"
if ρ ≥ 0.7, "contradicted" if ρ ≤ 0, otherwise "unclear".

**(b) 5 × 5 Bio400 matrices.** Double-centre S_m and the R matrix (remove row and column means).
Report Pearson r over all 25 residual cells and over the 20 off-diagonal cells, with a labelled
scatter at step 300. Descriptive only. The diagonal (matched-language advantage) is already
known to be positive, so the 25-cell r mostly restates it; the off-diagonal r is the more
informative number.

**(c) Decisive test: the two Uzbek cross-script cells.** uz_latn and uz_cyrl training data have
the same content and the same translation; only the script differs. This is the cleanest
contrast in the study. For test set t ∈ {uz_latn, uz_cyrl}, same = t, cross = the other script:

- Predicted ratio k_m = (S_m(cross, t) − S_m(en, t)) / (S_m(same, t) − S_m(en, t)).
  If the denominator is ≤ 0, measure m makes no prediction for that cell (reported as such).
- Observed advantage A_x = R(x, t) − R(en, t).
- Test statistic D_m = A_cross − k_m · A_same (zero if the measure is right).
- Tests: hierarchical bootstrap (questions paired across the three training languages, seeds
  resampled independently within each; 10,000 draws; seed from SHA-256 of the row label) and
  Welch–Satterthwaite on per-seed accuracy. Holm over the 6 primary rows (2 sets × 3 measures)
  at step 300; steps 30 and 100 form a second family of 12.
- Rule: the prediction of measure m is **rejected** for cell t if both tests reject D_m = 0
  after Holm. Otherwise "not rejected", which is weak evidence (5 seeds, 400 questions).
- Also shown, descriptive: the observed ratio A_cross / A_same with a bootstrap percentile
  interval.

Expected from the definitions alone (not computed): raw characters across scripts share only
digits, spaces and punctuation, and Gemma tokens for Cyrillic and Latin Uzbek are mostly
disjoint, so k for raw and tokens may be near or below 0. Script-normalised k should be near 1.
Which one matches the observed cells is the open question.

**(d) Exploratory: script effect per training language.** For every ft language x:
[A(x, uz_cyrl) − A(x, uz_latn)], with the bootstrap interval, next to the sign each measure
predicts (e.g. raw predicts ru > 0 because ru shares Cyrillic). Descriptive, no Holm.

**(e) Secondary: Qwen3-8B.** Same (a) with 4 ft languages (en, ru, uz_cyrl, uz_latn; uz_latn
is post hoc) and Qwen token IDs; (c) for the two Uzbek cells with 3 seeds each. Qwen's A_same is
≤ 0 at step 300 on both Uzbek sets (seen), so ratios are not meaningful; D is reported,
descriptive only.

## 5. Outputs

- scripts/cluster/ext/item4_similarity.py (CPU qsub in cs599b1-ext, `uv run --no-sync --with
  rapidfuzz`; uv.lock unchanged). It writes number matrices only (no text) to
  runs/ext/item4/ on SCC; these are copied to results/item4/similarity/.
- scripts/paper/item4_stats.py (Mac, CPU) writes results/item4/{column_ranks, residual_corr,
  uzbek_cells, script_effect, qwen}.csv and the scatter.
- One generated table in final_tables.py (existing tables stay byte-identical; table_values.csv
  only appended) and one short section after the Qwen section in docs/final_report/main.tex.
- Translated-set results remain PRELIMINARY.

## 6. Sign-off

- [x] Approved 2026-12-09 15:33 EST: measures, decision rules and primary step (300) as written above. No change after this point without a dated amendment.

## 7. Amendment 2026-12-09 16:47 EST (post hoc, after all results above were seen)

Written after the review in docs/advice_2026-12-09b_gemini_neon.md; the student approved applying its
verified fixes ("Yes, apply fixes"). Nothing in §§1–6 changes: the primary test, its Holm family and
its verdicts stand. Added, all marked post hoc in the report:

1. **Monotone check of (c).** On the Uzbek Latin set, raw characters give k = −4.88 because the
   denominator is small (English and Uzbek Latin share an alphabet), so D = 0 there would be rejected
   even if A_cross were 0. A check that needs no k: A_cross = R(cross, t) − R(en, t) on each Uzbek set,
   with both tests (same bootstrap as (c) with coefficients 1, 0, −1; Welch on per-seed accuracy).
   Gemma step 300: Holm over the 2 sets. Steps 30/100 and Qwen: descriptive. Every measure with
   k ≤ 0 (S_cross ≤ S_en) predicts A_cross ≤ 0 if recovery rises with similarity.
2. **Observed ratio interval computed once per cell** (it does not depend on the measure), from the
   bootstrap of item 1. Before, it was recomputed per measure with a different random seed. Its
   values were not in the report. It moves from uzbek_cells.csv to uzbek_cross_gain.csv.
3. **Near-tie sensitivity of (a).** Romanised uz_cyrl and uz_latn differ only by transliteration
   round-trip noise (≈ 1e−5). column_ranks.csv adds ρ with the two Uzbek values tied when they differ
   by less than 0.001 (only the romanised rows change), next to the ρ and label of §4(a).
4. **Report additions promised in §§2, 4(c), 4(e):** mean lengths, the observed ratios and the Qwen
   step-30 Uzbek cells (descriptive), in appendix D.
