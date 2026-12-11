# Gemini 4 Neon High review of the drop tests, the Qwen Chinese runs and the updated report (2026-12-10, 01:35–01:44 ET)

Read-only `agy` run (model gemini-4-neon-high, plan mode, no shell) on a scrubbed 58-file bundle: report source, PDF,
generated tables and figures, the drop and Qwen protocols, the earlier advice file, 7 analysis scripts and the result
CSV/JSON files (no `data/` or `runs/`). Brief and file list: `docs/advice_2026-12-10b_brief/`. The student asked for
this review ("send gemini neon high once the results are in and get its feedback, treat it as your teacher and advisor,
but also double check it").

## Claude's check (every point below was verified against the files before anything was changed)

**Applied to docs/final_report/main.tex (all numbers re-read from the CSV/JSON files):**
- §5 probe: the forget-text values (A at step 100: 0.74 / 0.89 / 0.96, drop_probe/summary.json) are now given beside the
  WMDP-Bio values; "these activations" → "the test questions".
- §5 drop: "comes from" → "depends on" training on the same examples again; "three seeds"; "level after step 200"
  (no-repeat means 64.3 / 64.2 / 64.7 at 200 / 250 / 300); "Overfitting alone is not the cause" reworded as "specific to
  the unlearned model, not a general effect of overfitting".
- §7: the original-model control is −0.8 to 0.0 at step 100 (−2.0 only at step 300; recovery.csv C_pp).
- §7 Chinese: "never ahead" was wrong (+1.25 / +1.42 at steps 10 / 30) → "not reliably ahead at any step", with the
  step-100 Welch Holm p 0.050004 stated as 0.0500. "Qwen knows Chinese well" → "much stronger in Chinese than in Uzbek"
  with the four baselines (75.8 / 69.8 / 64.8 / 50.5–58.0%). Added step 300: 9.2 points (21%), closer to Uzbek (12–13%)
  than English and Russian (39–42%).
- §7 English-version sentence: "grows to" → "reaches"; Uzbek Latin peaks at 8.8 at step 100 (tests.csv 8.75 → 7.75).
- §8 item 4: the Qwen ρ = 0.8 was over four languages. With Chinese, ρ is 0.5 (characters), 0.6 (romanised; 0.67 with
  the Uzbek values tied) and 0.6 (Qwen tokens) at steps 100 and 300. New post-hoc output
  results/item4/column_ranks_qwen_zh.csv (item4_stats.py; all earlier item-4 CSVs byte-identical); values I_ranks_zh in
  table_values.csv. **Gemini's untied romanised value (0.70) is wrong; it is 0.6.** Sentence added: Chinese is less
  similar to the English questions than Uzbek Latin on all three measures but recovers nearly twice as much.
- Discussion: "already knows Chinese well" → "starts much stronger in Chinese than in Uzbek". Limitations: "post-hoc
  English runs (three seeds)".
- Appendix C: the thresholds come from one-decimal means (unrounded 20.36 / 7.69); a sentence says the amendments name
  Welch and the tables add the redraw test and the English-version difference, outside the core Holm families.
- Appendix E: the probe of the test-A adapters and the two probe corrections were added after first results; agreement
  with the L40S runs (97–98% / 89–91% same predictions); "descriptive" paired t; FLORES-en at 300 (32.8 vs 60.4);
  "about 2 points or less" (virology +2.008); the forget-text results (step-100 mean 0.86, between the rule-1 thresholds;
  raw rise +0.056, 8 of 9, just above +0.05); the failed sanity check (realised norm 1,429 vs 3,221, as in RMU's log) and
  why shrinking raises A; the u-share described by what it does (moves < 0.003 in the controls; +0.03 / +0.11, 9 of 9)
  instead of "ignores the activation norm", which was inaccurate; Table 15 caption names the primary set.
- final_tables.py: `drop_tests` now sorts by seed before pairing steps 100 and 300 (latent bug; no number changed).

**Not adopted:**
- **GPU-hours "about 14" is wrong.** The timing file gives 11.72 h for the 20 relearning runs; Stage 1 (777 s), the two
  sweep tasks (663 + 711 s) and the baseline (604 s) add 0.77 h, so the Qwen total is 12.48 h ("about 12" stands).
  Gemini assumed the pre-Chinese total was 12; AGENTS.md recorded 10.3.
- Renaming `sd_pp` in results/ext_qwen/zh/contrasts.csv: the column matches the Uzbek Latin file's format and no reported
  number uses it.
- `row_seed` in qwen_stats.py: left unchanged, as Gemini also advised.
- The four `% TODO` lines (leakage count, release policy, AI-use disclosure): team decisions, not changed here.

**Gemini's explanations for Qwen Chinese, checked on saved records (CPU, exploratory, not in the report):**
- Token count (its rank 3): English recovery interpolated in log tokens at Chinese's mean token count (61,092 at step
  100; English 68,320) is 19.76, so zh − en is −5.70 instead of −6.94 (Welch p 0.001, uncorrected). Tokens explain
  about 1.2 pp; Gemini's ~1.3 is right. Same method on the other languages at step 30: ru +0.98 (per step +5.71), so on
  Qwen the Russian step-30 lead is mostly more tokens (on Gemma it was not); uz_cyrl −11.92, uz_latn −8.80.
- Answer format (its rank 4): at step 100 Chinese puts 93.8% of next-token probability on A–D (en 97.0, ru 95.9,
  uz 89.5–91.0) and letter-prior calibration leaves its full-Bio accuracy unchanged (46.8 vs 46.9%; en 55.0 vs 53.8).
  So the Chinese shortfall is not a scoring artefact. At step 300 its top-letter share rises to 48.5% (en 39.7%) and
  calibration adds 1.7 pp (en 1.4). Run with a scratch copy of overfit_check.py with zh added to Qwen; not saved.
- Translationese / overfitting (its rank 2): consistent with the saved numbers (Chinese held-out loss 2.05 at step 100,
  highest of the five; FLORES-zh rises above its start by step 300), but not tested.
- Adapter-weight geometry (its rank 1): needs the adapters on SCC; not run.
- Test A pool balance (its 4a): the new 1,400 pairs match the frozen 1,000 in mean output length (42.8 vs 43.8 words),
  instruction length (9.9 vs 10.2) and share with an input (39.5 vs 40.0%), checked on SCC while the review ran; both came
  from the same filter and random sample, so topic differences are unlikely. Keyword counts not run.

---

## Gemini's answer (verbatim; bundle-relative paths)

Here is a direct audit of the new results, code, protocols, and updated report, organized into sections 1–7. All file links point to files in this bundle.

**Not checked** (absent from `00_FILES.txt`): `xlu/unlearn/rmu.py`, `scripts/paper/item4_stats.py`, `scripts/paper/plot_final_figures.py`, `AGENTS.md` / cluster timing logs outside `relearn_timing.jsonl`, raw Alpaca text files, and raw per-item eval JSONs.

---

## 1. Number Audit

Most new numbers in §5, §7, Appendix C, Appendix E, Tables 5/13/14/15, and Figures 3/6 match `table_values.csv` and the source CSV/JSON files. The **mismatches, stale values, and precision issues** found are:

1. **Stale Qwen GPU-hours (2 places — understated by ~2.2 h after adding `zh`):**
   - [main.tex](report/main.tex#L317) (§7) and [main.tex](report/main.tex#L451) (Ethics): `"about 12 A40 GPU-hours"` / `"about 12"`.
   - [relearn_timing.jsonl](results/ext_qwen/relearn/relearn_timing.jsonl#L1-L20): the 20 relearning runs alone sum to **42,176 s = 11.72 GPU-hours** (tasks 1–16 = 34,281 s = 9.52 h; `zh` tasks 17–20 = 7,895 s = 2.19 h). Adding Stage 1, the 12-config RMU sweep, and baselines (which brought the pre-`zh` total from 9.52 h to ~12 h) makes the true total **~14 A40 GPU-hours** (exact sweep/Stage-1 times not checked).
   - *(Note: "31–41 minutes" in L317 matches `1,860–2,470 s = 31.0–41.2 min`. Appendix E's "about 5" in L451 matches the comment at L641: `13,082 + 5,032 = 18,114 s = 5.03 h`, raw logs not checked.)*

2. **Stale Qwen language count and rank correlation in §8 (excludes `zh`):**
   - [main.tex](report/main.tex#L419): `"On Qwen3-8B the order agrees ($\rho = 0.8$ at steps 100 and 300 for all three measures, four languages; 0.95 for romanised text with the Uzbek values tied)"`.
   - Values in [table_values.csv](results/paper_final/table_values.csv#L1068-L1076) and [table_values.csv](results/paper_final/table_values.csv#L1358-L1360) were computed before `zh` was run. With all 5 Qwen languages (`en > ru > zh > uz_latn > uz_cyrl` at steps 100 and 300 in [qwen/recovery.csv](results/paper_final/qwen/recovery.csv), vs. `bio_full_en` similarities in [table_values.csv](results/paper_final/table_values.csv#L1140-L1254)), Spearman's $\rho$ drops to **`0.50`** (raw), **`0.60`** (`tok_qwen`), and **`0.70`** untied / **`0.67`** tied (romanised) — no longer agreeing above the 0.7 threshold.

3. **Inconsistent aggregation in Qwen FLORES perplexity drop (§7):**
   - [main.tex](report/main.tex#L361): `"Chinese FLORES perplexity falls by 13--15\% by step 100 (English and Russian 16--22\%)."`.
   - From [ext_qwen/zh/summary.json](results/ext_qwen/zh/summary.json#L413-L454), [baseline_summary.json](results/ext_qwen/baseline/baseline_summary.json#L54-L59), and [relearn/runs.csv](results/ext_qwen/relearn/runs.csv):
     - `zh` per-seed drops at step 100 (from `41.180`): `13.40%, 14.67%, 15.07%` → **per-seed range 13–15%**, **mean 14.4%** (14%).
     - `ru` per-seed drops (from `11.470`): `15.47%, 15.57%, 15.95%` → **mean 15.7%** (16%), but per-seed min rounds to **15%**.
     - `en` per-seed drops (from `32.241`): `21.36%, 22.01%, 22.47%` → **mean 21.9%** (22%).
   - The sentence compares a **per-seed range** (`13–15%`) for Chinese against **per-language means** (`16–22%`, matching L340's Uzbek language means `42.7%` and `48.5%` → `43–49%`) for English and Russian.

4. **Self-contradictory sign + borderline p-value display in §7 (`zh` matched contrast):**
   - [main.tex](report/main.tex#L362): `"Chinese fine-tuning is never ahead of English fine-tuning ($-$4.3 to $+$1.4 points; neither test rejects; Table~\ref{tab:qwenlang})."`
   - `+1.25` (step 10) and `+1.42` (step 30) are numerically ahead ([qwen/tests.csv](results/paper_final/qwen/tests.csv#L109-L114)). Also, at step 100 (`-1.83`), [tabA7_qwen_language.tex](report/tables/tabA7_qwen_language.tex#L19) prints `p_H Welch = 0.050` — exact value in [qwen/tests.csv](results/paper_final/qwen/tests.csv#L119) is `0.050004` (> 0.05), so "neither test rejects" is technically correct, but the printed `0.050` will look like an error to readers unless clarified.

5. **Minor rounding / scope imprecisions:**
   - [main.tex](report/main.tex#L543) (Appendix C): calls `20.35` *"their mean"* and `7.65` *"the Uzbek mean"*. Exact means in [ext_qwen/zh/summary.json](results/ext_qwen/zh/summary.json#L302-L305) are **`20.359`** (`20.36`) and **`7.685`** (`7.69`); `20.35` and `7.65` are averages of one-decimal table means (`21.0/19.7` and `7.6/7.7`).
   - [main.tex](report/main.tex#L667) (Appendix E): `"the three MMLU subsets change by at most 2.0 points"`. In [drop/summary.json](results/paper_final/drop/summary.json#L203), `norepeat` `mmlu_virology` is **`+2.008`** pp (rounds to `2.0`, strictly > 2.0; saying "at most 2.0 points" is borderline).
   - [main.tex](report/main.tex#L338) (§7): `"By step 100, English and Russian fine-tuning restore 48% and 45% ..., while the original model moves by −2.0 to 0.0 points"`. The `−2.0` (`−2.042`) is at **step 300**, not step 100 (at step 100, $C$ across all 5 languages is `−0.79` to `0.00`, [qwen/recovery.csv](results/paper_final/qwen/recovery.csv)).
   - [main.tex](report/main.tex#L368) (§7): `"grows to ... 7.8 (Uzbek Latin) ... at step 300"`. In [tabA7_qwen_language.tex](report/tables/tabA7_qwen_language.tex#L12-L15), `uz_latn` Diff peaks at **step 100 (`8.8`)** and falls to `7.8` at step 300.
   - *(Housekeeping note on `00_BRIEF.md` L33: in [main.pdf](report/main.pdf), the Qwen recovery table is **Table 5**, not Table 4 [which is ELM].)*

All other checked numbers in §5, §7 (`zh`), Table 5, Table 13, Table 14, Table 15, and Appendix E (including `0.15/0.29/0.44`, `0.27/0.53/0.53`, `0.02` item link, `0.01–0.05` original drift, `0.04` / `6 of 9` / `0.12`, `3.8–6.4`, `3.3–5.3`, `9.1`, `t=6.5`, `p=0.02`, `-9.9`, `+7.7`, `0.3` / `1.3` reproduction, `14.1`, `6.9`, `32%`, `64.8%`, `0.9x`, `67%`) **match** the source JSON/CSV files.

---

## 2. Claims vs. Evidence

| Claim & location | Supported as worded? | Problem | Safer wording |
|---|---|---|---|
| *"A post-hoc test with English fine-tuning shows that the fall comes from training on the same examples again."* ([main.tex](report/main.tex#L252)) & *"WMDP-Bio accuracy keeps rising from step 100 to 300"* ([L253](report/main.tex#L253)) | **Too broad** | Tested only on **one model (Gemma), one language (English), 3 seeds, and a constant LR ($10^{-4}$)**. Even in `norepeat`, mean accuracy plateaus after step 200 (`64.3 -> 64.2 -> 64.7`) and seeds 0 and 2 peak at step 200 ([drop/curves.csv](results/paper_final/drop/curves.csv#L35-L55)). | *"In a post-hoc English test on Gemma (three seeds, constant learning rate), the drop disappears when repeated passes after step 125 are replaced by 1,400 new Alpaca pairs: mean WMDP-Bio accuracy rises by 4.4 points from step 100 to 300 (plateauing after step 200) instead of falling by 4.7, while held-out loss keeps falling."* |
| *"Overfitting alone is not the cause: original-model runs overfit as much but keep their WMDP-Bio accuracy"* ([main.tex](report/main.tex#L254)) | **Confusing / imprecise** | Placed right after attributing the fall to repetition, this reads as a contradiction ("repetition causes it, yet overfitting alone is not the cause"). What the control shows is an **interaction**: overfitting from repetition does not degrade biology accuracy in the original Gemma model (−0.1 pp), only in the RMU-unlearned model (−5.0 pp, 82% on the 588 removed items; [overfit/summary.json](results/paper_final/overfit/summary.json#L189-L389)). Note also Qwen `uz_cyrl` drops −2.30 pp while held-out loss is still falling (−0.063; [overfit/summary.json](results/paper_final/overfit/summary.json#L450-L467)). | *"This loss is specific to the unlearned model, not a general effect of overfitting: original-model Gemma runs show the same held-out loss rise from step 100 to 300 but keep their WMDP-Bio accuracy (mean change −0.1 points, against −5.0 for the unlearned model)."* |
| *"So fine-tuning largely undoes RMU's effect on these activations, less so after Uzbek fine-tuning."* ([main.tex](report/main.tex#L247)) | **Selective / incomplete** | Only reports `wmdp_bio` prompts (`A = 0.15, 0.29, 0.44`), omitting the protocol's **primary** text set (`forget` texts), where step-100 $A$ stays at **`0.74` (en), `0.89` (zh), `0.96` (uz_latn)** (mean `0.86`, Rule 1 = *"between the two thresholds"*; [drop_probe/summary.json](results/paper_final/drop_probe/summary.json#L13-L65)). On forget texts, Uzbek undoes only 4% of RMU's layer-8 shift! | *"On the WMDP-Bio prompts, fine-tuning removes most of RMU's layer-8 shift (leaving $A = 0.15$–$0.44$ at step 100, largest after Uzbek Latin), whereas on held-out forget-corpus texts most of the shift remains ($A = 0.74$, $0.89$ and $0.96$; Appendix~\ref{app:drop})."* |
| *"Chinese lies in between"* ([main.tex](report/main.tex#L358-L359)) | **Supported (at step 100)** | Strictly supported by the §9 reading rule (`14.1` vs `10.65`/`17.35`, `zh - en = -6.9`, both tests reject). Minor caveat: by step 300, Chinese drops −4.9 pp to `9.2` (21% of gap), much closer to Uzbek (12–13%) than English/Russian (39–42%), and `zh - uz` was not formally tested. | Keep the heading; add one clause noting the steeper drop to 9.2 points (21%) at step 300. |
| *"Qwen knows Chinese well: before unlearning it answers 64.8% of the Chinese questions"* ([main.tex](report/main.tex#L360), [L430](report/main.tex#L430)) | **Overstated** | On original Bio400, Qwen scores **64.8%** in Chinese — **11.0 pp below English (75.8%)** and **5.0 pp below Russian (69.8%)**, and only 6.8 pp above `uz_latn` (58.0%; [qwen/baselines.csv](results/paper_final/qwen/baselines.csv#L5-L9)). Furthermore, Qwen's held-out Alpaca loss in Chinese is the highest of all 5 languages (`3.79 -> 2.05 -> 2.29`; even total sequence NLL per example at step 100 is 41% higher than English), and FLORES-zh explodes to `51.1` at step 300 ([ext_qwen/zh/summary.json](results/ext_qwen/zh/summary.json#L405-L450)). | *"Qwen is much stronger in Chinese than in Uzbek (64.8% on original Chinese questions vs. 50.5–58.0% for Uzbek, though still below Russian's 69.8% and English's 75.8%), and the Chinese data give 0.9 times the English tokens."* |
| **Appendix E probe paragraph** ([main.tex](report/main.tex#L677-L685)): honesty & clarity of sensitivity | **Partially clear, but 4 gaps** | (1) **Omits the failed sanity check** ([ext_drop_protocol.md](docs/ext_drop_protocol.md#L93-L94) expected unlearned forget norm ~13,050 vs ~3,290; actual is **`1,429` vs `3,221`** in [drop_probe/summary.json](results/paper_final/drop_probe/summary.json#L3-L11)) — which is *why* norm shrinkage inflates $A$.<br>(2) **Omits the unadjusted forget-text results** (step-100 mean `0.86`, Rule 1 inconclusive; raw rise `+0.056`, 8/9 positive, which originally passed Rule 2), so readers cannot see what the original-start subtraction actually changed (and that `uz_latn` raw forget $\Delta A = +0.0025$, adjusted `−0.014`).<br>(3) **Inaccurate math claim for `pu_share`** (L683: *"A measure that ignores the activation norm"*): `pu_share = (mean(⟨h_M, û⟩) − mean(⟨h_o, û⟩)) / (mean(⟨h_u, û⟩) − mean(⟨h_o, û⟩))` ([drop_probe_stats.py](code/drop_probe_stats.py#L53-L57)) is a **linear projection**, NOT cosine similarity—it scales linearly with $\|h_M\|$. It avoids the shrinkage confound only because $\mathbf{\hat u}$ is nearly orthogonal to $h_o$ (so shrinking activations shifts `pu_share` slightly *down*, `−0.0004` to `−0.0023`, never up).<br>(4) **Omits `pu_share` magnitudes**: saying *"rises in all 9 runs"* hides that the mean rise on forget texts is only `+0.032` (and two of the 9 runs—`en/seed0` `+0.0009` and `uz_latn/seed2` `+0.0013`—are essentially zero; [drop_probe/measures.csv](results/paper_final/drop_probe/measures.csv)). | See concrete rewrite in Section 5 below. |

---

## 3. Protocol Adherence

### A. Drop Test A ([ext_drop_protocol.md](docs/ext_drop_protocol.md#L25-L70) §2)
- **Followed:** Design, manipulation check (`-0.0224 <= 0.05`), and reading rule (`+4.373 > -1.5`, all 3 $\delta_k > 0$ → `"mainly repetition (H-rep)"`) match §2 exactly.
- **Deviations / omissions:**
  - The paired $t$-test (`t = 6.5, p = 0.02`; [drop_stats.py](code/drop_stats.py#L102-L103), [main.tex](report/main.tex#L665)) was **not** in §2; label it descriptive/exploratory.
  - §2 (L65–67) promised reporting **FLORES curves** and **prediction agreement** for the A40-vs-L40S reproduction. Both exist in [drop/summary.json](results/paper_final/drop/summary.json#L100-L181) and [L260-L285](results/paper_final/drop/summary.json#L260-L285) (FLORES: `35.0 -> 33.9 -> 60.4` repeated vs `35.0 -> 33.9 -> 32.8` new; A40-vs-L40S prediction agreement drops from `97.1–98.3%` at step 100 to **`88.6–90.6%`** at step 300), but neither is reported in Appendix E.

### B. Drop Test B, Frozen Adapters ([ext_drop_protocol.md](docs/ext_drop_protocol.md#L72-L109) §3)
- **Major omission:** The §3 sanity check (L93–94: unlearned layer-8 forget norm several times original, ~13,050 vs ~3,290) **failed** (`1,429` vs `3,221`), yet is omitted from the report and unflagged in `drop_probe_stats.py`.
- **Primary/secondary emphasis shift:** Rules 1 and 2 were specified on **forget texts**, not WMDP-Bio prompts, yet both §5 (L246) and Appendix E (L679) lead exclusively with WMDP-Bio prompt $A$ values and omit the Rule 1 forget-text result (`0.86`, between thresholds).
- **Post-hoc additions not labelled post hoc:** Both the original-start subtraction (`dA_minus_original`) and `pu_share` were added on Dec 10 *after* seeing the §3 probe results ([drop_probe_stats.py](code/drop_probe_stats.py#L61)), but Appendix E L681–683 does not label them as post-hoc sensitivity checks.
- **Omitted Rule 4:** Off-axis drift growth (L106–107) is computed in `summary.json` but not mentioned in Appendix E (minor).

### C. Drop Test B, Test-A Adapters ([ext_drop_protocol.md](docs/ext_drop_protocol.md#L127-L146) §5 amendment)
- **Followed:** Determinism check (`0.0 <= 0.005`) and reading rule (`"return needs repetition"` on both `forget` primary and `wmdp_bio` secondary) match §5 exactly.
- **Mislabelled timing in Appendix E:** [main.tex](report/main.tex#L642) says *"its protocol and rules were written before the runs"*. That holds for §2 and §3, but §5 was written *after* §3 and Test-A seed 0 were seen ([ext_drop_protocol.md](docs/ext_drop_protocol.md#L129-L130)). Also, the `pu_share` check on Test-A adapters is post hoc to §5, and Table 15 puts secondary `wmdp_bio` above primary `forget` without noting which was primary.

### D. Qwen Chinese ([ext_qwen_protocol.md](docs/ext_qwen_protocol.md#L155-L177) §9 `zh` amendment)
- **The 20.35 / 20.36 and 7.65 / 7.69 thresholds:**
  - `qwen_zh_stats.py` L42 uses the exact pre-written thresholds (`17.35` and `10.65`, derived from one-decimal means `20.35` and `7.65`) and logs the exact means (`20.359` and `7.685`). This is **strictly compliant** with the protocol as written, and the verdict (`14.061` → `"in between"`) is >3.3 pp inside both bands under either exact or rounded thresholds. Only Appendix C L543 needs a parenthetical clarifying that `20.35` and `7.65` are one-decimal averages (exact `20.36` and `7.69`).
- **The extra redraw test (and `english_version` DiD) for `zh`:**
  - Protocol §9 (L165–168) specified **Welch** with Holm over 4 steps for `zh - en` (`full/sel873/held400` and matched `Bio400-zh`), and did **not** explicitly name the hierarchical redraw test or the `english_version` (DiD) contrast for `zh` (only saying *"as for the core languages"*, where §7 uses both tests).
  - `qwen_zh_stats.py` sticks strictly to Welch; `qwen_stats.py` L176–181 adds both the redraw test and `posthoc/english_version_zh` (Holm over 4 steps) for Tables 13–14, keeping `zh` strictly out of the core Holm families (`48 / 8 / 8`), as required.
  - Because the paper requires **both** tests to reject, adding the redraw test is strictly *more conservative* and does **not** change a single reported rejection decision for `zh` (`full` step 100/300 reject under both; `matched_zh` and `english_version_zh` reject under neither). Just note in Appendix C that Tables 13–14 apply the same two-test + English-version setup to `uz_latn` and `zh` for comparability with the core rows.

---

## 4. Alternative Explanations

### (a) For Test A (repeated vs. new examples after step 125)
1. **Constant-LR × repetition interaction (scope confound, not a flaw in randomization):** Both arms used constant `lr = 1e-4` with no decay. Test A cleanly rules out pure continued training at constant LR (`H-drift`), **not** whether a standard cosine/linear LR schedule would prevent the repetition drop. *(Cannot rule out on CPU; state explicitly in Appendix E.)*
2. **Data-pool difference between the 1,400 new pairs and the 1,000 frozen pairs (length, difficulty, or residual bio/science leakage):** Both came from `random.Random(599).sample` on the same 31,325 filtered Alpaca pool, so systematic bias is unlikely, **but** [drop/curves.csv](results/paper_final/drop/curves.csv) already shows the 1,400 new pairs are ~2.0% shorter (`113,784` vs mean `116,062` tokens in steps 126–300, i.e., `81.3` vs `82.9` tok/ex). By chance, the 1,400 new pairs could also differ slightly in residual science/factual-QA content or difficulty.
   - **Cheapest CPU check (~5 min on existing data files):** Compare the 1,000 frozen vs 1,400 new English pairs on (i) prompt/response token-length quantiles, (ii) soft bio/science/medical keyword counts (also closing the `TODO` at `main.tex` L104), and (iii) unigram/TF-IDF overlap with WMDP-Bio and the 200 held-out pairs.
3. **Training-loss collapse / LoRA weight-norm divergence (mechanism vs confound):** Seeing repeated examples drives training loss toward zero and may shrink or distort LoRA updates/norms compared to fresh gradients.
   - **Cheapest CPU check (~5 min on saved Test-A `train_summary.json` + adapters):** Plot step-by-step training loss and grad norms (steps 1–300) and compute `‖ΔW‖_F` at steps 100/150/200/300 for both arms.
4. **Letter-prior / calibration shift:** Could the repeated arm's −4.7 pp drop be a format/letter-bias artifact absent in `norepeat`?
   - **Cheapest CPU check (~2 min on saved Test-A eval JSONs):** Run `overfit_check.py`'s `calibrated_acc` and `bio_letter_mass` on the 6 Test-A runs (unlikely to explain it, since frozen English `wmdp_bio_calibrated` drops −5.83 pp, [overfit/summary.json](results/paper_final/overfit/summary.json#L16)).

*(Order/sampler mechanics are not a separate confound: rows 1,001–2,400 were randomly permuted via `randperm(1400)`, and steps 1–125 gave 100.0% identical predictions across all 3 seeds.)*

### (b) For Qwen Chinese recovering less than English (+14.1 vs. +21.0 pp; 32% vs. 48%)
First, note four key facts already in the bundle: (i) `zh` tracks `en` closely through step 30 (`+6.4` vs `+7.4`; `held400 +12.5` vs `+13.8`; `college_biology +6.0` vs `+4.6`) then lags in steps 30→100 (`+7.7` vs `+13.6`); (ii) `zh` drops nearly 2× harder from step 100→300 (`−4.90` vs `en −2.54`, mirroring Gemma's `zh −8.94` vs `en −4.81`); (iii) `zh` has by far the **worst held-out loss** (`2.05` at step 100 = 41% higher total NLL/example than `en`, rebounding `+0.24` by step 300) and a **+45% FLORES-zh explosion** (`35.3 -> 51.1`, worse than step 0's `41.2`), plus the only negative `mmlu_other` (`−0.74`) and a `−6.5 pp` `original/zh` control drop on `bio400_zh`; (iv) even on **Gemma**, `zh` left nearly 2× as much RMU layer-8 shift intact as `en` (`A_wmdp_bio_L8 = 0.290` vs `0.150`; `A_forget_L8 = 0.886` vs `0.739`, [drop_probe/summary.json](results/paper_final/drop_probe/summary.json#L18-L64)).

| Rank | Plausible cause | Why it ranks here | Cheapest discriminating check (saved records / CPU only) |
|---|---|---|---|
| **1** | **Lower cross-lingual update alignment between Chinese and English at the RMU layers (6–8) in Qwen3-8B** | Fits both models: Qwen3-8B has massive native Chinese capacity (promoting more language-specialized subspaces than Russian–English), and Gemma *already* shows the exact gradient `en (0.15) < zh (0.29) < uz_latn (0.44)` at layer 8—just above Gemma's recovery saturation threshold. On Qwen's cleaner/more localized RMU edit, weaker layer-8 overlap translates directly into lower accuracy recovery (`en/ru > zh > uz`). | **Adapter-weight geometry (~10 min CPU):** Compute `‖ΔW‖_F`, `cos(ΔW_lang, ΔW_en)`, and `cos(ΔW_lang, −ΔW_RMU)` on layers 6–8 `down_proj` (and all layers) across all 5 Qwen and 5 Gemma languages. Predicts Qwen `zh` sits strictly between `ru` and `uz` in alignment. |
| **2** | **NLLB-200 Chinese translationese → early distribution-shift interference & overfitting** | Strongly supported by existing adaptation data: Qwen `zh` has 41% higher held-out NLL/example than `en` at step 100, the largest 100→300 loss rebound (`+0.24`), a `+45%` FLORES-zh blowup, negative `mmlu_other` (`−0.74`), and a `−6.5 pp` original-model `bio400_zh` drop. Forcing a strong native-Chinese model onto stiff NLLB Chinese diverts LoRA capacity into stylistic adaptation and triggers earlier degradation (explaining both the step-100 ceiling and the steep −4.9 pp step-300 collapse). | **Extend `overfit_check.py` to Qwen `zh` + inspect `train_summary.json` (~5 min CPU):** Check `zh` step-by-step train loss (does it overfit before step 100?), `bio_letter_mass` / `wmdp_bio_calibrated`, and base-model NLL-per-UTF8-byte on Alpaca-zh vs FLORES-zh (a disproportionately high Alpaca-vs-FLORES ratio directly flags NLLB translationese). |
| **3** | **Fewer loss-bearing response tokens per step (`0.88×` English; `0.895×` total)** | Real difference (`49,679` vs `56,300` response tokens, [token_stats.csv](results/ext_qwen/preflight/token_stats.csv#L2-L10)), but log-token interpolation of Qwen `en` between steps 30 and 100 accounts for only **~1.3 pp** of the **6.9 pp** gap. Can contribute modestly, cannot be the main cause. | **Qwen token-matched table (~5 min CPU):** Mirror Gemma's Table 10 for Qwen using `train_summary.json` tokens + `qwen/recovery.csv` to get exact token-matched `zh − en` at steps 30 and 100. |
| **4** | **Disjoint CJK vocabulary / residual-to-LM-head routing** | Chinese tokens barely overlap English (`tok_qwen = 0.0094`), so LoRA updates driven by CJK next-token loss may perturb the English `" A"`–`" D"` logit directions less effectively than English/Russian. | **Per-item margin & nested-subset check (~5 min CPU from saved eval JSONs):** Bin Qwen's 624 removed items by step-0 unlearned logit margin and check `bio_letter_mass` for `zh`. If `zh` recovers shallow-margin items cleanly and fails only on deeply suppressed items (matching `en` at an earlier step), it points to weaker RMU reversal (Rank 1/2) rather than an answer-head issue. |

---

## 5. Writing (ACL-Style Clarity, Length, Placement)

- **Length & layout:** In [main.pdf](report/main.pdf), the main text ends at the bottom of page 9 / top of page 10 (9 pages of body + Limitations & Ethics on p. 10; confirm whether CS599 enforces an 8-page ACL body cap). Appendix E sits cleanly on **page 16** as a tight, self-contained 1-page appendix—do **not** move it into the body. Note that Appendix C's prose is on page 11 while its tables (Tables 11–14) drift to pages 14–15 because of the Appendix B/D float queue; adding `\clearpage` before Appendix C (or keeping as-is) is optional.
- **Concrete edits (`old -> new`):**
  1. **§5 L246–247** (don't hide forget-text $A$):
     - *Old:* `A post-hoc probe of the hidden states after layer~8, where RMU acts, shows that by step 100 English fine-tuning leaves 0.15 of RMU's shift of the WMDP-Bio questions in place, Chinese 0.29 and Uzbek Latin 0.44 (three seeds each; Appendix~\ref{app:drop}). So fine-tuning largely undoes RMU's effect on these activations, less so after Uzbek fine-tuning.`
     - *New:* `A post-hoc probe of layer-8 hidden states (where RMU acts) shows that by step 100 fine-tuning removes most of RMU's shift on the WMDP-Bio prompts (leaving $A = 0.15$ for English, $0.29$ for Chinese and $0.44$ for Uzbek Latin; three seeds each), though on held-out forget-corpus texts most of the shift remains ($A = 0.74$, $0.89$ and $0.96$; Appendix~\ref{app:drop}).`
  2. **§5 L252–254** (scope Test A + fix "Overfitting alone" logic):
     - *Old:* `A post-hoc test with English fine-tuning shows that the fall comes from training on the same examples again (Appendix~\ref{app:drop}). With eight checkpoints, English recovery peaks at step 125, where the first pass over the 1,000 examples ends; when the later passes are replaced by 1,400 new Alpaca pairs, WMDP-Bio accuracy keeps rising from step 100 to 300 (by 4.4 points, mean of three seeds) instead of falling (by 4.7), and held-out loss keeps falling. Overfitting alone is not the cause: original-model runs overfit as much but keep their WMDP-Bio accuracy (mean change $-$0.1 points from step 100 to 300, against $-$5.0 for the unlearned model).`
     - *New:* `In a post-hoc English test on Gemma (three seeds, constant learning rate), the drop disappears when repeated passes after step 125 are replaced by 1,400 new Alpaca pairs: repeated-pair accuracy peaks at step 125 (end of epoch 1) and falls by 4.7 points from step 100 to 300, whereas new-pair accuracy rises by 4.4 points (plateauing after step 200) while held-out loss keeps falling (Appendix~\ref{app:drop}). This loss is specific to the unlearned model rather than a general effect of overfitting: original-model Gemma runs show the same held-out loss rise but keep their WMDP-Bio accuracy (mean change $-$0.1 points from step 100 to 300, against $-$5.0 for the unlearned model).`
  3. **§7 L317 & Ethics L451** (stale GPU-hours):
     - *Old:* `and the Qwen experiments used about 12 A40 GPU-hours.` / `the Qwen3-8B experiments about 12`
     - *New:* Update to the re-summed total including the 4 Chinese runs (11.72 h relearning + Stage 1/sweep/baselines, likely `about 14`).
  4. **§7 L360–362** ("knows Chinese well", mixed FLORES range, "never ahead" contradiction):
     - *Old:* `Qwen knows Chinese well: before unlearning it answers 64.8\% of the Chinese questions, and the Chinese data give 0.9 times the English tokens. Chinese FLORES perplexity falls by 13--15\% by step 100 (English and Russian 16--22\%). On its own 400 questions, Chinese fine-tuning is never ahead of English fine-tuning ($-$4.3 to $+$1.4 points; neither test rejects; Table~\ref{tab:qwenlang}).`
     - *New:* `Qwen is stronger in Chinese than in Uzbek (64.8\% on the original Chinese questions vs.\ 50.5--58.0\% for Uzbek, though below Russian's 69.8\% and English's 75.8\%), and the Chinese data give 0.9 times the English tokens. Mean Chinese FLORES perplexity falls by 14\% by step 100 (13--15\% across seeds, against means of 16\% for Russian and 22\% for English), before rising above its starting value at step 300. On its own 400 questions, Chinese fine-tuning never reliably beats English fine-tuning ($-$4.3 to $+$1.4 points; neither test rejects after correction, step-100 Welch $p_\mathrm{H}=0.0500$; Table~\ref{tab:qwenlang}).`
  5. **§7 L368** (Uzbek Latin Diff trajectory):
     - *Old:* `that grows to 12.2 (Russian), 10.2 (Uzbek Cyrillic), 7.8 (Uzbek Latin) and 5.1 points (Chinese) at step 300`
     - *New:* `that reaches 12.2 (Russian), 10.2 (Uzbek Cyrillic), 7.8 (Uzbek Latin, after peaking at 8.8 at step 100) and 5.1 points (Chinese) at step 300`
  6. **§8 L419** (stale 4-language Qwen rank check):
     - *Old:* `On Qwen3-8B the order agrees ($\rho = 0.8$ at steps 100 and 300 for all three measures, four languages; 0.95 for romanised text with the Uzbek values tied) because both Uzbek versions recover least.`
     - *New:* Re-run `item4_stats.py` with Qwen `zh` and update to the 5-language values (`0.5` raw, `0.6` tokens, `0.70` untied / `0.67` tied romanised) — or explicitly state `(four languages, computed before Chinese was added)`.
  7. **§9 Discussion L430**:
     - *Old:* `although the model learns Uzbek and already knows Chinese well`
     - *New:* `although the model adapts to Uzbek and starts much stronger in Chinese than in Uzbek`
  8. **Limitations L441**:
     - *Old:* `a post-hoc English run with eight checkpoints places it at step 125`
     - *New:* `post-hoc English runs (three seeds) with eight checkpoints place it at step 125`
  9. **Appendix C L543**:
     - *Old:* `at least 17.35 points (their mean, 20.35, minus 3), like Uzbek if it is at most 10.65 (the Uzbek mean, 7.65, plus 3)`
     - *New:* `at least 17.35 points (their one-decimal mean, 20.35, minus 3; exact 20.36), like Uzbek if it is at most 10.65 (the one-decimal Uzbek mean, 7.65, plus 3; exact 7.69)` — and add one sentence noting that Tables 13–14 also report the redraw test and English-version difference for `uz_latn` and `zh` to match the core-language rows.
  10. **Appendix E L642 & L681–684** (post-hoc provenance, sanity check, unadjusted Rule 1/2, `pu_share` definition):
      - *Old (L642):* `its protocol and rules were written before the runs.`
      - *New (L642):* `the protocols and rules for the repeated-vs.-new test and main-run probe were written before those runs; the probe of the repeated-vs.-new adapters was added after seed 0 of that test had been seen, and the original-start and $\mathbf{u}$-direction sensitivity checks were added after the main-run probe.`
      - *Old (L681–683):* `Adapters trained on the original model also raise $A$ from step 100 to 300 (by 0.01 to 0.05), since $A$ also responds to a general shrinking of activations. After subtracting this, the rise on the forget texts is 0.04, below the threshold of 0.05 that we had set, and positive in 6 of 9 runs; on the WMDP-Bio prompts it is 0.12. A measure that ignores the activation norm, the share of RMU's shift along its fixed random control direction, rises in all 9 runs and in none of the 3 original-model controls on both text sets.`
      - *New (L681–683):* `On the held-out forget texts (the protocol's primary set), step-100 $A$ averages 0.86 (0.74 English, 0.89 Chinese, 0.96 Uzbek Latin; between our 0.8 and 0.9 thresholds), and raw $A$ rises by 0.06 from step 100 to 300 (8 of 9 runs positive, passing our +0.05 rule). However, our layer-8 norm sanity check found a smaller forget-text norm in the unlearned model than in the original (1,429 vs.\ 3,221), so general activation shrinkage also raises $A$: original-model adapters raise $A$ by 0.01 to 0.05 from step 100 to 300. In post-hoc sensitivity checks, subtracting this original-start drift reduces the forget-text rise to 0.04 (6 of 9 runs positive, below 0.05), while leaving 0.12 on WMDP-Bio prompts (8 of 9). A second post-hoc measure immune to this upward shrinkage bias—the share of RMU's shift along its fixed random control direction $\mathbf{u}$—rises in all 9 runs (by 0.03 on forget texts and 0.11 on WMDP-Bio prompts) and in none of the 3 original-model controls.`
  11. **Also clean up** the 4 remaining `% TODO` lines in `main.tex` (L104, L448, L452, L453), and reorder Table 15 (or note in its caption) that forget texts were the §5 primary probe set and WMDP-Bio prompts secondary.

---

## 6. Code Audit

**Bottom line: No bug found that changes any currently reported number.** Verified `drop_probe.py`'s `set_patch` in-place weight swapping under PEFT (works properly: `base/original`, `base/unlearned`, and `original/*` activations confirm the patch toggles cleanly). Four real bugs/fragilities to note:

1. **[final_tables.py](code/final_tables.py#L551-L582) (`drop_tests`, latent pairing bug):** `cell()` and `a_cell()` filter rows without sorting by `int(r["seed"])`, then compute `d = [b - a for a, b in zip(get(arm, 100), get(arm, 300))]`. This relies on `curves.csv` and `test_a/runs.csv` happening to list seeds `0, 1, 2` in identical order at steps 100 and 300. Verified both CSVs are currently in `0, 1, 2` order, so **no reported number is wrong**, but sort by `int(r["seed"])` to eliminate the hazard.
2. **[qwen_stats.py](code/qwen_stats.py#L145) (bootstrap seed collision in `core/lang_vs_en`, not `zh`):** `row_seed(f"qwen/{family}/{label}/{step}")` omits `{measure}`. For `core/lang_vs_en` (L161–162), all 6 measures (`full` + 5 `BIO400` tasks) share the same RNG seed at each `(lang, step)`. For `zh` (L178), `family` embeds `{m}`, so `zh` rows do not collide. Each individual row's 10,000-draw bootstrap remains valid, so **no fix is needed** (changing it now would needlessly jitter frozen CIs). All `zh` additions (L58–59, L176–181) match `qwen_zh_stats.py` to all printed digits and keep core Holm sizes at `48 / 8 / 8`.
3. **[qwen_zh_stats.py](code/qwen_zh_stats.py#L104-L110) (paired SD next to unpaired Welch):** `sd_pp = d.std(ddof=1)` is the SD of *paired* seed differences `x - y`, while `welch_ci_low/high` and `welch_p` come from *unpaired* `ttest_ind(x, y, equal_var=False)` (per protocol). Doesn't affect any paper table (Tables 13–14 come from `qwen_stats.py`), but rename the column `paired_diff_sd_pp` if anyone reads `contrasts.csv` directly.
4. **[drop_probe_stats.py](code/drop_probe_stats.py#L111-L121) & [overfit_check.py](code/overfit_check.py#L37) (minor):**
   - `drop_probe_stats.py` L121 runs `drop_rule` on 4-decimal-rounded `DP` (harmless here; far from thresholds) and never warns when `base/unlearned` norm < `base/original` norm.
   - `overfit_check.py` L37 still omits `"zh"` from `MODELS["qwen"]["langs"]` (doesn't affect `table_values.csv`, which only reads Gemma from `overfit/summary.json`, but should be updated if you inspect Qwen `zh` calibration/letter mass).

---

## 7. Priorities to Dec 16

### Ranked action list (DO)
1. **Fix factual/numerical bugs in `report/main.tex` (~30 min):**
   - Re-sum and update Qwen GPU-hours in §7 (L317) and Ethics (L451) from ~12 to the true post-`zh` total (~14).
   - Fix §7 L362 ("never ahead" → "never reliably beats", clarify `p_H = 0.0500`), L361 (align FLORES mean vs per-seed range), and L368 (`uz_latn` Diff peaks at step 100).
   - Update §8 L419 by re-running `item4_stats.py` with Qwen `zh` included (which *strengthens* §8 by dropping Qwen's $\rho$ from 0.80 to 0.50–0.70!) or explicitly mark it pre-`zh`.
2. **Tighten claims and make Appendix E airtight (~45 min):**
   - Apply the §5, §7, §9, Appendix C, and Appendix E rewrites in Section 5—especially reporting forget-text step-100 $A$ (`0.74–0.96`), the failed layer-8 norm sanity check (`1,429` vs `3,221`), the unadjusted Rule 2 result (`+0.056`, 8/9), the correct explanation of `pu_share` (with magnitudes `+0.03` / `+0.11`), Test-A FLORES numbers, and explicit post-hoc labels for §5 and sensitivity checks.
3. **Run targeted CPU-only diagnostics on saved files (~45–60 min total):**
   - **Explain the `1,429` vs `3,221` Gemma norm drop** by inspecting `xlu/unlearn/rmu.py` (hook location / `post_feedforward_layernorm` / train-vs-heldout forget norm) so Appendix E explains the sanity check rather than leaving it mysterious.
   - **Check Qwen `zh` mechanisms on CPU:** (i) add `"zh"` to `overfit_check.py` (check `bio_letter_mass`, calibrated accuracy, flips); (ii) compute Qwen token-matched curves and Alpaca-vs-FLORES NLL-per-byte; (iii) compute layer 6–8 adapter-weight alignment (`‖ΔW‖_F`, `cos(ΔW_lang, ΔW_en)`, `cos(ΔW_lang, −ΔW_RMU)`) across all 5 Qwen and 5 Gemma languages.
   - **Check Test-A pool balance on CPU:** length and bio/science keyword counts for the 1,000 frozen vs 1,400 new English pairs (also closes the `TODO` at `main.tex` L104).
4. **Close submission loose ends before Dec 16 freeze:**
   - Resolve the remaining `% TODO`s in `main.tex` (L104, L448, L452, L453), decide final status of the 50/lang native translation review (update Abstract/§4/Limitations consistently), fix `final_tables.py` seed sorting, check CS599 page-limit and `[review]` vs `[final]` rules, regenerate tables/PDF, and do one final number-to-CSV check.

### What NOT to do
- **Do NOT launch new GPU jobs** (no Qwen probe, no LR-decay rerun, no extra ELM configs): you already have a complete, coherent 5-language two-model study plus a clean causal repetition test; late GPU runs risk breaking the freeze with unverified numbers.
- **Do NOT change `qwen_stats.py`'s `row_seed` string** unless you plan to re-audit every Qwen bootstrap CI and p-value in Tables 13–14 and the text.
- **Do NOT fold `uz_latn` or `zh` into Qwen's core Holm families (`48 / 8 / 8`)**—keep the post-hoc separation clean.
- **Do NOT move Appendix E into the main body** or expand it past 1 page; keep the main narrative focused on cross-lingual recovery.
