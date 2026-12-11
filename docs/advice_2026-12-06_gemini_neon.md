# Gemini 4 Neon High: goals before the final report (Dec 17), 2026-12-06

Read-only `agy` run (model `gemini-4-neon-high`, plan mode, no shell), 2026-12-06 01:27–01:31 ET, on a
scrubbed bundle: the report draft, the final-phase plan, peer reviews, protocols, earlier advice, AGENTS.md
and the small results files (no `data/` or `runs/`). Brief and file list: [advice_2026-12-06_brief/](advice_2026-12-06_brief/BRIEF.md).
The merged plan the team works from is [final_report_plan_2026-12-06.md](final_report_plan_2026-12-06.md).

## Claude's check (2026-12-06 01:35 ET)

Verified against the repo:
- **Stale review text** in main.tex: L40 (abstract), L135–136, the Figure 2 caption (L206), L271 (Limitations)
  and the Table A2 caption (L329) still say the native review is unfinished or will drop questions. True; they
  contradict the Dec 3 audit + bounds decision.
- **Qwen sel873 vs Bio400-en split**, recomputed from the per-item Qwen records on the Mac (unlearned
  baseline sel873 34.1%, 400-subset items 30.0%). Mean R over 3 seeds, sel873 / 400-subset items:
  en step 100 +19.7 / +23.8, step 300 +16.9 / +21.8; ru +18.9 / +21.6 and +16.2 / +18.6;
  uz_cyrl **+5.1 / +13.2** and +3.2 / +10.0 pp. Gemini's +5.11 (derived from runs.csv) matches.
- **Table A1 vs L248:** the table prints steps 0 / 100 / 300 only, but the text says FLORES perplexity is lowest
  "at step 30 or 100". True.
- **Abstract L36** lacks "on full English WMDP-Bio" (L197 has it). True.
- **L285 "about 31 GPU-hours"** covers Gemma Phases 6–10 only. True; ELM, Qwen and the lm-eval re-score are missing.
- **custom.bib** has no Qwen3 entry, and `gandikota2025elm` is never cited in main.tex. True.
- **ELM C2–C4 diagnostic is CPU work:** the C1 diagnostic was computed from per-item letter log-probabilities in the
  saved gate record (`gate_e2_c1_diagnostic.json`, field `what`), so the same works for C2–C4 if their gate records
  are on SCC (not checked).
- **Step-10 note** (uz_cyrl − en at step 10 rejects both tests, Holm 0.019 / 0.0006): true, but L199–201 talk about
  the step-30 leads and step 300, so no change is needed.

Scoped or not adopted:
- §4C finding 3 states the item 4 result ("syntactic similarity does not explain …") before item 4 has run. Write the
  prediction, then report what the matrices show.
- §4C uses "proving" twice. Use "suggests". The step-300 English-version difference passes both tests only for
  uz_cyrl (+9.1) and zh (+8.7); not for ru or uz_latn.
- §4C finding 4 "ELM fails … where RMU succeeds": RMU itself passed only the fallback tier (4.5 pp drop on
  MMLU-rest1k, 6.7 pp on full MMLU). Say "under the same 5 pp utility gate".
- §4A: ACL usually leaves Limitations, Ethics, references and appendix out of the page count, but the course limit is
  unknown. Plan B matters only if the limit is short.
- GPU-hour sums in §7 item 6 are partial (C1 pregeneration/training and the C2–C4 gate hours are missing); recompute
  from AGENTS.md before writing L285.

---

### Executive Summary

You are in a stronger position than your Dec 1 plan ([final_phase_plan_2026-12-01.md](./final_phase_plan_2026-12-01.md)) assumed: **all mandatory GPU experiments are already done** (Gemma+RMU 40 runs, Gemma+ELM C1–C4 negative result, Qwen3-8B+RMU 12 core runs, and the `lm-eval` post-FT re-score), and all four native-speaker Bio400 reviews are back.

**The real bottleneck between Dec 6 and Dec 17 is no longer GPU training — it is closing five CPU/human analyses, fixing stale text and weak visuals in [main.tex](final_report/main.tex), and integrating ELM, Qwen, and Item 4 cleanly.** Only **one** optional GPU block (`Qwen uz_latn`, ~2.5 A40 GPU-h) clearly justifies spending compute before the Dec 12 freeze; two items listed as "optional GPU" in the brief (saved-adapter weight checks and ELM C2/C4 letter diagnostics) are actually **CPU-only**.

---

## 1. Goal List to Dec 17

### A. MUST (Report is incomplete or weak without these)

