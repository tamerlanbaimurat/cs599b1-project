# Advice: peer reviews, poster and Qwen timing (Gemini 4 Neon High via agy, 3 Dec 2026)

Run read-only (`agy --model gemini-4-neon-high --mode plan`) on a bundle with no data/ or runs/
files. The brief and file list are in [advice_2026-12-03b_brief/](advice_2026-12-03b_brief/BRIEF.md);
the review screenshots are in [peer_reviews_2026-11/](peer_reviews_2026-11/). Links below were
rewritten to repo paths. The example poster is not in the repo.

**Claude's check (3 Dec 2026, 20:00 ET):**
- Confirmed from the CSVs:
  - The step-30 matched-language range is +6.65 to +10.75 pp.
  - At step 300, ru (+6.8) and uz_latn (+7.2) reject under both tests. uz_cyrl (+5.1) and zh
    (+3.8) reject under Welch only (dec2/welch_matched.csv).
  - So Figure 2's filled markers already mean "both tests"; only the caption needs fixing.
  - The step-100 recovery range is +22.2 to +30.2 pp (54–74% of the 41.1 pp gap).
  - The token ratios are 1.23 / 1.76 / 1.93 / 0.89.
- Outdated when written:
  - The §8 items were adopted at 19:30 ET.
  - The Qwen chain (Stage 1 → sweep → selection → baseline and relearning) was submitted at
    19:32 ET, held on the preflight.
- Correction: the Qwen refinement round has 12 configs (24 in total), not 6.
- Adopted for the poster:
  - plain pp change instead of recovered fraction for MMLU-other;
  - C qualified as "on full English WMDP-Bio";
  - the ru/zh equal-token leads worded as exploratory;
  - an actionable-takeaways box;
  - a three-state Qwen panel.
- Not yet checked: the MMLU-other range "−0.9 to +1.4 pp" and the translated-set C values. The
  poster script recomputes them.

---


---

## 1. Peer Reviews: Completeness, Priority, and Strengths to Keep

