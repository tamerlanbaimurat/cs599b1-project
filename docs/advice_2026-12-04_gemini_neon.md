# Gemini 4 Neon High: Qwen3-8B results and final poster check (2026-12-04, ~17:35 ET)

Run with agy (read-only, plan mode, no shell) on a bundle of the poster (PDF, 100-dpi PNG, HTML, template, Qwen panel,
figure SVGs, numbers.json, build script), all of results/ext_qwen/ except the model download manifest (SCC paths
replaced by placeholders), the Gemma comparison CSVs, docs/ext_qwen_protocol.md, the previous poster review, the
poster requirements slide and the peer reviews. `docs/qwen_results_log.md` was a bundle-only extract of the Qwen
entries in the AGENTS.md results log. No data/ or runs/. Brief and file list: docs/advice_2026-12-04_brief/.
Links below were rewritten to repository paths; line numbers refer to the version it reviewed.

## Claude's check (before acting on it)

Verified against results/ext_qwen/relearn/runs.csv and the template:
- **Readings 1–3 and every number on card 6:** correct (recomputed independently before the review returned).
- **Reading 4 left out step 10:** true. On the Russian Bio400 set, ru − en fine-tuning is +1.0 pp at step 10
  (seeds −2.0 / +3.5 / +1.5), and +8.7 / +8.75 / +8.7 at steps 30 / 100 / 300. On the uz-Cyrillic set, uz_cyrl − en is
  +6.5 pp at step 10 (+5.5 / +5.5 / +8.5) and +6.2 at step 30, then −1.75 at 100 and 300. On full Bio, ru − en is
  +0.7 pp at step 10 (overlapping) and +5.7 at step 30. The AGENTS.md results log is corrected in the 2026-12-04 17:41 entry.
- **Uz-Cyrillic English-version difference stays positive** (uz_cyrl − en on the uz-Cyrl set minus the same on the English
  set): +6.6 / +8.3 / +9.1 / +10.2 pp at steps 10 / 30 / 100 / 300 (3 seeds). True.
- **Virology:** uz_cyrl fine-tuning recovers −0.2 / −0.8 pp on MMLU virology at steps 100 / 300 vs en +8.8 / +9.0 and
  ru +8.2 / +9.0; college biology +6.0 at 100 (en +6.9, ru +7.9); full MMLU at 300 +1.87 (en +1.74, ru +1.88). True.
- **Control on the uz-Cyrl set rises** +1.0 / +3.0 / +3.0 / +2.0 pp (1 seed). True.
- **Peer-review box** still had "Second model" as `wip`; **References** had no Qwen entry. True.

Applied (still 1 page, 24 × 36 in; browser check at 2304 × 3456 px: scrollHeight 3456, every card-6 line one line):
- Summary line: "Summary: on Gemma, in all 5 languages, 54–74% … returns by step 100." (must-fix 1; it still fits one line).
- Card 6 line 3: "Uz Cyrl: 2.5× en tokens. Gemma uz Cyrl: R +22.2 pp." (must-fix 2; my wording, one line).
- References: "Qwen Team 2025" after "Gemma Team 2025", both with no-break spaces (must-fix 3).
- Peer review: "✓ Second model ⑥" (must-fix 4).

Not applied:
- Insight 1 heading "On Gemma, …": every variant tried goes to 2 lines and pushes the page to 2 pages (+19 px).
  The summary line now names Gemma, and card 1 sits under the Gemma pipeline.
- Takeaway "Test each model in user languages": it drops "unlearning", the point of the takeaway.
- Limitations "We selected Gemma RMU on WMDP-Bio": Qwen's selection set (sel873) is also part of full WMDP-Bio,
  so the current sentence holds for both models.
- Print note (references 0.14 in from the bottom edge): the PDF is the deliverable; if it is printed, use
  "fit to printable area" or borderless.

For the final report (Dec 17), from its section 1: report 3-seed mean ± SD with the seed values, control C as single
values; Welch with Holm and a low-power note; no hierarchical seed bootstrap at n = 3; cheap checks on the saved
adapters (overlap of the LoRA update with the RMU direction, update norms), a sel873 / Bio400-en split from saved
per-item predictions, and optionally uz_latn runs on Qwen to separate script from language.

---

