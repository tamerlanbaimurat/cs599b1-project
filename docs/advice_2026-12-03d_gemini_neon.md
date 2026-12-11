# Gemini 4 Neon High: poster review after the ASD-STE100 rewrite (2026-12-03, ~22:10 ET)

Run with agy (read-only, plan mode, no shell) on a bundle of the poster (PDF, PNG, HTML, template, figure SVGs,
build script), the result CSV/JSON files it reads, the example poster and the peer reviews. No data/ or runs/.
Brief and file list: docs/advice_2026-12-03d_brief/. Links below were rewritten to repository paths; line numbers
refer to the version it reviewed. `poster/poster_template_BEFORE_STE.html` was a bundle-only copy of the
template before the rewrite (not in the repository).

## Claude's check (before acting on it)

Verified against the files:
- **Figure 4 Chinese arrow hidden:** true (per-step +6.2 vs equal-token +7.4 pp; the arrow collapsed between the
  dots). Fixed: when two values are < 2 pp apart, a small arrow is drawn just above the dots.
- **"35 flagged" lost "auto-":** true; the footer now says "35 auto-flagged (50 checked)".
- **Qwen card past tense:** true, and my own rewrite also overclaimed "outside the test set": selection uses the
  873 WMDP-Bio questions outside the 400 paired ones, which are part of full WMDP-Bio. Now "We will select RMU
  outside the 400 test questions." and "We wrote the protocol before any Qwen result."
- **"after 100 steps" is ambiguous:** true. Step-100 recovered fractions are 54.1–73.6%; at step 300 uz_cyrl is
  44.5% and zh 45.7% (headline_full_bio.csv). Summary and heading 1 now say "returns by step 100", "all 5 languages".
- **Heading 4 drift ("increase" vs lead over English):** true. Now "Equal token counts remove only the early Uzbek
  difference" (at equal tokens uz_cyrl is −5.6 pp vs English, Holm 0.010; ru +6.6 / zh +7.4 stay, Holm 0.07).
- **Dagger meaning:** true; for uz_cyrl step 300 the English-version difference keeps Welch but loses the bootstrap
  (Holm 0.042 → 0.087) without the 35 auto-flagged questions. Caption: "†: Welch only without 35 auto-flagged".
- **R can be negative:** true (en step 10: −4.2 pp), so "Recovery R = the accuracy change …".
- All numbers on the poster match numbers.json and results/ (its audit, spot-checked).

Applied (all still 1 page, 33 px spare): items 1–6 of its list, plus "mainly" → "most", Fig 2 caption in past tense
with "(± SD)", "All four settings", the peer-review items, "50% of removed", "Fine-tuning tokens (thousands)",
the Fig 3 axis line stops at 16, the Fig 5 green label moved off the axis, "1,273".

Not applied:
- Naming "bootstrap + Welch" in the card 3 caption (did not fit in 3 lines); it keeps "both tests".
- An "English" label in the Fig 4 left panel (no free area; colours match the header chips and the Fig 2 legend).
- Layout polish (pill row in "What we did", no-break hyphens, 2-column footer, upright captions): design changes
  left for the team.