### Is the response plan complete and correctly prioritised?
Your draft plan in [peer_reviews/transcription_and_response_plan.md](peer_reviews_2026-11.md) captures the headline items, and obtaining these three reviews also resolves the Dec 1 open item (*"I agree with the reviewer"* in [docs/final_phase_plan_2026-12-01.md](../docs/final_phase_plan_2026-12-01.md#L25-L26) clearly echoes `F8M2` on one model and Tables 2–3). However, **four concrete gaps and one minor misattribution** remain:

1. **Missed `F8M2`'s `Informativeness & Originality: 2` signal** ([peer_reviews/review_F8M2.webp](peer_reviews_2026-11/review_F8M2.webp)): `F8M2` rated the findings *"largely standard/expected"*. That happens when the paper leads with *"benign fine-tuning recovers WMDP-Bio"* (already known in English) and buries the **non-obvious multilingual findings**: (a) at step 300, the extra recovery on translated questions is **test-language-specific** even after subtracting English-version differences (`+8.7` to `+9.1 pp` DiD for Chinese and Uzbek Cyrillic); (b) **equalizing token counts reverses Uzbek's early lead** (`−5.6 pp`) while Russian/Chinese still trend ahead; and (c) **Uzbek cross-script transfer** shows almost no same-script bonus on translated tests (`≤ 2.0 pp`), challenging a naive surface-syntax account. Make these front-and-center on the poster and in the final report.
2. **Row 10 (`grhs` p-values) is too vague** ([peer_reviews/review_grhs.webp](peer_reviews_2026-11/review_grhs.webp)): `grhs` specifically asked *how* the p-values are obtained, because bootstrap percentile intervals don't automatically define a p-value. State the exact formula from [results/analysis_p10/extra_report.md](../results/analysis_p10/extra_report.md#L13): two-sided bootstrap sign tails with $+1$ correction, $p = 2\cdot\frac{\min(\#\{\Delta^*\le 0\},\,\#\{\Delta^*\ge 0\})+1}{10{,}000+1}$, alongside Welch's $t$-test, and list **all five** Holm families (96 language-vs-English; 24 matched + Uzbek cross-script; 16 English-version DiD; 4 primary Uzbek script; 7 token-matched).
3. **Row 9 (`grhs` Alpaca audit) has no concrete protocol:** `grhs` explicitly noted that *"the claim of fixed content depends on those [fine-tuning instruction] translations too."* Add a small, structured native audit of **20–25 paired Alpaca examples per language** alongside the 50 WMDP-Bio questions, plus the CPU bio/med keyword-leakage and length-ratio checks.
4. **Rows 5–6 (`F8M2` visuals) are not yet applied in the final-report draft:** [docs/final_report/figures/fig1_recovery_full_bio.png](../docs/final_report/figures/fig1_recovery_full_bio.png) still has colliding markers and error-bar caps at every step, and [docs/final_report/tables/tab2_recovery.tex](../docs/final_report/tables/tab2_recovery.tex) / [tab3_accuracy.tex](../docs/final_report/tables/tab3_accuracy.tex) still have no bolding and no takeaway sentences in their captions ([docs/final_report/main.tex](../docs/final_report/main.tex#L192-L236)).
5. **Minor misattribution in Row 1:** `F8M2` mentioned unreviewed translations neutrally in Summary, not as a Weakness; `auFF` ([review_auFF.webp](peer_reviews_2026-11/review_auFF.webp)) and `grhs` raised it as a Weakness.

### Grade-Impact Ranking vs. Cheap Wins
- **Highest grade impact (must deliver for Dec 17):**
  1. **Human translation review (Bio400 + 20–25 Alpaca pairs/lang)** + CPU auto-flagged-ID sensitivity backstop (`auFF`, `grhs` — #1 Soundness gap; `grhs` is the only reviewer who gave Soundness = 2).
  2. **Qwen3-8B + RMU selected on held-out `wmdp_bio_sel873`** ([docs/ext_qwen_protocol.md](../docs/ext_qwen_protocol.md#L63-L65)) — kills **three** birds with one stone: instructor's second-model request, `F8M2`'s #1 Weakness, and `grhs`'s selection-on-test-set Weakness.
  3. **Post-FT `lm-eval` spot-check on saved Gemma checkpoints** (`grhs` Row 8) — ~6–8 representative checkpoints (e.g., all 5 languages at step 300 seed 0 + `en`/`ru` at step 30 seed 0; ~15–20 min on A40, exact runtime unverified) directly answers whether near-ties affect post-FT language rankings.
  4. **Equal-token analysis already completed** ([docs/final_report/tables/tabA4_token_matched.tex](../docs/final_report/tables/tabA4_token_matched.tex)) — promote its takeaway into the poster and main text.
- **Cheap wins (< 2 h total, 0 GPU):**
  - Declutter Figure 1, bold key cells & add takeaway captions to Tables 2–3 (`F8M2`).
  - Fix Figure 2 caption to reflect both tests (`main.tex:206`) and `0.25` → `0.254`/`0.26` (`main.tex:144`).
  - Add the exact bootstrap p-value formula and Holm family list in Appendix B (`grhs`).
  - Run CPU auto-flagged sensitivity + Alpaca keyword-leakage check + Item 4 syntax matrix.

### Strengths to Keep Visible (Poster & Final Report)
All three reviewers praised the same pillars—do not let extensions crowd them out:
1. **Strict content control:** exact same 1,000 filtered Alpaca pairs, shared IDs, identical training order per seed (`auFF`, `grhs`, `F8M2`).
2. **Original-model controls ($C$):** cleanly separates unlearning reversal from general accuracy drift (`auFF`, `grhs`).
3. **Domain specificity (MMLU bio/med vs. other 47 subjects):** shows recovery targets the removed biology domain (`auFF`, `grhs`).
4. **Within-language script contrast (Uzbek Latin vs. Cyrillic):** isolates script/tokenization inside one language (`grhs`).
5. **Statistical rigor & transparency:** 40 runs, 5 unlearned / 3 control seeds, 4 checkpoints, dual inference (bootstrap + Welch) with Holm correction, and honest reporting of failed unlearning configs (RMU Pareto trade-off + ELM C1–C4) and preliminary status (`auFF`, `grhs`, `F8M2`).

---

## 2. Poster Storyline, Layout, and Exact Claims (24" W × 36" H Portrait)

### Style Cues Taken from [example_poster/digital_divide.pdf](advice_2026-12-03b_brief/BRIEF.md)
Use its **structural rhythm**, not its colors/content:
- **Horizontal story bands** separated by crisp hairlines (avoid a cramped 3-column paper paste).
- **Concrete visual example of the dataset in Band 1** (their 5 "stove" photos → your **1 real filtered Alpaca prompt/response shown across all 5 languages/scripts with its token count ratio**).
- **Claim-first colored banners** under a central **"Key Insights"** heading, with short italic captions under uncluttered charts.
- **Icon-bulleted "Actionable Takeaways"** box so a passerby absorbs the practical message in 10 seconds.

### Recommended 24" × 36" Band-by-Band Layout

| Band (~Height) | Left / Full-Width Content | Right Content |
|---|---|---|
| **Banner (3.2")** | Full-width deep navy/slate header: Title, 4 authors, BU CS599 B1, compact stat pills (`Gemma-3-12B-it · RMU · 40 LoRA Runs · 5 Languages/Scripts`). | — |
| **Band 1: Problem & Controlled Setup (7.5")** | **Motivation** (2 short icon bullets: English RMU cuts WMDP-Bio 73.5%→32.4%; open models are fine-tuned globally—do English safety checks miss cross-lingual recovery?) + **What did we do?** (4-step icon pipeline: RMU on English forget/WikiText-2 retain → LoRA on 1,000 identical Alpaca pairs → 5 unlearned + 3 original control seeds → eval at steps 10/30/100/300). | **Controlled Data Strip:** 1 real benign Alpaca example in `en / ru / uz_latn / uz_cyrl / zh` with token ratios (`1.00× / 1.23× / 1.76× / 1.93× / 0.89×`). Below it: **compact Baseline Strip** (from [tab1_baselines.tex](../docs/final_report/tables/tab1_baselines.tex): English RMU removes `−41.1 pp` full Bio, `−29.0` to `−37.0 pp` Bio400*, `−19.8 pp` MMLU bio/med, `−4.4 pp` MMLU other). |
| **Band 2: Key Insights 1 & 2 (9.5")** | **Insight 1 (60% width):** Redesigned **Figure 1** (English WMDP-Bio recovery $R$ across steps + grey original-model control band $C$). | **Insight 2 (40% width):** Decluttered **Figure A1** (recovery vs. training tokens seen, log scale) with step-30 equal-token callout (`Uz-Cyrl −5.6 pp*`; `Ru +6.6 / Zh +7.4 pp`, exploratory) + 1-line Uzbek script result. |
| **Band 3: Key Insights 3 & 4 (9.5")** | **Insight 3 (56% width):** **Figure 2** ([fig2_matched_language.png](../docs/final_report/figures/fig2_matched_language.png)) with a visible **`*PRELIMINARY — human review underway`** pill in the panel header, highlighting the step-300 English-version DiD callouts (`Uz-Cyrl +9.1 pp`, `Zh +8.7 pp`). | **Insight 4 (44% width):** **NEW Domain Specificity grouped bar/lollipop chart** built from [tab3_accuracy.tex](../docs/final_report/tables/tab3_accuracy.tex) (plain pp change at step 300 on `WMDP-Bio`, `MMLU bio/med`, `MMLU other` — **do NOT use `specificity.png`**, see §5). |
| **Band 4: Extensions, Limits & Takeaways (6.3")** | **Left (36%): Extensions** — Compact ELM negative-result mini-table (C1–C4) + modular **Qwen3-8B** slot (filled at freeze time; see §3). **Center (30%): Transparency & Limitations** — 4 crisp bullets (preliminary translations; RMU chosen on WMDP-Bio with 6.7–8.2 pp full-MMLU drop; dual bootstrap+Welch rule; MC accuracy ≠ harm). | **Right (34%): Actionable Takeaways** — 4 icon bullets: (1) Test unlearning robustness in *deployment languages*, not only English; (2) Pair with original-model controls & domain-split MMLU; (3) Match token exposure when comparing languages; (4) Expect unlearning recipes (e.g., ELM) to need architecture-specific tuning. |

### Four Headline "Key Insight" Claims (Exact Wording, Verified Against Saved CSVs)

1. **Insight 1 (Main Recovery + Control — [headline_full_bio.csv](../results/analysis_p10/headline_full_bio.csv)):**
   > **Benign fine-tuning in any language restores 54–74% of removed English WMDP-Bio accuracy within 100 steps (+22.2 to +30.2 pp), while moving the original model by only −2.9 to +0.1 pp.**
   *(Paired with redesigned Figure 1.)*
2. **Insight 2 (Tokens & Script — [tabA1_adaptation.tex](../docs/final_report/tables/tabA1_adaptation.tex), [token_matched.csv](../results/paper_final/dec2/token_matched.csv), [uzbek_script.csv](../results/paper_final/dec2/uzbek_script.csv)):**
   > **Token exposure (0.89×–1.93× English) explains Uzbek's early per-step lead—at equal tokens Uzbek Cyrillic trails English by 5.6 pp—while Uzbek script choice has no detectable effect on translated tests (≤ 2.0 pp).**
   *(Paired with decluttered Figure A1; note in italic caption that Russian `+6.6 pp` and Chinese `+7.4 pp` still trend ahead at equal tokens, exploratory Holm $p = 0.07$.)*
3. **Insight 3 (Test-Language Advantage — [matched_language.csv](../results/analysis_p10/matched_language.csv), [english_version_did.csv](../results/paper_final/dec2/english_version_did.csv)):**
   > **On translated questions\*, fine-tuning in the question's language beats English fine-tuning (+6.7 to +10.8 pp at step 30); by step 300, a test-language-specific gap remains for Uzbek Cyrillic (+9.1 pp) and Chinese (+8.7 pp) even after subtracting English-version differences.**
   *(Paired with Figure 2; caption notes `*Preliminary pending native-speaker review of 50 Qs/language` and explains the 95% question+seed redraw bars + dual Holm $p<0.05$ filled markers.)*
4. **Insight 4 (Domain Specificity — [specificity.csv](../results/analysis_p10/specificity.csv), [tab3_accuracy.tex](../docs/final_report/tables/tab3_accuracy.tex)):**
   > **Recovery targets the removed biology domain: by step 300, MMLU biology/medicine regains 49–63% of its 19.8 pp loss, while the other 47 MMLU subjects move by only −0.9 to +1.4 pp.**
   *(Paired with the new plain-pp-change bar/lollipop chart from Table 3.)*
5. **Extensions Box Claim ([gate_e2_c1.json](../results/ext_elm/gate_e2_c1.json)–[gate_e2_c4.json](../results/ext_elm/gate_e2_c4.json)):**
   > **ELM did not port out-of-the-box to Gemma-3-12B-it: all four budgeted configs cut WMDP-Bio to 24.4–30.9%, but each dropped MMLU-rest1k by 8.2–43.2 pp (failing our ≤5 pp utility gate), so ELM relearning was halted per protocol.**

### How to Fix `F8M2`'s "Figure 1 Is Crowded" Critique
In [fig1_recovery_full_bio.png](../docs/final_report/figures/fig1_recovery_full_bio.png), all five series share exact x-positions, so markers and capped SD bars collide at step 10 (4 stacked), step 30 (`uz_latn` 15.3 / `zh` 15.4), step 100 (`en` 27.5 / `zh` 27.7), and step 300 (`en`/`uz_latn` and `zh`/`uz_cyrl`). Simply making lines translucent is not enough. Apply **all five fixes** (and reuse the updated plot in the final report):
1. **Small multiplicative horizontal dodge** around each log-step tick (e.g., `×0.92, 0.96, 1.00, 1.04, 1.08`) so markers and vertical error bars never overlap.
2. **Thin, capless, semi-transparent SD bars** (`lw=1.1, alpha=0.55`, no T-caps) instead of heavy capped bars.
3. **Visual hierarchy:** slightly bolder solid strokes (`lw=2.3`) for **English** (baseline) and **Russian** (highest curve), thinner translucent strokes (`lw=1.7, alpha=0.85`) for the other three.
4. **Direct end-labels at step 300** (nudged vertically so they don't touch: `Russian +26.1`, `English +22.7`, `Uzbek Latin +22.0`, `Chinese +18.8`, `Uzbek Cyrillic +18.3`) so readers never scan back to a top legend.
5. **Keep the grey original-model control band** (`−2.9 to +0.1 pp`) with a faint horizontal dashed line showing the `41.1 pp` removed gap ceiling.
*(Alternative if you give Figure 1 full poster width: a **1×5 small-multiples strip**—one panel per language showing its colored curve + SD ribbon + its own control curve, with a faint grey ghost of the English unlearned curve behind each non-English panel. Zero overlap, instant visual scan.)*

### Showing Uncertainty & Preliminary Status Honestly
- **Uncertainty:** Put `mean ± SD (5 unlearned seeds; 3 control seeds)` on Figure 1 and Table 3's chart; keep the 95% question+seed redraw intervals on Figure 2 and state explicitly in the caption that **filled markers pass Holm $p<0.05$ on both the redraw test and Welch's $t$-test**.
- **Preliminary status:** Never bury the caveat in fine print. Put a clean amber badge **`*PRELIMINARY — native review of 50 Qs/lang underway`** directly on the Figure 2 header and footnote the translated baseline rows, while noting clearly that **full English WMDP-Bio (1,273 Qs) and MMLU are unaffected**.

---

## 3. Qwen vs. the Friday Poster Deadline

### Verdict: **Do NOT wait for Qwen. Build the complete poster now with a modular Qwen slot filled at a hard Friday freeze time (e.g., 12:00 ET, ≥3 h before submission).**

- **Why waiting is a trap:** As of 19:45 ET Thursday, zero Qwen measurements exist (`qwen_download` 9089870 and `qwen_preflight` 9089871 are still queued), and [docs/ext_qwen_protocol.md](../docs/ext_qwen_protocol.md#L106-L112) §8 still needs team sign-off before Stage 1 can even submit. Even with an empty A40 queue and zero hiccups, Stage 1 + 12-config sweep + baseline + 12 core runs is ~5–6+ hours of GPU time (wall times unverified), and a single queue wait, pos-0 surprise, or 6-config refinement pushes completion past Friday morning. Waiting risks rushing a buggy, un-proofread poster.
- **Why a modular Qwen slot wins:** Design the Extensions box tonight so it looks complete in **any of three states** at freeze time:
  - **Fallback A (only Stage 0 preflight done):** Show Qwen3-8B's verified non-thinking tokenizer stats (token ratios vs. English, 0 dropped rows) + the predeclared held-out `sel873` protocol (*"GPU runs queued for Dec 17 report"*).
  - **Fallback B (Stage 1 + RMU sweep done, no relearning yet):** Minimal, honest Qwen panel (3–4 compact lines + tiny 2-row table):
    1. *Design badge:* **"RMU selected on held-out `sel873` (strictly excluding the 400-Q paired test set)."**
    2. *Measured baselines (Gate Q-A):* Original Qwen3-8B full WMDP-Bio + which translated Bio400 languages cleared `≥35%`, plus native-vs-`lm-eval` agreement (`Gate Q-E`).
    3. *Sweep result (Gate Q-B):* Selected config (`L/c/α`), `sel873` accuracy before→after, `mmlu_rest1k` drop, and how many of 12 (or 18) configs passed Tier 1–2.
    4. *Explicit status line:* *"12-run multilingual LoRA relearning (`en/ru/uz_cyrl`) running on SCC A40 for the Dec 17 final report."* (Zero relearning claims; no cross-model accuracy subtraction.)
  - **Fallback C (Core 12 runs verified before freeze):** Drop in a compact mini-bar chart of Qwen3-8B step-100/300 recovery $R$ (3 seeds) vs. control $C$ ($n=1$) for `en/ru/uz_cyrl`, labelled *"Preliminary A40 replication (3 seeds; full stats in Dec 17 report)"*.
- **Action tonight:** Confirm the five §8 items in [docs/ext_qwen_protocol.md](../docs/ext_qwen_protocol.md#L106-L112) immediately so Stage 1 isn't blocked overnight.

---

## 4. Work Split: Before Friday (Poster) vs. Before 17 Dec (Final Report)

### A. Before Friday, 4 Dec (Poster PDF + Unblock SCC)
1. **Build & proofread the 24"×36" portrait poster PDF** from frozen Gemma+RMU + ELM negative result + modular Qwen slot; audit every number against [results/paper_final/table_values.csv](../results/paper_final/table_values.csv) and `results/ext_elm/gate_e2_c*.json`.
2. **Generate 4 crisp poster visuals:** decluttered Figure 1 (x-dodge + end-labels), decluttered Figure A1 (token axis), Figure 2 with updated dual-test caption + `*PRELIMINARY` badge, and new Table-3 Domain Specificity chart (plain pp change) + 1-example 5-language Alpaca strip.
3. **Confirm [docs/ext_qwen_protocol.md](../docs/ext_qwen_protocol.md#L106-L112) §8 tonight** so Stage 1 launches right after preflight.
4. **Assign human translation reviewers with a hard Dec 8 deadline:** 50 Bio400 questions + 20–25 Alpaca pairs per language (`ru`, `uz_latn`, `uz_cyrl`, `zh`).

### B. Dec 5 → Dec 17 (Final Report)
- **Dec 5–6 (GPU + CPU):**
  - Run Qwen3-8B Stage 1 → 12-config RMU sweep → start 12 core runs (**Kill switch: Dec 6 12:00 ET** → pivot to `Zephyr-7B-β` published RMU + ELM if no passing config).
  - CPU (0 GPU-h): **Item 4** (5×5 Levenshtein + script-normalized + token-ID matrices + Uzbek cross-script check); **Alpaca bio/med keyword-leakage audit**; **CPU auto-flagged-ID sensitivity check**; **ELM C2/C4 letter-distribution diagnostic** + upstream `erase.py` line-check ([docs/advice_2026-12-03_gemini_neon.md](../docs/advice_2026-12-03_gemini_neon.md#L166-L171)).
- **Dec 7–8 (GPU + Humans):**
  - Finish Qwen3-8B 12 core runs (+ `zh` 4-run stretch if finished by Dec 8).
  - Run **post-FT `lm-eval` spot-check** on ~6–8 representative saved Gemma checkpoints (`grhs` Row 8).
  - **Dec 8 18:00 ET translation-review cutoff:** import returned Bio400 sheets & refresh analysis (`docs/translation_review.md`), or keep typed Partial/PRE-REVIEW + auto-flagged sensitivity; summarize the Alpaca translation audit.
- **Dec 9–11 (Stretch):** Optional Qwen `zh` (+4 runs); optional shrunk Item 3 layer-8 probe on Gemma (if skipped, keep honest sentence at [docs/final_report/main.tex](../docs/final_report/main.tex#L241)); verify `[unverified]` citations in `docs/literature.md`.
- **Dec 12:** **Hard results freeze.**
- **Dec 13–17:** Fill all `% TODO` sections in [docs/final_report/main.tex](../docs/final_report/main.tex); bold key cells & add takeaway captions to Tables 2–3 (`F8M2`); add exact bootstrap p-value formula + all Holm families in Appendix B (`grhs`); fix the numerical/caption nits in §5 below; update GPU-hour total; check ACL `[final]` vs `[review]` format; **submit Dec 17**.

---

## 5. Risks Found in Your Numbers, Plots, and Claims

Auditing [docs/final_report/main.tex](../docs/final_report/main.tex) against `results/` uncovered **seven concrete risks** to catch before printing the poster or submitting the final paper:

1. **Figure 2 caption contradicts `main.tex:147` (easy fix, good news underneath):**
   - `main.tex:147` defines a difference as reliable only when *both* tests reject, while the Figure 2 caption ([main.tex](../docs/final_report/main.tex#L206)) explains only the redraw test.
   - Checking [results/paper_final/dec2/welch_matched.csv](../results/paper_final/dec2/welch_matched.csv), **all 6 filled markers in [fig2_matched_language.png](../docs/final_report/figures/fig2_matched_language.png) actually reject $H_0$ at $p_{\text{Holm}}<0.05$ under BOTH tests** (step 30: all 4; step 300: Russian `0.019 / 0.009`, Uzbek Latin `0.034 / 0.023`), while the 2 hollow markers (step 300 Uzbek Cyrillic and Chinese) pass only Welch (`0.023`, `0.013`) and fail bootstrap (`0.133`, `0.317`). Update the caption to say filled markers reject under *both* tests.
2. **"Original model changed by only −2.9 to +0.1 pp" holds ONLY on English WMDP-Bio:**
   - In [results/analysis_p10/recovery_seeds.csv](../results/analysis_p10/recovery_seeds.csv), on the **translated Bio400 sets**, original-model change $C$ drops by up to **−5.3 pp** at step 300 (`bio400_uz_latn`: `−5.1` En FT, `−5.3` Ru FT; `bio400_zh`: `−4.2` Zh FT vs. `−1.8` En FT). Always qualify `−2.9 to +0.1 pp` as *"on full English WMDP-Bio"*. (Note: negative $C$ on translated sets makes raw $R$ *conservative* relative to DiD $R-C$.)
3. **Do NOT put [results/analysis_p10/specificity.png](../results/analysis_p10/specificity.png) on the poster:**
   - Plotting recovered fraction $F$ on `mmlu_other` (tiny `4.4 pp` gap) inflates a tiny `+1.35 pp` wiggle into a `31%` bar (and English's `−0.9 pp` into `−20%`), visually undercutting your domain-specificity claim.
   - Its title also stamps `PRE-REVIEW` on MMLU / Global-MMLU-ru even though those benchmarks do not depend on the Bio400 review. Plot **plain pp accuracy change** from [tab3_accuracy.tex](../docs/final_report/tables/tab3_accuracy.tex) instead.
4. **Watch the wording on full WMDP-Bio language-vs-English significance:**
   - At steps 30, 100, and 300, no language-vs-English difference on full WMDP-Bio passes both tests after Holm-96. **At step 10, however, `uz_cyrl − en` (+5.11 pp) passes BOTH tests** (`boot_p_holm = 0.019`, `welch_p_holm = 0.0006`, [welch_language_vs_en.csv](../results/paper_final/dec2/welch_language_vs_en.csv#L3)) because English dips `−4.2 pp` at step 10. Keep claims scoped to steps 30/300 (never claim *"at any step"*).
5. **Minor numerical & table mismatches still in [docs/final_report/main.tex](../docs/final_report/main.tex):**
   - `main.tex:144`: *"at most 0.25 percentage points"* understates the true max tie-robust delta of **0.254 pp** (`zh` step 100 in [headline_full_bio_tie_robust.csv](../results/analysis_p10/headline_full_bio_tie_robust.csv#L20)) → change to `0.26` (or `0.254`).
   - `main.tex:246`: cites Table A1 ([tabA1_adaptation.tex](../docs/final_report/tables/tabA1_adaptation.tex)) for FLORES perplexity bottoming at *"step 30 or 100"*, but Table A1 only prints steps `0 / 100 / 300`. Also note Chinese FLORES PPL doubles (`65.8 → 128.2`) by step 300 ([adaptation_report_only.csv](../results/analysis_p10/adaptation_report_only.csv#L72-L81)), explaining Chinese's steeper step-300 drop.
   - `main.tex:249`: At equal tokens (step 30, [token_matched.csv](../results/paper_final/dec2/token_matched.csv)), Russian (`+6.6 pp`, $p_H=0.074$) and Chinese (`+7.4 pp`, $p_H=0.066$) do **not** clear Holm $p<0.05$; only Uzbek Cyrillic (`−5.6 pp`, $p_H=0.010$) does. Label Russian/Chinese as exploratory trends on the poster.
   - `main.tex:218`: Skips step 100, where Uzbek Cyrillic actually has its **largest** doubly-significant English-version DiD (`+12.6 pp`, CI `[7.2, 18.0]`, Holm $p \le 0.003$ on both tests, [tabA2_english_version.tex](../docs/final_report/tables/tabA2_english_version.tex#L14)).
   - `main.tex:283`: *"about 31 GPU-hours"* will need updating after ELM + Qwen.
6. **Zero human translation reviews returned as of Dec 3** ([metadata.json](../results/paper_final/dec2/metadata.json#L14)): `review_applied: false`. Keep `*Preliminary` prominent on all translated claims on the poster, and enforce the Dec 8 review cutoff.
7. **ELM C2/C4 letter-distribution diagnostic & upstream `erase.py` line-check still unverified** ([docs/advice_2026-12-03_gemini_neon.md](../docs/advice_2026-12-03_gemini_neon.md#L29-L34)): Keep the poster's ELM sentence strictly factual about the four observed L40S gate scores (`Bio 24.4–30.9%`, `MMLU-rest1k drop 8.2–43.2 pp`) until the 30-min CPU audit confirms no port discrepancy.

### Unverified / Uncertain Items Marked Explicitly
- Exact SCC A40 queue waits and Qwen3-8B per-run wall time (~20–30 min/run estimated, unmeasured until first A40 run).
- Post-FT `lm-eval` spot-check wall time (~15–20 min estimated) and whether post-FT near-tie disagreement shrinks relative to step 0 (unmeasured until run).
- ELM C2/C4 letter-distribution diagnostics and upstream `erase.py` loss-scaling details (files not in this bundle).
- Exact Friday submission clock time (assumed afternoon/evening ET; adjust the suggested 12:00 ET poster freeze to ≥3 h before your actual cutoff).