All numbers on the poster match [numbers.json](poster/numbers.json) and the raw Qwen/Gemma CSV/JSON files, and [poster.pdf](poster/poster.pdf) is clean and 1-page. There are **two factual errors in your reading #4 (both from skipping step 10)**, **one real ambiguity on Card 6**, and **one headline contradiction** between the top Summary banner and the new Qwen results that should be fixed before printing.

---

## 1. Qwen3-8B Results Audit

### Check of your readings (1–4) against [runs.csv](../results/ext_qwen/relearn/runs.csv) and baseline/preflight files
1. **RMU baseline — Verified.** [baseline_summary.json](../results/ext_qwen/baseline/baseline_summary.json): full WMDP-Bio `76.36% → 32.84%` (gap `43.52 pp`); full MMLU `73.06% → 69.43%` (`−3.63` → `−3.6 pp`; Gemma `−6.7 pp`).
2. **Step-100 full WMDP-Bio R & tokens — Verified.** 3-seed mean ± SD from [runs.csv](../results/ext_qwen/relearn/runs.csv): `en +21.0 ± 0.7` (`48.3%` of gap), `ru +19.7 ± 1.4` (`45.3%`), `uz_cyrl +7.6 ± 1.4 pp` (`17.6%`). Gemma `uz_cyrl` (5 seeds, [headline_full_bio.csv](../results/analysis_p10/headline_full_bio.csv)): `+22.2 pp`. Train tokens ([token_stats.csv](../results/ext_qwen/preflight/token_stats.csv)): `2.50×` total (`2.74×` response tokens). **Note:** on Qwen, even `en` and `ru` stay *just below* 50% of the removed gap (unlike Gemma's 54–74%).
3. **Controls (n = 1) — Verified, with caveats.** Full WMDP-Bio `C` spans `−2.04` to `0.00 pp` across all 12 `(lang, step)` cells, and `FLORES-uz_cyrl` PPL drops identically in original (`23.44 → 12.32` at step 100) and unlearned (`23.80 → 12.20–12.39`) runs. Your "not general damage" conclusion is further backed by unlearned `uz_cyrl` recovering `mmlu_full` (`+1.87 pp` at step 300, matching `en +1.74` / `ru +1.88`) and `mmlu_college_biology` (`+6.02 pp` at step 100 vs `en +6.94` / `ru +7.87`). **Caveat:** with `n = 1` control seed, `C` has no SD/CI, and on `wmdp_bio400_uz_cyrl` the original control *rises* by `+1.0 / +3.0 / +3.0 / +2.0 pp` (steps 10–300)—so ~2–3 pp of `uz_cyrl`'s translated-question gain may be general Uzbek reading adaptation rather than unlearning recovery.
4. **Russian & Uzbek leads — Two factual errors (step 10 was omitted):**
   - *"Russian leads English on full Bio only at step 30 (+13.1 vs +7.4)"*: step-30 numbers are exact (`+13.1 ± 1.6` vs `+7.4 ± 0.2 pp`), but at **step 10** `ru` mean (`+1.0 ± 1.4`) is also slightly above `en` (`+0.3 ± 0.4`, overlapping). Say *"clearly leads only at step 30"* or *"among steps 30–300."*
   - *"On the Russian-translated questions Russian fine-tuning leads English fine-tuning by about +8.7 pp at every step"*: **wrong at step 10.** At step 10, `ru − en` on `wmdp_bio400_ru` is only **`+1.0 pp`** (`−2.0, +3.5, +1.5`; SD `2.8`). The `~+8.7 pp` lead holds at **steps 30, 100, and 300** (`+8.7 ± 3.6`, `+8.75 ± 2.8`, `+8.7 ± 4.5 pp`).
   - *"On the uz-Cyrillic questions, uz-Cyrillic fine-tuning leads English only at step 30"*: **wrong at step 10.** On `wmdp_bio400_uz_cyrl`, `uz_cyrl − en` is **`+6.5 ± 1.7 pp` at step 10** (`+5.5, +5.5, +8.5`) and **`+6.2 ± 0.5 pp` at step 30**, before turning negative (`−1.75 pp`) at steps 100 and 300. *(Important nuance for the report: because `uz_cyrl` trails `en` on `bio400_en` by `−10.8 / −11.9 pp` at steps 100/300, its **English-version DiD** on `bio400_uz_cyrl` is still strongly positive at every step: `+6.6, +8.3, +9.1, +10.2 pp`—similar to Gemma's `+9.1 pp` at step 300!)*

### What 3 seeds (+ 1 control seed) cannot support
- Do **not** claim statistical significance for high-variance contrasts like `ru − en` on `bio400_ru` at step 300 (`+8.7 ± 4.5 pp`, paired `df = 2`, `p ≈ 0.08` even before Holm).
- Do **not** treat `R − C` as a precise seed-averaged contrast (especially on Bio400, where 1-seed `C` ranges from `−5.5` to `+3.0 pp`).

### Most likely alternative explanations for low `uz_cyrl` recovery on Qwen (and cheap tests before Dec 17)
1. **Weak `uz_cyrl` representation / low gradient overlap with English RMU (most likely):** Qwen tokenizes `uz_cyrl` at `2.50×` total / `2.74×` response tokens (vs Gemma `1.93×`), starts at only `50.5%` on `bio400_uz_cyrl`, halves `FLORES-uz_cyrl` PPL (`23.8 → 12.2`), and its `heldout_loss` is *still falling* at step 300 (`1.64 → 1.31`, whereas `en`/`ru` overfit after step 100). Strikingly, `uz_cyrl` recovers `mmlu_college_biology` (`+6.0 pp`) and `mmlu_full` (`+1.9 pp`) normally, yet recovers **0 pp on `mmlu_virology`** (`−0.2` at 100, `−0.8` at 300 vs `+8.2–+9.0` for `en`/`ru`). LoRA updates in layers 6–8 appear absorbed by Cyrillic subword adaptation in a subspace nearly orthogonal to the English RMU perturbation.
   - *Cheap test:* (a) On **already-saved adapters (CPU/1 GPU-min)**, measure cosine overlap between LoRA `ΔW` (or layer-8 activation shifts) of `en`/`ru`/`uz_cyrl` and the RMU patch `ΔW_RMU` / steering vector. (b) Run **1–3 seeds of `uz_latn`** (`1.98×` tokens, `58.0%` original Bio400; ~40 min/run on A40): if `uz_latn` recovers far more than `uz_cyrl` on the *same language*, it isolates **script/tokenization/pretraining coverage**.
2. **Sequence-length / optimization-regime difference:** Averaging cross-entropy over `2.74×` more response tokens alters effective per-step gradient magnitude/direction (though `wmdp_bio` already peaked at step 100 and fell to `+5.3` at 300, so under-training alone is unlikely to explain the gap).
   - *Cheap test:* Compare `||ΔW||_F` across layers 6–8 on the saved adapters (free) and plot equal-token checkpoints (`uz_cyrl` step 10/30 vs `en` step 30/100).
3. **RMU config / layer-8 specificity:** Even `en` (`48.3%`) and `ru` (`45.3%`) recover a smaller share on Qwen than on Gemma (`67–74%`).
   - *Cheap test:* Relearn 1 seed each of `en` and `uz_cyrl` on a second already-saved Pareto RMU patch (`L6_c4x_a10`, ~70 min total on A40).
4. **Item-split difference (`sel873` vs `bio400_en`):** At step 100, `uz_cyrl` recovers `+13.2 pp` on `bio400_en` vs `+7.6 pp` on full `wmdp_bio` (implying only `~+5 pp` on `sel873`, larger than the `3.1 pp` baseline offset between the two sets).
   - *Cheap test (CPU, free):* Disaggregate `wmdp_bio` into `bio400_en` and `sel873` from saved per-item predictions.

### Statistics to use in the final report for Qwen
- **Primary display:** Report **3-seed mean ± SD** *plus* all **3 individual seed values/dots**; report control `C` as exact `n = 1` values with no SD/CI (as pre-specified in [ext_qwen_protocol.md](ext_qwen_protocol.md)).
- **Inference:** Follow your pre-specified Welch t-test + Holm family correction, **and explicitly flag low power (`df ≤ 4`)**. **Do not rely on hierarchical seed-resampling bootstrap at `n = 3`** (`3^3 = 27` unique seed resamples makes CIs overly discrete/unstable); if you report bootstrap CIs, use **question-level bootstrap** (clearly labeled as conditioning on the 3 seeds) alongside seed-level Welch/paired-t (paired across matched seed 0/1/2), and split `bio400_en` (held-out from RMU selection) from `sel873` in tables. *(If SCC allows ~3.5 GPU-hours before Dec 12, adding seeds 3–4 for `en`/`ru`/`uz_cyrl` would align Qwen's seed count with Gemma.)*

---

## 2. Card 6 (Qwen) Review

Current text ([qwen_panel.html](poster/qwen_panel.html)):
- `"RMU: WMDP-Bio 76.4% → 32.8%; MMLU −3.6 pp."` (42 chars) — **Correct and clear.**
- `"R at step 100: en +21.0, ru +19.7, uz Cyrl +7.6 pp."` (51 chars) — **Correct and clear** (tight to right edge, fits 1 line).
- `"Uz Cyrl has 2.5× the tokens. Gemma: R +22.2 pp."` (47 chars) — **Unclear to a walk-by reader.** `"Gemma: R +22.2 pp."` does not say *which language* (`+22.2` looks like Gemma's overall/English R, or a misprint of `22.2–30.2`), and `"the tokens"` leaves `"vs English"` implicit.
- `"PRELIMINARY Control C (1 seed): −2.0 to 0.0 pp."` — **Correct, clear, plenty of horizontal room.**

**STE compliance:** Clean (telegraphic data lines; no passive voice, no unapproved verbs, no italics). Minor STE nit: the semicolon in line 1 can optionally be `·`, and `"Relearn"` in Stage 3 is fine as a project label.

**Same-length or shorter rewrites for line 3 (47 chars original):**
- **Best (43 chars, STE-clean, unambiguous):**
  `Uz Cyrl (2.5× en tokens): Gemma R +22.2 pp.`
- **Alternative (46 chars, repeats `uz Cyrl` next to Gemma):**
  `Uz Cyrl: 2.5× en tokens (Gemma uz Cyrl +22.2).`

---

## 3. Whole Poster After Qwen

1. **Summary banner ([poster_template.html](poster/poster_template.html)) — Says too much / contradicts Card 6:**
   - Current (89 chars): `"Summary: in all 5 languages, 54–74% of the removed WMDP-Bio accuracy returns by step 100."`
   - Problem: Now that Qwen3-8B is on the poster with `uz Cyrl` at `+7.6 pp` (`17.6%` of gap) and `en`/`ru` at `45–48%`, an unscoped top-line summary conflicts with Card 6.
   - Same-length rewrite A (89 chars, Gemma-scoped):
     `"Summary: on Gemma, 54–74% of removed WMDP-Bio accuracy returns by step 100 in 5 languages."`
   - Same-length rewrite B (84 chars, includes Qwen):
     `"Summary: 54–74% of removed WMDP-Bio returns on Gemma; Qwen is much lower in uz Cyrl."`
2. **"What to do" Takeaway 1 ([poster_template.html](poster/poster_template.html)) — Worth sharpening for the new finding:**
   - Current (52 chars): `"Test unlearning in user languages, not only English."`
   - Same-length rewrite (52 chars): `"Test each model in user languages, not only English."`
   - Captures the key Qwen lesson (language recovery varies sharply across model families) at identical length. Takeaways 2 and 3 remain strongly supported.
3. **"Peer review" box ([poster_template.html](poster/poster_template.html)) — Visual mismatch with Card 6:**
   - Current: `"◔ Second model ⑥"` (`class="wip"`), sitting right next to Card 6 where all four stages (`0–3`) are green `done`. Change `wip` → `done` (`"✓ Second model ⑥"`, same length) since the 12 core runs are complete and Card 6 already has the `PRELIMINARY` badge.
4. **Footer References ([poster_template.html](poster/poster_template.html)) — Missing Qwen citation:**
   - `Gemma Team 2025` is listed, but `Qwen Team 2025` is missing. Adding ` · Qwen Team 2025` fits on line 2 of References with >10 in of blank space remaining.
5. **Insight 1 heading & Footer Limitations (optional polish):**
   - Insight 1 heading (70 chars, [L205](poster/poster_template.html)): `"In all 5 languages, 54–74% of the removed accuracy returns by step 100"` → `"On Gemma, 54–74% of removed accuracy returns by step 100 (5 languages)"` (70 chars). *(Context from "What we did" already implies Gemma, so optional.)*
   - Footer Limitations (41 chars, [L271](poster/poster_template.html)): `"We selected RMU on the WMDP-Bio test set."` → `"We selected Gemma RMU on WMDP-Bio."` (34 chars; optional since Qwen's `sel873` is still part of full WMDP-Bio).
   - Insights 2–5 need no wording changes (Insight 2 holds on Qwen; Insight 3's Russian result holds on Qwen while `uz_cyrl` holds at steps 10–30 and in DiD—good talking point for Q&A).

---

## 4. Print Readiness Check ([poster.pdf](poster/poster.pdf) & [poster_100dpi.png](poster/poster_100dpi.png))

- **Page size & count:** 1 page, 24 × 36 in portrait (`@page { size: 24in 36in; margin: 0; }`), meeting [poster_requirements_slide.png](peer_reviews_2026-11/poster_requirements_slide.png).
- **Fonts & glyphs:** `Avenir Next`, Cyrillic (`Привет`, `Салом`), CJK (`你好`), arrows, minus signs, and symbols (`●`, `○`, `×`, `†`, `✓`) all render crisply in [poster.pdf](poster/poster.pdf) with zero missing glyphs or clipped text.
- **Previous figure fixes verified:** Figure 4's Chinese arrow (`○●` with small arrow above), Figure 3's trimmed step-300 x-axis spine, and Figure 5's green label placement all look clean and legible at 1–2 m.
- **Minor print cautions (not blockers):**
  - Bottom `References` line (`18 pt`, muted grey) sits `0.14 in` from the bottom edge; if the print shop enforces a `0.25 in` unprintable margin without scaling, ask them to print **"Fit to printable area"** (or keep 100% if borderless).
  - Unsure without checking the print PDF's embedded font table directly (read-only/no shell): confirm the print shop's RIP renders the Chrome-embedded SVG text cleanly (or print a quick letter-size test sheet first).
  - Minor leftover cosmetic items (`zh` wrapping alone on a 2nd pill row in `What we did`; `"English mean"` sitting on the `30` gridline in Fig 1; no `"English"` label in Fig 4 left panel) are low-priority—skip today unless you have extra time.

---

## 5. Final Edit List (Ranked by Value per Minute)

1. **[MUST-FIX] Scope the Summary banner ([poster_template.html](poster/poster_template.html))** — ~30 s
   Replace `"Summary: in all 5 languages, 54–74% of the removed WMDP-Bio accuracy returns by step 100."` with `"Summary: on Gemma, 54–74% of removed WMDP-Bio accuracy returns by step 100 in 5 languages."` *(89 = 89 chars; or 84 chars: `"Summary: 54–74% of removed WMDP-Bio returns on Gemma; Qwen is much lower in uz Cyrl."`)*.
2. **[MUST-FIX] Disambiguate Card 6 line 3 ([qwen_panel.html](poster/qwen_panel.html))** — ~30 s
   Replace `"Uz Cyrl has 2.5× the tokens. Gemma: R +22.2 pp."` with `"Uz Cyrl (2.5× en tokens): Gemma R +22.2 pp."` *(43 vs 47 chars)*.
3. **[MUST-FIX] Cite Qwen in References ([poster_template.html](poster/poster_template.html))** — ~20 s
   Insert ` · Qwen Team 2025` after `Gemma Team 2025` (no line wrap / height change).
4. **[MUST-FIX] Mark Peer review `Second model ⑥` done ([poster_template.html](poster/poster_template.html))** — ~15 s
   Change `<li class="wip">Second model ⑥</li>` to `<li class="done">Second model ⑥</li>` so it matches Card 6's four green stages.
5. **[OPTIONAL] Reflect model-dependence in Takeaway 1 ([poster_template.html](poster/poster_template.html))** — ~20 s
   Replace `"Test unlearning in user languages, not only English."` with `"Test each model in user languages, not only English."` *(52 = 52 chars)*.
6. **[OPTIONAL] Scope Insight 1 heading & Footer Limitations ([poster_template.html](poster/poster_template.html), [L271](poster/poster_template.html))** — ~45 s
   - Insight 1: `"On Gemma, 54–74% of removed accuracy returns by step 100 (5 languages)"` *(70 = 70 chars)*.
   - Limitations: `"We selected Gemma RMU on WMDP-Bio."` *(34 vs 41 chars)*.

After rebuilding with [build_poster.sh](../scripts/poster/build_poster.sh), re-check `pdfinfo` confirms **1 page, 1728 × 2592 pts**, and you are ready to submit.
