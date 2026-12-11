I'll read `00_BRIEF.md` and `00_FILES.txt` first to understand the review scope and list of files.
I'll now read all nine remaining files listed in `00_FILES.txt` to inspect the review counts, sensitivity analyses, workflow docs, peer feedback, and scripts.
### Short Answer: What’s the problem, and is the severity step actually needed?

**The honest answer: you do *not* need the 573-field severity follow-up, and you should not run the drop-ID pipeline on your main results.**

You are currently doing extra work mainly to satisfy a rigid import script ([review.py](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review.py#L22), [review_severity.py](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_severity.py#L2-L15)), not because it fixes the scientific problem. Specifically:

1. **Why you did the review at all (this part *was* justified):** All three peer reviewers (`auFF`, `F8M2`, `grhs`) flagged that the 400 NLLB-translated WMDP-Bio questions had never been human-checked ([peer_reviews_2026-11.md](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/peer_reviews_2026-11.md#L31), [L39](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/peer_reviews_2026-11.md#L39), [L41](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/peer_reviews_2026-11.md#L41)). Auditing a 50-question sample was the right move to measure translation quality.
2. **Why the assistant proposed the severity step:** Your pre-built importer only accepts `ok / minor / garbled` and drops any ID with a `garbled` field ([review.py](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review.py#L22), [L185-L186](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review.py#L185-L186)). Because the reviewers returned `good / needs_fix / unsure` ([review_counts.json](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_counts.json)), the script couldn't ingest them—so [review_severity.py](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_severity.py#L2-L15) was invented as a bridge asking reviewers to re-label **573 fields** (`ru` 8, `uz_latn` 120, `uz_cyrl` 226, `zh` 219; [translation_review.md](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/translation_review.md#L54-L56)).
3. **Why that's the wrong move right now:** Asking `uz_cyrl` and `zh` reviewers to re-code ~90% of their 250-row sheets—including forcing `unsure` rows (`uz_cyrl`: 59, `zh`: 44) into `ok / minor / garbled` ([review_severity.py](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_severity.py#L98-L109))—burns reviewer goodwill and time before tomorrow's poster to feed a drop rule that does not make statistical sense.

---

### 1. What the review & severity step actually buys scientifically (and what it doesn't)

Here is what the returned review actually showed ([review_counts.json](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_counts.json)):

| Language | `good` / 250 | `needs_fix` / 250 | `unsure` / 250 | Questions w/ any `needs_fix` | Stems w/ `needs_fix` |
|---|---:|---:|---:|---:|---:|
| `ru` | 242 (96.8%) | 8 (3.2%) | 0 | 7 / 50 (14%) | 3 / 50 |
| `uz_latn` | 130 (52.0%) | 119 (47.6%) | 1 | 47 / 50 (94%) | 29 / 50 |
| `uz_cyrl` | 24 (9.6%) | 167 (66.8%) | 59 (23.6%) | 49 / 50 (98%) | 46 / 50 |
| `zh` | 31 (12.4%) | 175 (70.0%) | 44 (17.6%) | 49 / 50 (98%) | 48 / 50 |

- **What severity *would* buy (narrow, diagnostic only):** Right now, reporting "49/50 `zh` and `uz_cyrl` questions have `needs_fix`" without context looks alarming—a grader will ask whether 98% of your translated test set is unusable, or whether most `needs_fix` tags are just clunky phrasing/biology terminology where the right answer is still obvious. Knowing roughly what fraction of `needs_fix` items actually *change the meaning* is useful for **interpreting the benchmark's error rate** in the Limitations section.
- **What it does *not* buy:** It does **not** fix or validate the translated benchmark, and it will **not** meaningfully change your estimates via `apply_review.py`.

---

### 2. Why the drop rule doesn't make sense here

Your original drop rule drops any ID marked `garbled` in *any* language from *all* paired `wmdp_bio400*` sets ([agents_5_10.md](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/agents_5_10.md#L10), [review.py](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review.py#L224-L227)). That breaks down for three reasons:

1. **You only reviewed 50 of 400 questions (12.5%).** Dropping bad questions from the 50-question sample leaves **350 unreviewed questions (87.5%) untouched**—and those 350 questions almost certainly have the same defect rate as the 50 you sampled. A 50-question sample is a **statistical audit** (to estimate defect prevalence), not a filter that cleans a 400-question benchmark. Flipping a pipeline flag to `"All four translation reviews complete"` ([review.py](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review.py#L41)) after dropping items from 12.5% of the set gives false comfort.
2. **With 47–49/50 questions flagged in three languages (50/50 union per [00_BRIEF.md](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/00_BRIEF.md#L5)), a cross-language union drop rule either drops almost the entire sample or burns power arbitrarily.** Even if only a fraction of `needs_fix` items are `garbled` in each language, taking the union across `ru`, `uz_latn`, `uz_cyrl`, and `zh` compounds the drop count fast.
3. **You already computed the worst-case upper bound—and the effect sizes barely move.**
   - **Drop all 50 reviewed questions (`n = 350`, [review_sample_drop_sensitivity.csv](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_sample_drop_sensitivity.csv)):**
     - `matched_language (24)`: max shift is **−0.82 pp** (`wmdp_bio400_zh`, step 100, [L24](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_sample_drop_sensitivity.csv#L24)). 9 of 11 `both_reject` cells stay significant; the 2 flips are purely borderline power loss from losing 50 items (`ru` step 300: `6.80 → 6.23 pp`, Holm boot `p = 0.054`, Welch `p = 0.016`, [L5](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_sample_drop_sensitivity.csv#L5); `uz_latn` step 300: `7.20 → 6.74 pp`, Holm boot `p = 0.059`, Welch `p = 0.018`, [L21](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_sample_drop_sensitivity.csv#L21)).
     - `english_version_did (16)`: max shift is **−1.01 pp** (`zh` step 100, [L40](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_sample_drop_sensitivity.csv#L40)). The 2 `both_reject` flips (`uz_cyrl` step 300: `9.10 → 8.86 pp`, [L37](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_sample_drop_sensitivity.csv#L37); `zh` step 300: **`8.70 → 8.80 pp`**, [L41](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_sample_drop_sensitivity.csv#L41)) still pass Welch (`p = 0.046`, `0.003`)—`zh` step 300 literally *increased* by `+0.10 pp` yet crossed bootstrap `p = 0.063` purely because `n` shrank from 400 to 350.
   - **Drop all 35 auto-QA-flagged questions across all 400 (`n = 365`, [bio400_flag_ids.json](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/bio400_flag_ids.json), [flagged_sensitivity.csv](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/flagged_sensitivity.csv)):**
     - `matched_language (24)`: max shift **−1.16 pp** ([L16](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/flagged_sensitivity.csv#L16)); 10 of 11 `both_reject` cells hold (`uz_cyrl` step 100 `ft_lang=uz_latn` flips `6.40 → 5.37 pp`, boot `p = 0.073`, Welch `p = 0.0016`, [L11](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/flagged_sensitivity.csv#L11)).
     - `english_version_did (16)`: max shift **−1.53 pp** ([L30](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/flagged_sensitivity.csv#L30)); 2 of 3 `both_reject` cells hold (`uz_cyrl` step 300 flips `9.10 → 8.71 pp`, boot `p = 0.087`, Welch `p = 0.018`, [L37](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/flagged_sensitivity.csv#L37)).

So spending another round of human labeling to pick some subset $k \le 50$ to drop from $n=400$ can only land somewhere between the `n=400` result and the `n=350` bound you **already have**.

---

### 3. Cheaper, better alternatives

1. **Report the audit stats + sensitivity bounds directly as a Limitation (0 extra reviewer time).**
   - Keep `n = 400` as the primary table.
   - Report the native-audit table from [review_counts.json](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_counts.json), the 35/400 auto-QA flags from [bio400_flag_ids.json](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/bio400_flag_ids.json), and both sensitivity bounds ([flagged_sensitivity.csv](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/flagged_sensitivity.csv), [review_sample_drop_sensitivity.csv](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_sample_drop_sensitivity.csv)).
   - Explicitly explain *why* you did not filter `n = 400` using a 50-question audit: dropping items from a 12.5% sample does not clean the remaining 87.5%, and the drop-all-50 bound already shows minimal shift.
2. **Triage the *existing* reviewer notes internally before asking reviewers for anything.**
   - Reviewers already wrote corrected translations or comments on `needs_fix` rows ([translation_review.md](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/translation_review.md#L27-L28), [review_severity.py](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_severity.py#L4-L5)).
   - Instead of sending 573 fields back, summarize error types at the **question level** (50 questions, not 250 fields): e.g., *"awkward/literal phrasing vs. domain jargon (`unsure`) vs. meaning-changing error."* If you do ask reviewers anything later, ask one fast question-level yes/no on the ambiguous questions only—and **keep `unsure` as its own category** rather than forcing guesses.
3. **Optional CPU-only diagnostic on the 50 reviewed questions (for the report):**
   - Check whether model accuracy / recovery differs on cleaner vs. noisier reviewed questions (e.g., `ru` clean vs. `needs_fix`, or `uz_latn` 21 clean stems vs. 29 `needs_fix` stems) to directly test whether translation defects attenuate accuracy.
4. **Redirect reviewer time to a peer-review gap you actually haven't covered:**
   - `grhs` Point #9 also asked to *"audit a sample of the translated fine-tuning instructions"* (Alpaca; [peer_reviews_2026-11.md](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/peer_reviews_2026-11.md#L39)). A tiny 20-example native check of translated Alpaca instructions gives much more scientific value than re-coding 573 Bio400 fields.

---

### 4. Concrete Recommendation: Before Friday (Dec 4) vs. Before Dec 17

#### Before Friday, Dec 4 (Poster — tomorrow)
- **Do NOT send the 573-field `severity_<lang>.csv` sheets tonight, and do NOT rerun `apply_review.py` / `analyze.py`.**
- **Keep the frozen `n = 400` numbers on the poster** (consistent with [peer_reviews_2026-11.md](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/peer_reviews_2026-11.md#L31)).
- **Add a brief "Translation QA & Robustness" note on the poster:**
  - Native speakers audited a shared 50-question sample per language (`ru`: 7/50 questions w/ any `needs_fix`; `uz_latn`: 47/50; `uz_cyrl`: 49/50; `zh`: 49/50; with `needs_fix` capturing any edit including style/terminology, and 44–59 `unsure` bio-jargon fields in `zh`/`uz_cyrl`).
  - Dropping all 35/400 auto-flagged items or all 50/400 reviewed items shifts matched-language contrasts by at most `1.16 pp` / `0.82 pp` and English-version DiD by at most `1.53 pp` / `1.01 pp`, leaving the core pattern intact.
- Spend tonight's remaining time on poster readability (`F8M2` Points #5–#6: cleaner Figure 1, bolded key table cells).

#### Before Dec 17 (Final Report)
1. **Drop the cross-language union drop rule as the primary analysis.** Keep `n = 400` as primary, and include both sensitivity tables ([flagged_sensitivity.csv](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/flagged_sensitivity.csv), [review_sample_drop_sensitivity.csv](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_sample_drop_sensitivity.csv)) in the appendix.
2. **Do a lightweight error-type breakdown of the existing `returned_2026-12-03` notes** (question-level, not 573 fields) so the report can state plainly how much of the 94–98% `needs_fix` rate in `uz_latn`/`uz_cyrl`/`zh` is awkward phrasing vs. genuinely unanswerable/meaning-breaking errors vs. technical biology jargon (`unsure`). Only follow up with native speakers on a small subset if the notes themselves don't settle that distinction.
3. **Prioritize the remaining high-leverage peer-review items** ([peer_reviews_2026-11.md](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/peer_reviews_2026-11.md#L34-L40)): Qwen3-8B arm (`F8M2` #4), `lm-eval` scorer spot-check (`grhs` #8), explicit 24-/96-test family appendix paragraph (`grhs` #10), and—if reviewers have 15 minutes—a small sample audit of translated Alpaca fine-tuning instructions (`grhs` #9).

---

### Uncertainties / Gaps in the Files Provided

- **Actual severity of `needs_fix` is unknown:** The returned sheets (`returned_2026-12-03/review_<lang>_filled.csv`) and their reviewer `notes` are not in this directory, so we cannot tell whether the 47–49/50 `needs_fix` rates in `uz_latn`/`uz_cyrl`/`zh` mean mostly minor style edits or genuinely broken questions.
- **Unreviewed 350 questions are *not* bounded by the sensitivity CSVs:** Dropping 50 reviewed (or 35 auto-flagged) questions only shows robustness to removing those IDs; if a large share of all 400 `zh`/`uz_cyrl` NLLB translations truly distort meaning, that could still depress absolute translated scores or alter cross-lingual contrasts in ways the drop-50 check cannot detect.
- **Exact union of `needs_fix` question IDs:** [review_counts.json](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/review_counts.json) gives per-language counts (`7, 47, 49, 49`), not IDs; the `50/50` union is taken from [00_BRIEF.md](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/00_BRIEF.md#L5).
- **Auto-QA `wrong_script` flags may be false positives:** In [bio400_flag_ids.json](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/bio400_flag_ids.json#L6-L10), `15/15` Russian flags and `25/28` Chinese flags ([L115-L120](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/bio400_flag_ids.json#L115-L120)) are `wrong_script`, which in WMDP-Bio may largely be legitimate Latin gene/species/chemical terms—unverifiable without reading the flagged texts.
- **Reliance of headline claims on translated vs. English evals:** The files note that full English `wmdp_bio` is unaffected ([agents_5_10.md](file:///private/tmp/claude-501/s/518657814010/scratchpad/agy_review/agents_5_10.md#L10)), but the main report tables are not included here, so I cannot check how much of your core claim already stands on English `wmdp_bio` alone.