- "We did not run LoRA" (loses the meaning; relearning is the project's term) and "undo this" (kept "Safe
  fine-tuning can make it return"). "exploratory" kept as a statistics term.
- Its STE word list is marked unsure by itself (return, help, explain, publish, ability); the poster now avoids
  help/explain/suggest/too/release and uses "returns" intransitively.

---

This is a strong draft: it meets the portrait 24 × 36 in requirement ([poster_requirements_slide.png](peer_reviews_2026-11/poster_requirements_slide.png)), the small-multiples Figure 1 cleanly resolves `F8M2`’s crowding critique, and every auto-filled number in [poster.html](poster/poster.html) matches [numbers.json](poster/numbers.json) and the raw `results/` CSV/JSON files.

There are, however, **several ASD-STE100 violations**, **three meaningful accuracy/meaning drifts introduced by the STE rewrite**, **one broken arrow in Figure 4**, and **one premature past-tense claim on the Qwen card** that should be fixed before printing.

---

## 1. ASD-STE100 (Issue 9) Compliance

Every non-title text item in [poster.html](poster/poster.html), [qwen_panel.html](poster/qwen_panel.html), and `poster/figures/*.svg` was audited. Items not listed below are clean (or exempt labels/citations).

| Location | Exact poster text | STE rule broken | Compliant rewrite (≤ length) |
|---|---|---|---|
| **Summary** | `"100 safe fine-tuning steps return more than half of the removed WMDP-Bio accuracy in all languages."` | Approved meaning (`return` is not approved as a transitive verb meaning "restore"). | `"In all 5 languages, 54–74% of removed English WMDP-Bio accuracy returns in 100 safe steps."` *(or use `recover` if added to project TVs)* |
| **Why ask?** | `"Safe fine-tuning can make it return."` | Borderline approved meaning (`return` = go back to a position/condition; idiomatic causative `"make it return"`). | `"Safe fine-tuning can undo this."` *(if `undo` allowed)* or `"Safe fine-tuning increases it again."` |
| **Why ask?** | `"Does the language or script of the data change this?"` | Unclear pronoun reference (`this` sits right after `"Most tests use only English."`, not `"return"`). | `"Does the data language or script change that recovery?"` |
| **What we did** | `"Recovery R = accuracy increase of the unlearned model."` | Missing article (`the`) + accuracy nit (`change` covers negative values too). | `"Recovery R = the accuracy change of the unlearned model."` *(same line)* |
| **What we did** | `"Training tokens, relative to English (same content):"` | `-ing` modifier (`Training`, unless TN) + unapproved phrase (`relative to` — see unsure list). | `"Fine-tuning tokens vs. English (same content):"` *(label)* |
| **Insight 1 heading** | `"In all languages, 54–74% of the removed accuracy is back after 100 steps"` | Approved meaning (`back` is only approved for rear position/part, not `"restored"`). | `"In all 5 languages, 54–74% of the removed accuracy returns at step 100"` *(or `"all 5 languages recover..."` if `recover` is a project TV)* |
| **Insight 1 caption** | `"By step 100, accuracy increased by 22.2 to 30.2 pp; then it decreased."` | One topic per sentence / avoid semicolon joining clauses. | `"By step 100, accuracy increased by 22.2 to 30.2 pp. Then it decreased."` |
| **Insight 1 caption** | `"Grey: the original model, same fine-tuning: only −2.9 to +0.1 pp."` | Double-colon fragment; telegraphic. | `"Grey: original model (same fine-tuning), only −2.9 to +0.1 pp."` |
| **SVG Fig 1** | `"50% back"` | Approved meaning (`back` = rear, even in a short label). | `"50% of gap"` or `"50% line"` |
| **Insight 2 heading** | `"Accuracy increases mainly in the removed domain"` | Unapproved word (`mainly` — see unsure list). | `"Accuracy increases most in the removed domain"` |
| **Insight 2 caption** | `"MMLU biology and medicine: 9.7–12.5 of 19.8 pp is back. Other subjects change by only −0.9 to +1.4 pp."` | Approved meaning (`is back`) + tense switch (`change` present vs. past elsewhere). | `"MMLU bio and med increased by 9.7–12.5 of 19.8 pp. Other subjects changed by only −0.9 to +1.4 pp."` |
| **SVG Fig 2** | `"MMLU bio & med"` | Ampersand `&` (minor; acceptable in axis label). | `"MMLU bio/med"` *(optional)* |
| **Insight 3 heading** | `"Fine-tuning in the test language helps that test more"` | Approved meaning (`help` = assist, not "increase a benchmark score"; also vague). | `"Same-language fine-tuning gives higher translated accuracy"` *(see §2 for scope)* |
| **Insight 3 caption** | `"†: fails without flagged items"` | Unapproved word (`flagged`, unless TN). | `"†: Welch only without 35 auto-flagged"` *(also more accurate; see §2)* |
| **Insight 4 heading** | `"Token counts explain only the early Uzbek increase"` | Unapproved word (`explain` — see unsure list) + meaning drift (§2). | `"Equal tokens remove only the early Uzbek difference"` |
| **Insight 4 caption** | `"Russian +6.6, Chinese +7.4: exploratory (Holm p 0.07)."` | Unapproved word (`exploratory`, unless declared as a project TN). | `"Russian +6.6, Chinese +7.4 (Holm p = 0.07)."` *(or declare `exploratory` a TN)* |
| **SVG Fig 4** | `"Training tokens (thousands)"` | `-ing` modifier (`Training`, unless TN). | `"Fine-tuning tokens (thousands)"` *(or `"Tokens seen (thousands)"`)* |
| **Insight 5 caption** | `"All four decreased WMDP-Bio to 24.4–30.9% and MMLU by 8.2–43.2 pp (limit: 5 pp). We did no relearning."` | Missing noun after `"All four"`; `"did no"` vs. `"did not do"`; `relearning` is an `-ing` noun not in the brief's allowed TN list. | `"All four settings cut WMDP-Bio..."` → no (`cut` unapproved) → `"All four runs decreased WMDP-Bio to 24.4–30.9% and 1k-MMLU by 8.2–43.2 pp (limit: 5 pp). We did not run LoRA."` |
| **Card 6 (Qwen)** | `"Protocol written before any Qwen result."` | **Passive voice** + omitted verb/article (`protocol` also unapproved unless TN). | `"We wrote the plan before any Qwen result."` *(or `"protocol"` if TN)* |
| **Card 6 (Qwen)** | `"RMU selected outside the test set."` | **Passive voice** + wrong tense (Stage 2 hasn't run yet!). | `"We will select RMU outside the test set."` |
| **What to do** | `"Test unlearning in users’ languages, not only English."` | Possessive apostrophe (`users’` — see unsure list). | `"Test unlearning in all user languages, not only English."` |
| **What to do** | `"Use original-model controls and compare domains."` | Two instructions in one procedural sentence. | `"Use original-model controls. Compare domains."` |
| **Peer review** | `"Native check, 4 × 50 Qs"` | Informal abbreviation (`Qs`). | `"Native check, 4 × 50 questions"` *(fits line)* |
| **Peer review** | `"Figure ① split by language"` | Approved meaning (`split` = crack/break apart, not divide). | `"Figure ① divided by language"` |
| **Footer: Translation check** | `"Native speakers suggested changes (style too) to ru 7, uz-Latn 47, uz-Cyrl 49, zh 49 of 50 questions."` | Unapproved word (`suggested`); **Rule 1.2 violation** (`too` = "excessively" only, NEVER "also"!); awkward word order. | `"Native check (50 questions; also style): changes in ru 7, uz-Latn 47, uz-Cyrl 49, zh 49."` |
| **Footer: Translation check** | `"Without the 35 flagged / 50 checked questions, matched-language differences change ≤ 1.16 / 0.82 pp, English-version differences ≤ 1.53 / 1.01 pp."` | Comma splice + paired slashes (`/`) + unapproved `flagged` (unless TN) + lost `auto-` (§2). | `"Without 35 auto-flagged or 50 checked items, matched differences change ≤ 1.16 or 0.82 pp and English-version ≤ 1.53 or 1.01 pp."` |
| **Footer: Limitations** | `"We selected RMU on WMDP-Bio, also a test set. Accuracy is not real-world capability. We release no dangerous text."` | Fragment appositive (`also a test set`); unapproved `real-world`, `capability`, and meaning of `release` (mechanical release, not publish). | `"We selected RMU on the WMDP-Bio test set. Accuracy is not actual ability. We do not publish dangerous text."` |

*(Note: [fig_qwen.svg](poster/figures/fig_qwen.svg) is not embedded in state A; its two lines are labels only.)*

### Words where I am unsure of exact ASD-STE100 Issue 9 dictionary status
Without the Issue 9 dictionary table in front of me, verify these if strict Issue 9 compliance is graded:
- **`return` (v):** Confident transitive "restore accuracy" is unapproved; **unsure** whether intransitive `"accuracy returns"` stretches the approved meaning ("go back to a previous position/condition")—using `increase` or declaring `recover` a project TV is safer.
- **`help` (v):** Approved as "make it easier / assist", **unsure** whether Issue 9 forbids `"helps that test"`, though scientifically it is the wrong verb anyway.
- **`relative to` / `mainly` / `explain`:** Historically **unapproved** in STE (Issues 7–8); **unsure** if Issue 9 added any of them. Safe swaps (`vs.`, `most`, `remove ... difference`) avoid the risk.
- **`publish` / `share` / `release` (v):** `release` is historically mechanical ("let go"); **unsure** whether `publish` or `give` is the approved Issue 9 word for releasing data/text (`We do not give out` is phrasal—avoid).
- **`ability` / `native` / `protocol` / `later` / `exploratory` / `relearning` / `training`:** **Unsure** of core Issue 9 approval for `ability` (vs. `capacity`/`can`), `native`, `protocol` (`plan` is safer), and `later`; `exploratory`, `relearning`, `auto-flagged`, and `machine-translated` are fine only if treated as project technical terms.
- **Possessive `users’`:** STE generally restricts `'s`/`s'` possessives; **unsure** of the exact Issue 9 exception for human nouns (`user languages` avoids it).

---

## 2. Numbers, Rounding, Claims, and Meaning Drift

### Numerical audit (poster vs. [numbers.json](poster/numbers.json) vs. `results/`)
**All numbers on the poster match `numbers.json` and the underlying `results/` files**, with zero calculation errors found. Minor rounding/formatting notes:
- **`zh 0.89×` token ratio:** Exact step-300 mean ratio from [tokens_seen.csv](../results/analysis_p10/tokens_seen.csv) is `890,913 / 995,456 = 0.89498`, which correctly rounds to **`0.89×`**. Note that [table_values.csv](../results/paper_final/table_values.csv#L124) stores 4-decimal `0.895` (which would double-round to `0.90` if someone checked from Table A1 instead of `tokens_seen.csv`).
- **`Holm p 0.07` (Insight 4):** In [token_matched.csv](../results/paper_final/dec2/token_matched.csv#L5-L8), Russian is `0.0738` and Chinese is `0.0665`—both round to `0.07` at 2 decimals, though writing `Holm p = 0.07` (or `0.07–0.07`, or `p ≥ 0.07`? No, `0.0665 < 0.07`!) is clearer with `=`.
- **`+6.7 to +10.8 pp` (Insight 3) and `+3.3 / +7.0` (`specific`):** Half-up rounding of exact `.x5` midpoints (`6.65`, `10.75`, `3.25`, `6.95`) in [matched_language.csv](../results/analysis_p10/matched_language.csv) and [english_version_did.csv](../results/paper_final/dec2/english_version_did.csv), consistent with `pp()` in [build_poster.py](../scripts/poster/build_poster.py#L66-L70).
- **Formatting inconsistency:** `1,000` (What we did, Fig 5) vs. `1273` (What we did, Insight 1) and `2000` (Fig 5 `ELM C3 η = 2000`).

### Claims that say more than the evidence
1. **Card 6 (`"RMU selected outside the test set."`):** Factually premature—Stage 2 (`RMU`) is `next` and nothing is measured yet. Change to future tense (`"We will select RMU outside the test set."`).
2. **Summary (`"...the removed WMDP-Bio accuracy in all languages."`) & Insight 1 (`"In all languages, 54–74%... after 100 steps"`):**
   - `"all languages"` overstates 5 tested languages and leaves ambiguous whether the metric is English WMDP-Bio (it is) or translated Bio400 (where some seeds/languages recover `< 50%`).
   - `"after 100 steps"` can be misread as "at step 100 and onward", whereas by step 300 `uz_cyrl` drops to **44.5%** and `zh` to **45.7%** ([headline_full_bio.csv](../results/analysis_p10/headline_full_bio.csv#L19-L21)). Use **`at step 100`** and **`all 5 languages`**.
3. **Insight 3 heading (`"Fine-tuning in the test language helps that test more"`):**
   - Overgeneralizes beyond the **400 translated questions**: on English WMDP-Bio at step 30, Russian fine-tuning beats English fine-tuning by `+9.7 pp` ([welch_language_vs_en.csv](../results/paper_final/dec2/welch_language_vs_en.csv#L6)). Scope the heading to **translated** tests/questions.
   - Caption `"†: fails without flagged items"` overstates slightly (still passes Welch `p = 0.018`, loses bootstrap `p = 0.087`; [flagged_sensitivity.csv](../results/translation_qa/flagged_sensitivity.csv#L37)) and omits that dropping the 50 reviewed items also moves **both** `uz_cyrl` (`p = 0.095`) and `zh` (`p = 0.063`) across the bootstrap threshold ([review_sample_drop_sensitivity.csv](../results/translation_qa/review_sample_drop_sensitivity.csv#L37-L41)).
4. **Insight 5 caption (`"...and MMLU by 8.2–43.2 pp"`):** Omits that this is the **1,000-question non-bio MMLU gate** (`mmlu_rest1k`, where RMU dropped `4.5 pp`), not full MMLU (where RMU dropped `6.7 pp`).
5. **Footer `Translation check`:** Omitting `unsure` counts (`uz_cyrl` 59/250, `zh` 44/250; [review_counts.json](../results/translation_qa/review_counts.json)) is acceptable for space, **but** keeping `PRELIMINARY` on Card 3 is essential because dropping 50 reviewed items does not bound defect rates in the 350 unreviewed questions.
6. **Unexplained uncertainty bars:** Card 2 (`fig_specificity.svg`) never states that error bars are `± 1 SD` across 5 seeds; Card 3 (`fig_matched.svg`) never states that bars are 95% hierarchical bootstrap CIs or names the first test in `"both tests"` (bootstrap + Welch).

### Did the STE rewrite change any meaning? (comparing [poster_template_BEFORE_STE.html](poster/poster_template_BEFORE_STE.html) → [poster_template.html](poster/poster_template.html))
**Yes — four concrete meaning shifts:**
1. **Serious (Footer):** `"35 auto-flagged / 50 reviewed"` → `"35 flagged / 50 checked"`. Dropping `auto-` makes `35` look like 35 of the 50 human-checked questions instead of 35 machine-flagged items out of 400.
2. **Serious (Insight 4 heading):** `"Token counts explain the early Uzbek lead, not Russian or Chinese"` → `"Token counts explain only the early Uzbek increase"`. Replacing `lead` with `increase` makes it sound like Uzbek's *own* recovery (`+13.2`–`+15.3 pp`) disappears at equal tokens, rather than its *advantage over English*.
3. **Moderate (Insight 3 heading):** `"recovers more on its questions"` → `"helps that test more"`. Vague and awkward for a hazardous-knowledge test.
4. **Minor (Insight 1 & Peer review):** `"within 100 steps"` → `"after 100 steps"` (ambiguous at step 300); `"Exact ties move R ≤ 0.254 pp"` → `"Exact ties: R ±0.254 pp"` (reads like a `±` error bar rather than a `≤` max bound).

---

## 3. Design and Readability at Print Size (24 × 36 in, 1–2 m)

Overall hierarchy, color coding, and balance are very good—nothing overflows the 24 × 36 in page in [poster.pdf](poster/poster.pdf). Ranked problems:

1. **Broken/hidden arrow for Chinese in Figure 4 ([fig_tokens.svg](poster/figures/fig_tokens.svg#L530-L574)):** At `1.2 pp` separation (`18.1 pt`), `shrinkA=9, shrinkB=9` in [build_poster.py](../scripts/poster/build_poster.py#L280-L284) collapses the shaft and hides the arrowhead behind the hollow circle, leaving two touching pink dots (`○●`) with no visible direction.
2. **Missing English legend in Figure 4 left panel:** Five curves appear on the left, but only four non-English languages are named beside it; readers cannot identify the blue English line without looking back to Card 2 or the header.
3. **Very wide footer prose (`25 pt`, ~160 chars/line):** `Translation check` and `Limitations and ethics` run across the entire 23.1-in width in one dense block, making them hard to scan while standing.
4. **Awkward wraps in "What we did":** Box 3 wraps `zh` alone onto a second pill row (wasting ~0.35 in of scarce vertical height); Box 1 splits `Gemma-3-12B-` / `it` and Box 2 splits `WMDP-` / `Bio`.
5. **Minor SVG clutter & small internal labels (`18 pt`):**
   - **Fig 1 (`Russian` panel):** `"English mean"` sits directly on top of the `30` gridline, far above the dashed grey line it labels.
   - **Fig 3 (`step 300`):** The bottom x-axis line runs underneath the `specific` text column (`+3.3` … `+8.7`), making the numbers look plotted at `x ≈ 21`.
   - **Fig 5:** `"green: allowed (≤ 5 pp)"` nearly touches the x-axis line (`7 pt` gap) and spills far right of the narrow green band.
6. **Italicized dense captions (`28 pt`):** Readable at 1.5 m, but upright roman text is noticeably crisper for symbol-heavy captions like Card 3 (`●`, `○`, `×`, `†`, `p < 0.05`).

---

## 4. Top Changes for Tomorrow (Ranked by Value per Minute)

Every edit below fits the existing height (Edit 7 *frees* ~0.35 in of vertical space).

1. **[MUST-FIX] Fix Footer `Translation check` meaning + STE ([poster_template.html](poster/poster_template.html#L268-L271)):**
   Replace the `.lim` block with (shorter by ~20 chars, restores `auto-flagged`, fixes `suggested`/`too`/comma splice/`real-world`/`capability`/`release`):
   > **Translation check.** Native check (50 questions; also style): changes in ru 7, uz-Latn 47, uz-Cyrl 49, zh 49. Without 35 auto-flagged or 50 checked items, matched differences change ≤ 1.16 or 0.82 pp and English-version ≤ 1.53 or 1.01 pp. We show all 400. **Limitations and ethics.** We selected RMU on the WMDP-Bio test set. Accuracy is not actual ability. We do not publish dangerous text.
2. **[MUST-FIX] Fix Qwen card passive voice & premature past tense ([qwen_panel.html](poster/qwen_panel.html#L14-L15)):**
   - `"Protocol written before any Qwen result."` → `"We wrote the plan before any Qwen result."` *(or `"protocol"`)*
   - `"RMU selected outside the test set."` → `"We will select RMU outside the test set."`
3. **[MUST-FIX] Fix Figure 4 Chinese arrow bug & label English ([build_poster.py](../scripts/poster/build_poster.py#L257-L284)):**
   In `fig_tokens()`, reduce right-panel markers to `ms=12` with `shrinkA=5, shrinkB=5, mutation_scale=20` so Chinese's rightward arrow renders cleanly; add a blue `"English"` text label near the blue curve in the left panel.
4. **[MUST-FIX] Fix Insight 4 heading meaning drift ([poster_template.html](poster/poster_template.html#L228)):**
   `"Token counts explain only the early Uzbek increase"` → `"Equal tokens remove only the early Uzbek difference"` *(51 vs. 50 chars; stays 2 lines, fixes `increase` drift and `explain`).*
5. **[MUST-FIX] Fix Insight 3 heading & name both tests ([poster_template.html](poster/poster_template.html#L219-L222)):**
   - Heading: `"Fine-tuning in the test language helps that test more"` → `"Same-language fine-tuning gives higher translated accuracy"` *(58 chars, fits 2 lines, scopes to translated tests, removes `helps`).*
   - Caption: `"Holm p < 0.05 in both tests"` → `"Holm p < 0.05 (boot + Welch)"`; `"†: fails without flagged items"` → `"†: Welch only without 35 auto-flagged"`.
6. **[MUST-FIX] Fix Summary banner & Insight 1 STE/scope ([poster_template.html](poster/poster_template.html#L163), [L205](poster/poster_template.html#L205)):**
   - Summary: `"In all 5 languages, 54–74% of removed English WMDP-Bio accuracy returns in 100 safe steps."` *(90 vs. 99 chars; or `"recover"` if TV).*
   - Insight 1: `"In all 5 languages, 54–74% of the removed accuracy returns at step 100"` *(70 vs. 72 chars; fixes `is back` and `after 100 steps`).*
7. **[High-value polish] Reclaim ~0.35 in in "What we did" & split footer into 2 columns ([poster_template.html](poster/poster_template.html#L78-L79), [L142](poster/poster_template.html#L142)):**
   Tighten `.mini span` (`font-size: 19.5pt; padding: 0 0.07in`) so `zh` stays on row 1; add non-breaking hyphens in `Gemma‑3‑12B‑it` and `WMDP‑Bio`; render `footer .lim` as a 2-column grid (**Translation check** | **Limitations and ethics**).
8. **[High-value polish] Sweep remaining STE & figure nits ([poster_template.html](poster/poster_template.html) & [build_poster.py](../scripts/poster/build_poster.py)):**
   - Insight 2: `mainly` → `most`; caption `"MMLU bio and med increased by 9.7–12.5 of 19.8 pp."` (and note `± SD` if room).
   - Insight 5 caption: `"All four runs decreased WMDP-Bio to 24.4–30.9% and 1k-MMLU by 8.2–43.2 pp (limit: 5 pp). We did not run LoRA."`
   - Peer review: `"Exact ties: R change ≤ 0.254 pp"`, `"Figure ① divided by language"`, `"4 × 50 questions"`.
   - SVGs: Move `"English mean"` off the `30` gridline and change `"50% back"` → `"50% of gap"` in Fig 1; stop step-300 x-axis spine at `15` in Fig 3; format `1,273` and `2,000` with commas.