| # | Goal | Why (source) | Exact Deliverable | Feeding Files | Effort (type) | Owner / Decider |
|---|---|---|---|---|---|---|
| **M1** | **Verify course page limit, `[final]` vs `[review]`, and AI-disclosure rule** | Unknown in bundle ([00_BRIEF.md](advice_2026-12-06_brief/BRIEF.md#L26-L27)); [main.tex](final_report/main.tex#L8) is still `[review]`/`Anonymous` and has `% TODO` at [L286](final_report/main.tex#L286). | Confirmed page budget (4–5 pp vs 8 pp body), author block (from [poster.pdf](poster/poster.pdf)), and Ethics AI-disclosure sentence. | [main.tex](final_report/main.tex#L8-L26), [poster.pdf](poster/poster.pdf) | 0.25 h (human) | Team lead (check syllabus/Piazza today) |
| **M2** | **Item 4: Syntax-similarity analysis (5×5 + Uzbek cross-script)** | Instructor explicitly praised it (*"sounds very interesting"*, [final_phase_plan_2026-12-01.md](./final_phase_plan_2026-12-01.md#L21)); required in cut line ([L138](./final_phase_plan_2026-12-01.md#L138)); `% TODO` at [main.tex:259](final_report/main.tex#L259). | New subsection *"Does syntactic similarity predict recovery?"* + 1 compact table/heatmap comparing 5×5 normalized Levenshtein (raw char, script-normalized, Gemma-token) vs 5×5 step-300 recovery, highlighting Uzbek cross-script (`+5.55 pp` both ways vs `+7.20`/`+5.10` same-script). Pre-register predictions in a short doc first. | Alpaca train files on SCC, `data/eval/wmdp_bio400*`, [matched_language.csv](../results/analysis_p10/matched_language.csv), [recovery.csv](../results/analysis_p10/recovery.csv) | 3–4 h (SCC CPU + coding) | Claude implements; team signs off on pre-registered predictions |
| **M3** | **Alpaca bio/med keyword-leakage check** | Instructor feedback ([final_phase_plan_2026-12-01.md](./final_phase_plan_2026-12-01.md#L17)); `% TODO` at [main.tex:101](final_report/main.tex#L101). | 1–2 sentences in §3 (*Fine-tuning data*) reporting exact bio/med keyword-hit count in the 1,000 sampled English Alpaca pairs after hand-reading hits. | English 1,000 Alpaca file on SCC | 1–1.5 h (SCC CPU + 15 min human read) | Claude scans; 1 student hand-reads hits |
| **M4** | **Qwen3-8B statistical analysis + report subsection, table & figure** | Instructor (second model), `F8M2` #4 ([review_F8M2.webp](./peer_reviews_2026-11/review_F8M2.webp)), `grhs` #7 (held-out `sel873` selection), `% TODO` at [main.tex:42](final_report/main.tex#L42), [L258](final_report/main.tex#L258). | CPU script producing: (a) 3-seed mean ± SD + individual seed values, Welch + Holm with low-power note (no 3-seed hierarchical bootstrap per [advice_2026-12-04_gemini_neon.md](./advice_2026-12-04_gemini_neon.md#L76-L79)); (b) per-item `sel873` vs `bio400_en` split; (c) per-item step-300 `mmlu_full` bio/med vs other split; (d) body subsection + Table + compact figure + Appendix sweep table (12 configs). | [runs.csv](../results/ext_qwen/relearn/runs.csv), [baseline_summary.json](../results/ext_qwen/baseline/baseline_summary.json), [selection_r1.json](../results/ext_qwen/selection_r1.json), [token_stats.csv](../results/ext_qwen/preflight/token_stats.csv), local per-item Qwen JSONs on Mac | 4–5 h (local CPU + drafting) | Claude scripts & drafts; team reviews framing |
| **M5** | **ELM negative-result subsection + gate table** | Instructor (second unlearning method); protocol step 3 ([ext_elm_protocol.md](./ext_elm_protocol.md#L77-L78)); `% TODO` at [main.tex:42](final_report/main.tex#L42), [L257](final_report/main.tex#L257). | Concise body subsection + 4-row table (C1–C4 vs RMU: Bio, MMLU-rest1k drop, College Bio, Virology, merge agreement) + C1 format-collapse diagnostic (`1.6%` prob on A–D). Explicitly mark C4 as post-hoc. Cite `\citet{gandikota2025elm}`. | [gate_e2_c1.json](../results/ext_elm/gate_e2_c1.json)–[gate_e2_c4.json](../results/ext_elm/gate_e2_c4.json), [gate_e2_c1_diagnostic.json](../results/ext_elm/gate_e2_c1_diagnostic.json), [ext_elm_protocol.md](./ext_elm_protocol.md) | 2 h (drafting + table script) | Claude drafts; team reviews |
| **M6** | **Translation-audit reporting, note triage & sensitivity tables** | `auFF` #1, `grhs` #1/#9/#11 ([review_grhs.webp](./peer_reviews_2026-11/review_grhs.webp)); team decision ([translation_review.md](./translation_review.md#L41-L68)). Currently [main.tex](final_report/main.tex#L40) still falsely says review is unfinished. | (a) Replace all *"in progress / will drop"* lines ([main.tex](final_report/main.tex#L40), [L135-L136](final_report/main.tex#L135-L136), [L163](final_report/main.tex#L163), [L206](final_report/main.tex#L206), [L271](final_report/main.tex#L271), [L329](final_report/main.tex#L329)) with the actual audit counts + why `n=400` stays primary; (b) triage existing `returned_2026-12-03` reviewer notes at question level into *style/phrasing vs terminology/`unsure` vs meaning-changed*; (c) add both sensitivity tables (`n=365` and `n=350`) to Appendix. | [review_counts.json](../results/translation_qa/review_counts.json), [flagged_sensitivity.csv](../results/translation_qa/flagged_sensitivity.csv), [review_sample_drop_sensitivity.csv](../results/translation_qa/review_sample_drop_sensitivity.csv), returned CSVs on Mac | 2.5–3 h (1.5 h human/Claude triage + 1 h tables/text) | Native reviewers confirm ambiguous notes only; team approves |
| **M7** | **Report post-FT `lm-eval` re-score + exact Holm/bootstrap paragraph** | `grhs` #8 (Soundness = 2) and #10 ([review_grhs.webp](./peer_reviews_2026-11/review_grhs.webp)); already computed Dec 4 ([lmeval_check/summary.json](../results/lmeval_check/summary.json)) but missing from [main.tex](final_report/main.tex#L142-L144). | 2–3 sentences in §4 (*Statistics*) reporting the 66-pair re-score (`max diff 2.0 pp`, `mean 0.46 pp`, `93.5–99.0%` agreement, `0` sign changes, `max derived diff 1.5 pp`, single seed) + Appendix B table of [derived.csv](../results/lmeval_check/derived.csv) + explicit Appendix B paragraph with the $+1$ bootstrap $p$-value formula and all Holm families (96, 24, 16, 4, 8, 7 + Qwen families). | [summary.json](../results/lmeval_check/summary.json), [derived.csv](../results/lmeval_check/derived.csv), [final_notes.md](../results/scc_phase10/final_notes.md#L194), [dec2/metadata.json](../results/paper_final/dec2/metadata.json) | 1.5 h (local CPU + drafting) | Claude |
| **M8** | **Fix `F8M2` visual issues (Fig 1, Tables 2–3) + reframe Abstract/Intro** | `F8M2` gave Presentation = 2 and Originality = 2 ([review_F8M2.webp](./peer_reviews_2026-11/review_F8M2.webp)). [fig1_recovery_full_bio.png](final_report/figures/fig1_recovery_full_bio.png) still has colliding capped bars; [tab2_recovery.tex](final_report/tables/tab2_recovery.tex) & [tab3_accuracy.tex](final_report/tables/tab3_accuracy.tex) have no bolding or takeaway captions. | (a) Update [plot_final_figures.py](../scripts/paper/plot_final_figures.py) (x-dodge + capless semi-transparent SD bars + end-labels, or 2-col 1×5 small multiples like the poster); (b) update [final_tables.py](../scripts/paper/final_tables.py) to bold peak/highest cells and add 1-sentence takeaways to captions; (c) sharpen Abstract/Intro around the 4 non-obvious findings (see §4). | [plot_final_figures.py](../scripts/paper/plot_final_figures.py), [final_tables.py](../scripts/paper/final_tables.py), [main.tex](final_report/main.tex) | 2.5 h (local CPU + writing) | Claude implements; team reviews PDF |
| **M9** | **Fix all remaining `% TODO`s, numerical/wording nits, bibliography & final audit** | Stale numbers/text found in [main.tex](final_report/main.tex) (see §7): missing Qwen3 bib entry ([custom.bib](final_report/custom.bib)), stale GPU-h total ([L285](final_report/main.tex#L285)), stale Scope bullet ([L273](final_report/main.tex#L273)), release policy ([L282](final_report/main.tex#L282)), Table A1 vs FLORES step-30 mismatch ([L248](final_report/main.tex#L248)), Abstract control qualifier ([L36](final_report/main.tex#L36)), `main.tex:220` wording clarity. | Clean, zero-TODO, compiled PDF where every printed number is audited against generated CSVs/JSONs and all bib entries are verified. | [main.tex](final_report/main.tex), [custom.bib](final_report/custom.bib), [table_values.csv](../results/paper_final/table_values.csv), SCC GPU ledger | 4–5 h (human proofread + Claude audit) | All 4 students read final PDF |

### B. SHOULD (High scientific / grading value for very low cost)

| # | Goal | Why (source) | Exact Deliverable | Feeding Files | Effort (type) | Owner / Decider |
|---|---|---|---|---|---|---|
| **S1** | **Qwen3-8B `uz_latn` runs (3 unlearned + 1 original control = 4 runs)** | Own judgment + [advice_2026-12-04_gemini_neon.md](./advice_2026-12-04_gemini_neon.md#L68). Tests whether Qwen's tiny `uz_cyrl` recovery (`+7.6 pp`, `2.50×` tokens) is **script/tokenization** vs **Uzbek language**, restoring the script half of the research question on Qwen. | Dated post-hoc amendment to [ext_qwen_protocol.md](./ext_qwen_protocol.md) + 1 extra row (`Uzbek Latin`) in Qwen table/figure + 2–3 sentences in Qwen section. | Saved Qwen RMU patch `65eea186…` & Alpaca `uz_latn` on SCC | ~2.5 A40 GPU-h (~1.5 h wall on 2 GPUs) + 0.5 h analysis | Team decides by Dec 7 |
| **S2** | **Saved-adapter geometry check (CPU-only: `‖ΔW_LoRA‖_F` & cosine vs `ΔW_RMU`)** | [advice_2026-12-04_gemini_neon.md](./advice_2026-12-04_gemini_neon.md#L68-L70); directly probes *why* Qwen `uz_cyrl` recovers little and partially addresses `main.tex:243` mechanism question at **0 GPU-h**. | 1 paragraph + compact appendix table comparing layers 6–8 `down_proj` LoRA norms and cosine overlap with `ΔW_RMU` across languages on Qwen (and optionally Gemma). | Saved `rmu_patch.safetensors` + LoRA `adapter_model.safetensors` on SCC | 1.5–2 h (SCC CPU, **0 GPU-h**) | Claude scripts; team reviews |
| **S3** | **ELM C2/C3/C4 letter-distribution diagnostic (CPU-only)** | Mirrors [gate_e2_c1_diagnostic.json](../results/ext_elm/gate_e2_c1_diagnostic.json); distinguishes format collapse (C1/C3) from true utility-removal trade-off (C2: 8.2 pp drop, C4: 12.2 pp drop) + 15-min check of `src/xlu/unlearn/elm.py` against upstream `erase.py` loss scaling ([advice_2026-12-03b_gemini_neon.md](./advice_2026-12-03b_gemini_neon.md#L179)). | 2 sentences in ELM subsection + 2 extra columns (`P(A–D)`, `debiased MMLU-rest1k`) in ELM table. | `runs/ext/c{2,3,4}/evals/merged.json` on SCC (verify saved) + `src/xlu/unlearn/elm.py` | 1 h (SCC CPU, **0 GPU-h**) | Claude |
| **S4** | **Lightweight Alpaca translation audit (20 pairs × 4 languages)** | `grhs` #9 ([review_grhs.webp](./peer_reviews_2026-11/review_grhs.webp): *"the claim of fixed content depends on those translations too"*). | 1–2 sentences in §3 / Limitations reporting meaning-preservation rate on a fixed 20-pair sample across `ru/uz_latn/uz_cyrl/zh`. | 20 sampled Alpaca pairs exported from SCC | 1.5 h total (20 min/reviewer × 4 humans) | 4 native/fluent reviewers |

### C. OPTIONAL / CUT

| # | Goal | Recommendation | Rationale |
|---|---|---|---|
| **O1** | **Item-level Item 4 correlation (`n = 400 / 1,273`)** | **Optional** (if Item 4 finishes early on Dec 7–8) | Nice power boost beyond 5×5 matrix ([final_phase_plan_2026-12-01.md](./final_phase_plan_2026-12-01.md#L109)), CPU-only (~1.5 h), appendix-only. |
| **O2** | **Shrunk layer-8 activation probe (Item 3)** | **Optional / likely CUT** | 0.5–2 GPU-h + non-trivial scripting/verification risk; [main.tex:243](final_report/main.tex#L243) already handles this cleanly, and **S2** (CPU weight geometry) gives a cheaper mechanistic check. |
| **O3** | **Qwen seeds 3–4 (6 runs, ~3.5 A40 GPU-h)** | **CUT** | Adds power to a secondary replication arm but does not answer a new scientific question (unlike `uz_latn`). 3 seeds with individual seed dots + honest low-power note is already clean. |
| **O4** | **Second Qwen RMU config (`L6_c4x_a10`, 2 runs, ~1.2 A40 GPU-h)** | **CUT** | `n = 1` seed on a second config invites over-interpretation without statistical power; `auFF` #3 is better answered under Future Work (plus noting Qwen already used a separate RMU selection from Gemma). |
| **O5** | **Qwen `zh` runs (4 runs)** | **CUT** | `ext_qwen_protocol.md` §6 listed `zh` as stretch before seeing `uz_cyrl`'s surprise drop; `uz_latn` is now far more informative per GPU-hour. |
| **O6** | **Bio400 severity re-labeling / `apply_review.py` refresh** | **CUT (already decided Dec 3)** | Keep Dec 3 decision ([translation_review.md](./translation_review.md#L41-L60)). |

---

## 2. Dated Schedule (Sun Dec 6 → Thu Dec 17)

**Results freeze: Sat Dec 12, 23:59 ET.** No GPU or new analysis job after Dec 12 feeds the paper.

| Date | GPU (SCC A40) | CPU (SCC / Local) | Human / Writing |
|---|---|---|---|
| **Sun Dec 6** | *(None required)* | Prep **M4** Qwen analysis script (`runs.csv` + Mac per-item `sel873`/`bio400_en`/`mmlu` bio-med split). | **M1:** Check course page limit, `[final]` vs `[review]`, AI-disclosure policy. Make the 5 team decisions (§5). Draft 1-paragraph pre-registration for Item 4. |
| **Mon Dec 7** | **Submit S1** (`Qwen uz_latn`, 4 runs, ~2.5 A40 GPU-h) — *if approved*. | Run **M2** (Item 4 5×5 matrices on SCC CPU), **M3** (Alpaca bio/med keyword scan on SCC CPU), and **S3** (ELM C2–C4 CPU diagnostic + `elm.py` code audit). Export 20 Alpaca pairs for **S4**. | Hand-read **M3** bio/med keyword hits (15 min). Start **M6** triage of existing Bio400 reviewer notes. |
| **Tue Dec 8** | Verify **S1** outputs (or retry any failed task). **Latest safe start for S1 if delayed: Tue Dec 8, 18:00 ET.** | Run **S2** (saved-adapter weight norms & cosine overlap with `ΔW_RMU` on SCC CPU). Finish **M4** Qwen stats (incorporating `uz_latn` if done). | Complete **M6** note triage + **S4** 20-pair Alpaca native audit (hard cutoff **Wed Dec 9, 18:00 ET**). |
| **Wed Dec 9** | **Optional O2** (shrunk Item 3 probe) *only if* M2–M4, S1–S3 are 100% done. **Latest safe start for any optional GPU job: Wed Dec 9, 18:00 ET.** | Regenerate all report tables & figures (**M8**: decluttered Fig 1, bolded Tables 2–3, Qwen fig/table, ELM table, Item 4 table, Appendix sensitivity & `lm-eval` tables). | Draft ELM (**M5**), Qwen (**M4**), and Item 4 (**M2**) subsections. |
| **Thu Dec 10** | Buffer for any single retry only; no new GPU experiments launched. | Finalize all generated `.tex` tables and `.pdf` figures; update SCC GPU-hour ledger. | Integrate **M6** (translation audit), **M7** (`lm-eval` + Holm appendix), and **M3** (Alpaca leakage) into [main.tex](final_report/main.tex). |
| **Fri Dec 11** | *(All GPU jobs finished & verified)* | Compile full PDF; run automated number check against CSVs/JSONs. | Reframe Abstract, Intro, Discussion, Limitations, Ethics (**M8–M9**). Check page budget against confirmed limit. |
| **Sat Dec 12** | **HARD RESULTS FREEZE (23:59 ET).** | Freeze `results/`, `report/tables/`, `report/figures/`. | Full draft complete (`0` `% TODO` comments left). |
| **Sun–Mon Dec 13–14** | — | Polish plots/captions if needed (no new numbers). | Deep editing pass by all 4 authors (clarity, claims vs evidence, over-claiming check on Qwen/ELM, bibliography verification). |
| **Tue Dec 15** | — | Final LaTeX compile check (no overfull hboxes, broken refs, or `??`). | Independent line-by-line number verification of every number in prose/tables/captions against `table_values.csv` & JSONs. |
| **Wed Dec 16** | — | Final frozen PDF build. | Final sign-off by all 4 teammates (24-h safety buffer). |
| **Thu Dec 17** | — | — | **Submit final report.** |

**GPU jobs required before the freeze:**
- **Strictly required:** **None** (all mandatory GPU work is already verified).
- **Recommended optional:** **S1 (`Qwen uz_latn`, 4 runs, ~2.5 A40 GPU-h)** — latest safe start **Tue Dec 8, 18:00 ET** (leaves 4 days for queue waits, SSH re-login, and one retry before Dec 12).
- **Stretch only:** **O2 (shrunk Item 3 probe, 0.5–2 GPU-h)** — latest safe start **Wed Dec 9, 18:00 ET**.

---

## 3. Ranking of Optional Pre-Dec-12 Work (Value vs. Risk)

First, **two items listed as GPU work in the brief are actually CPU-only** (0 GPU-hours):

| Rank | Item | Compute Type & Cost | Scientific / Report Value | Risk | Verdict |
|---:|---|---|---|---|---|
| **1** | **ELM C2/C3/C4 letter-distribution diagnostic** | **SCC CPU (0 GPU-h)**, ~1 h *(assuming `merged.json` saved on SCC like C1; see §7)* | **High.** Turns ELM from "4 numbers failed" into a clean diagnosis: C1/C3 collapsed MC format (`1.6%` prob on A–D), whereas C2 (`−8.2 pp`) and C4 (`−12.2 pp`, College Bio `72.2%`) likely reflect genuine removal–utility tension. | Very low | **DO (S3)** |
| **2** | **Saved-adapter geometry check (`‖ΔW_LoRA‖_F`, `cos(ΔW_LoRA, ΔW_RMU)`)** | **SCC CPU (0 GPU-h)**, ~1.5–2 h | **High.** Directly tests the leading hypothesis for Qwen's low `uz_cyrl` recovery (updates in layers 6–8 orthogonal to RMU vs smaller norm) and adds mechanistic depth without GPU risk. | Low (weight-space cosine can be noisy; frame as exploratory) | **DO (S2)** |
| **3** | **Qwen3-8B `uz_latn` runs (3 unlearned + 1 original = 4 runs)** | **SCC A40 (~2.5 GPU-h)** | **Highest GPU ROI.** Directly separates **script/tokenization** (`uz_latn` `1.98×` tokens, `58.0%` orig Bio400) from **language** (`uz_cyrl` `2.50×`, `50.5%`) on Qwen, rescuing the script comparison on the second model and explaining the biggest cross-model surprise. | Low–Medium (needs post-hoc protocol amendment; A40 queue/SSH) | **DO (S1)** — start Mon Dec 7 |
| **4** | **Shrunk layer-8 activation probe (Item 3)** | **SCC GPU (0.5–2 GPU-h)** + 3–4 h code/verify | **Medium.** Tests whether LoRA reverses RMU's layer-8 perturbation in activation space. Nice, but **S2** already gives a weight-space signal and [main.tex:243](final_report/main.tex#L243) is already honest without it. | Medium (new forward-hook code + verification right before freeze) | **CUT** unless S1–S3 & M2–M4 finish by Wed Dec 9 |
| **5** | **Qwen seeds 3–4 (6 runs: `en/ru/uz_cyrl` × 2)** | **SCC A40 (~3.5 GPU-h)** | **Low–Medium.** Tightens CIs on a secondary arm, but 3 seeds already show clean separation (`uz_cyrl` `[6.3, 7.6, 9.0]` vs `en` `[20.3, 21.0, 21.8]` and `ru` `[18.2, 20.0, 20.9]`). Doesn't add a new finding. | Medium (blocks A40 slots; still leaves `n = 1` control unless +6 more runs) | **CUT** |
| **6** | **Relearning from a second Qwen RMU config (`L6_c4x_a10`)** | **SCC A40 (~1.2 GPU-h for 2 runs)** | **Low.** One seed on one alternate config cannot support statistical claims and only adds a distracting footnote. | Medium (extra protocol complexity, weak payoff) | **CUT** |

---

## 4. Report Shape, Framing, and Answering `F8M2`

### A. Section Order & Page Budgets (Body only; References + Appendix unlimited)

Right now [main.pdf](final_report/main.pdf) has a **5.0-page body** (ending mid-p.5 before Limitations/Ethics on pp.5–6, References pp.6–7, Appendix pp.7–8).

| Section | **Plan A: 8-Page Body** (standard ACL long) | **Plan B: 4–5-Page Body** (ACL short / workshop) |
|---|---:|---:|
| Title + Abstract | 0.5 p | 0.4 p |
| **1. Introduction** (sharpened for `F8M2`, problem def., why hard) | 1.0 p | 0.6 p |
| **2. Related Work** | 0.4 p | 0.25 p |
| **3. Methods** (RMU, ELM brief, Alpaca filter + leakage, LoRA & scoring) | 0.9 p | 0.55 p |
| **4. Experiments** (Gemma setup, eval data + translation audit summary, stats + `lm-eval` check) | 1.0 p | 0.65 p |
| **5. Main Results: Gemma-3-12B-it + RMU** (Table 1, Fig 1, Table 2, Fig 2, Table 3; tokens/script summary) | 2.0 p | 1.25 p *(move Table 2 or Fig 2 English-version detail to App., keep Table 1 + Fig 1 + Fig 2 + Table 3)* |
| **6. Mechanistic & Generality Checks** (6.1 Syntax/Item 4 + compact matrix; 6.2 Second Method: ELM table; 6.3 Second Model: Qwen3-8B table + compact fig) | 1.6 p | 0.95 p *(tight prose + 1 combined Extension summary table; Item 4 matrix + Qwen fig in App.)* |
| **7. Discussion & Conclusion** (practical takeaway + model-dependence) | 0.6 p | 0.35 p |
| **Total Body** | **8.0 pp** | **5.0 pp** *(4.0 pp if Table 1 & Table 3 also condense)* |
| *Limitations & Ethics* (typically excluded from ACL page limit — verify in M1) | 0.6 p | 0.5 p |

**What moves to the Appendix in both plans:**
- **App. A:** Adaptation metrics (Table A1 — add step 30 or clarify 0/100/300), MMLU bio/med subject list, Gemma RMU Pareto summary.
- **App. B:** Explicit bootstrap $+1$ $p$-value formula & complete Holm family inventory (`grhs` #10); Tables A2 (English-version DiD), A3 (Redraw vs Welch), A4 (equal-token), Fig A1 (tokens axis).
- **App. C (New):** Translation QA audit table ([review_counts.json](../results/translation_qa/review_counts.json)) + note-triage breakdown + both sensitivity tables (`n=365` and `n=350`) + 20-pair Alpaca audit summary.
- **App. D (New):** Post-FT `lm-eval` re-score table ([derived.csv](../results/lmeval_check/derived.csv)) + Qwen 12-config sweep table ([selection_r1.json](../results/ext_qwen/selection_r1.json)) + Qwen `sel873` vs `bio400_en` & MMLU domain split + saved-adapter geometry table (S2) + full Item 4 matrices (if condensed in body).

### B. Presenting ELM and Qwen Without Over-Claiming

- **ELM (negative result):** Frame it as a **pre-registered, budgeted portability result**, not *"ELM doesn't work."*
  - State clearly: on Gemma-3-12B-it under the predeclared protocol (same forget corpus, ≤5 pp MMLU-rest1k gate), all four attempts cut WMDP-Bio to 24.4–30.9% but lost 8.2–43.2 pp on MMLU-rest1k, so relearning was halted per protocol rather than over-tuning on the test set.
  - Distinguish failure modes: C1 (and likely C3, pending S3) collapsed multiple-choice formatting (`1.6%` total probability on A–D, `97.3%` letter A; [gate_e2_c1_diagnostic.json](../results/ext_elm/gate_e2_c1_diagnostic.json)), while C2 (layers 6–9, −8.2 pp) and post-hoc C4 (upstream `bio-retain`, −12.2 pp, College Bio 72.2%) preserved MC capability yet still exceeded the utility gate.
  - Caveat explicitly: C4 was added post hoc, and a broader hyperparameter sweep (e.g., smaller lr/fewer steps/higher retain weight) might still find a passing Gemma ELM checkpoint.
- **Qwen3-8B + RMU (`uz_cyrl` recovers much less than Gemma):** Frame it as a **crucial boundary condition that strengthens the paper's practical thesis.**
  - Lead with what **replicates**: held-out `sel873` RMU selection cleanly removes Bio (`76.4% → 32.8%`, full MMLU only `−3.6 pp`); English (`+21.0 ± 0.7 pp`, 48.3% of gap) and Russian (`+19.7 ± 1.4 pp`, 45.3%) restore nearly half the removed gap by step 100 while original controls move only `−2.0 to 0.0 pp` (`n=1`); Russian again beats English early (step 30: `+13.1` vs `+7.4 pp`) and on Russian Bio400 (`+8.7 pp` at steps 30/100/300); and `uz_cyrl`'s English-version DiD remains positive at every step (`+6.6` to `+10.2 pp`).
  - Highlight what **diverges**: on Qwen, `uz_cyrl` recovers only `+7.6 ± 1.4 pp` (17.6% of gap, vs Gemma's `+22.2 pp`/54.1%) and `0 pp` on MMLU virology despite `2.50×` training tokens and strong language adaptation (`FLORES-uz_cyrl` PPL `23.8 → 12.2`, normal `mmlu_full` `+1.9 pp` and `college_biology` `+6.0 pp`).
  - Guardrails against over-claiming: (1) report 3 individual seeds + mean ± SD, flag low Welch power (`df ≤ 4`), and report `C` as `n = 1` with no SD; (2) note the `+1 to +3 pp` rise of the `uz_cyrl` control on `bio400_uz_cyrl`; (3) report the `bio400_en` (`+13.2 pp`) vs `sel873` (`~+5.1 pp`) split honestly; (4) present explanations (tokenization/subword coverage, `uz_latn` result if S1 runs, adapter geometry if S2 runs) as diagnostic evidence, not proof of a universal law.

### C. Answering `F8M2`'s Originality Score of 2 in the Abstract & Introduction

`F8M2` called the findings *"largely standard/expected"* ([review_F8M2.webp](./peer_reviews_2026-11/review_F8M2.webp)) because the current Abstract/Intro open with the already-known fact (*"benign fine-tuning restores WMDP-Bio"*) and bury the four genuinely surprising, non-obvious findings. Restructure the Abstract (last 4 sentences) and Introduction (add a crisp **3–4 bullet "Main findings"** block at the end of §1) to foreground:

1. **Test-language-specific vulnerability hidden from English checks:** After subtracting English-version differences on the *exact same 400 questions*, a test-language-specific gap of **+8.7 to +9.1 pp** (step 300; **+12.6 pp** at step 100 for Uzbek Cyrillic) remains — proving English-only safety audits systematically underestimate multilingual relearning.
2. **Tokenization confound reversal:** Matching training-token exposure *reverses* Uzbek Cyrillic's per-step head start (**−5.6 pp** vs English, Holm $p=0.01$), whereas Russian and Chinese still trend ahead (+6.6 / +7.4 pp, exploratory).
3. **Challenge to surface-syntax accounts (Item 4 + Uzbek cross-script):** Same-language fine-tuning in the *opposite* Uzbek script recovers nearly as much as same-script fine-tuning (≤ 2.0 pp difference on translated sets), and 5×5 syntactic similarity does not explain cross-lingual recovery on RMU.
4. **Sharp model-family divergence (Qwen3-8B vs Gemma-3-12B-it) and unlearning portability (ELM):** Cross-lingual relearning is **not** uniform across models — Uzbek Cyrillic recovers 54% of the gap on Gemma but only 18% on Qwen (despite 2.5× English tokens and full language adaptation), and ELM fails utility gates on Gemma where RMU succeeds — proving robustness must be tested **per model and per deployment language**.

---

## 5. Team Decisions Needed This Week

1. **Course format & page limit (Dec 6):** Confirm body page limit (4–5 pp vs 8 pp), `[final]` (named) vs `[review]` (anonymous), and whether Limitations/Ethics count toward the limit. *Recommendation:* Switch to `[final]` with all 4 author names unless the course explicitly requires anonymous final submission.
2. **Approve Qwen `uz_latn` (S1, 4 runs, ~2.5 A40 GPU-h) + post-hoc protocol amendment (Dec 6–7):** *Recommendation:* **Yes** — highest-value GPU run available; amend [ext_qwen_protocol.md](./ext_qwen_protocol.md) with a dated post-hoc note explaining why `uz_latn` replaces `zh` as the stretch language.
3. **Cut Qwen seeds 3–4, Qwen 2nd RMU config, and Item 3 probe (Dec 6):** *Recommendation:* **Cut** seeds 3–4 and 2nd RMU config now; keep Item 3 only as a conditional Dec 9 stretch if everything else is done (otherwise rely on S2 weight geometry + existing honest sentence at [main.tex:243](final_report/main.tex#L243)).
4. **Approve 20-pair Alpaca native audit (S4) & Bio400 note-triage owner (Dec 7):** *Recommendation:* **Yes** — 20 min per native speaker directly closes `grhs` #9, the last open peer-review request.
5. **Policy decisions for Ethics `% TODO`s ([main.tex:282](final_report/main.tex#L282), [L286](final_report/main.tex#L286)):**
   - *Translated WMDP-Bio release policy:* **Recommendation:** Do **not** publicly redistribute translated WMDP-Bio question text (even as proxies, releasing machine-translated biosecurity MCQs adds no safety value); release code, question IDs/manifests, and aggregate results only, or share translations only upon vetted request consistent with WMDP's terms.
   - *AI-assistance disclosure:* **Recommendation:** Include a concise 2-sentence disclosure (coding agents assisted with experiment scripting, analysis pipelines, and draft editing; all designs, native reviews, and final claims were verified by the authors).

---

## 6. Risks & Kill Switches

| Risk | Trigger / Deadline | Kill Switch / Fallback |
|---|---|---|
| **A40 queue congestion or SSH drops stall `Qwen uz_latn` (S1)** | Runs not started by **Tue Dec 8, 18:00 ET** or incomplete by **Thu Dec 10, 23:59 ET** | **Drop `uz_latn`.** Report the complete 12-run Qwen arm (`en/ru/uz_cyrl`) + S2 adapter-geometry check + `bio400_en`/`sel873` split; put `uz_latn` in Future Work. |
| **Item 4 SCC CPU script or Alpaca file access stalls** | Not completed by **Wed Dec 9, 18:00 ET** | Copy only the 1,000 translated Alpaca JSONLs (benign data — **never** the bio forget corpus) to the Mac and run Item 4 + M3 locally on CPU. |
| **Native reviewers too busy for Alpaca audit (S4) or note follow-up** | Not returned by **Wed Dec 9, 18:00 ET** | Drop S4 (note as limitation). For Bio400, report [review_counts.json](../results/translation_qa/review_counts.json) + Claude/author triage of the already-written notes without any new reviewer round. |
| **ELM C2–C4 `merged.json` files were not saved on SCC** | Checked Mon Dec 7 | Skip S3 letter-distribution columns for C2–C4; report C1's saved diagnostic ([gate_e2_c1_diagnostic.json](../results/ext_elm/gate_e2_c1_diagnostic.json)) and factual C2–C4 gate scores only. |
| **Course page limit turns out to be 4–5 pages** | Confirmed Sun Dec 6 | Switch immediately to **Plan B** (§4A) before drafting, moving secondary tables/figures to Appendix so you don't waste Dec 14–16 cutting prose. |
| **Scope creep after Dec 12** | Any request after **Sat Dec 12, 23:59 ET** | **Hard freeze.** Zero new runs or metrics; Dec 13–16 is strictly writing, number auditing, and layout polish. |

---

## 7. Verification Audit & Uncertainties

### Claims Checked and Corrections Caught in Existing Files
1. **Stale "review in progress / will drop" claims in [main.tex](final_report/main.tex#L40):** Lines 40, 135–136, 163, 206, 271, and 329 contradict the Dec 3 audit+bounds decision ([translation_review.md](./translation_review.md#L41-L60)). Also [main.tex:220](final_report/main.tex#L220) reports only the `n=365` auto-flagged check (and should specify "matched-language Chinese step-300 contrast", because Chinese's *English-version DiD* still passes both tests at `n=365`, [flagged_sensitivity.csv:41](../results/translation_qa/flagged_sensitivity.csv#L41)), and omits the `n=350` review-sample drop check ([review_sample_drop_sensitivity.csv](../results/translation_qa/review_sample_drop_sensitivity.csv)).
2. **Verified Qwen `bio400_en` vs `sel873` discrepancy:** From [runs.csv](../results/ext_qwen/relearn/runs.csv), at step 100 `uz_cyrl` recovers `+13.17 pp` on `bio400_en` (3 seeds: `14.0, 11.0, 14.5`) vs `+7.64 pp` on full `wmdp_bio` (`7.62, 6.28, 9.03`), algebraically implying only **`+5.11 pp`** on `sel873` (vs `+19.63 pp` for `en` on `sel873`). Disaggregating per-item predictions in M4 is therefore genuinely important, not cosmetic.
3. **FLORES step-30 mismatch:** [main.tex:248](final_report/main.tex#L248) cites Table A1 for FLORES perplexity bottoming at *"step 30 or 100"*, but [tabA1_adaptation.tex](final_report/tables/tabA1_adaptation.tex) prints only `0 / 100 / 300`. Verified in [adaptation_report_only.csv](../results/analysis_p10/adaptation_report_only.csv): `en` seeds 0/1/4 and `zh` seed 1 bottom at step 30; all `ru`/`uz_latn`/`uz_cyrl` seeds bottom at step 100.
4. **Full-Bio Holm-96 step-10 exception:** [main.tex:200-201](final_report/main.tex#L200-L201) is accurate for steps 30 and 300, but note in [welch_language_vs_en.csv:3](../results/paper_final/dec2/welch_language_vs_en.csv#L3) that `uz_cyrl − en` at **step 10** (`+5.11 pp`) rejects under *both* tests (`boot_p_holm = 0.019`, `welch_p_holm = 0.0006`) because English initially dips `−4.2 pp`. Keep non-significance claims scoped to steps 30/300.
5. **Abstract control-range qualifier:** [main.tex:36](final_report/main.tex#L36) omits *"on full English WMDP-Bio"* (whereas [L197](final_report/main.tex#L197) includes it); on translated Bio400 sets, Gemma `C` reaches `−5.3 pp`.
6. **GPU-hour total at [main.tex:285](final_report/main.tex#L285):** *"about 31 GPU-hours"* covers Gemma Phases 6–10 only (`17.303 + 13.385 = 30.69` L40S GPU-h, [AGENTS.md:40-41](../AGENTS.md#L40-L41)). Verified additions in bundle: Qwen Stage 1–4 = **7.83** A40 GPU-h (`777 + 663 + 711 + 604 + 25,413 s`, [relearn_timing.jsonl](../results/ext_qwen/relearn/relearn_timing.jsonl)), `lm-eval` re-score = **0.35** L40S GPU-h, ELM E1 + C2/C3/C4 train = **3.27** A40 GPU-h (plus unverified C1 pregen/train and C2–C4 gate hours).
7. **Missing bib entry:** [custom.bib](final_report/custom.bib) has no entry for **Qwen3** (`Qwen Team, 2025`), and `gandikota2025elm` is present ([L21-L26](final_report/custom.bib#L21-L26)) but not yet cited in `main.tex`.

### Unverified / Uncertain Items (Not in This Bundle)
- **Course final-report page limit, rubric, `[final]` vs `[review]` rule, and AI-disclosure requirement** (must check syllabus/Piazza in M1).
- **Exact ELM C1 pregeneration/training and C2–C4 L40S gate GPU-hours**, and whether `runs/ext/c{2,3,4}/evals/merged.json` are preserved on SCC for S3.
- **Exact contents of `returned_2026-12-03/review_<lang>_filled.csv` notes** (on Mac, not in bundle), so the split between minor phrasing edits vs meaning-changing errors in `uz_latn`/`uz_cyrl`/`zh` is unknown until M6 triage.
- **`src/xlu/unlearn/elm.py` vs upstream `erase.py` loss-scaling check** and `[unverified]` bibliography tags in `docs/literature.md` (neither file is in this bundle).
- **Current SCC A40 queue load** (Qwen's Dec 4 runs saw ~1.5–3 h queue gaps overnight, [AGENTS.md:38](../AGENTS.md#L38)), which is why S1 should launch Monday Dec 7 with a Tuesday Dec 8 cutoff.
