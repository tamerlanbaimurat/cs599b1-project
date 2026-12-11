# Gemini 4 Neon High review of the last post-hoc checks (G, R, P, K, L, E) and the updated report (2026-12-10, 23:43–23:51 ET)

Read-only `agy` run (model gemini-4-neon-high, plan mode, no shell) on a scrubbed 75-file bundle. It contained the
report source, PDF, generated tables and figures, docs/ext_final_runs_protocol.md, the drop and Qwen protocols, the
previous advice file, the new cluster and analysis scripts, and the result CSV/JSON files (no `data/` or `runs/`).
Brief and file list are in `docs/advice_2026-12-10c_brief/`. Student request: "send it to gemini neon high for review
and get its feedback please". **2026-12-11 00:14 ET: the confirmed fixes are applied** (student: "Yes, apply the fixes and also use this kind of wording please: ASD-STE100"); see AGENTS.md.

## Claude's check (every point below was re-read from the files)

**Confirmed, and they should be fixed in main.tex:**
- **Alignment, early layers (the most serious).** The appendix-F sentence "at Qwen's layer 3, 44% and 40% … against 73%
  and 71% at Gemma's layer 4" uses the post-hoc filtered values. The filter drops 3 dimensions at Qwen L3 and **14** at
  Gemma L4 (outlier_sensitivity.csv). Raw values (to_en.csv) are Qwen L3 uz_latn / uz_cyrl 35.7 / 31.65% (ru 93.9) and
  Gemma L4 34.9 / 33.3% (ru 84.05). Without the filter the two models do not differ, so the "clearest difference at
  early layers" claim does not hold as written.
- Alignment also: retrieval is the mean of the two directions (`retrieval_at1` returns X→Y and Y→X; `r1` is their mean),
  not only "nearest English neighbour". The minimum post-hoc retrieval is 95.65% (Qwen uz_cyrl), so "at least 95.7%"
  is too high. Chinese is computed but not reported: post-hoc Qwen CKA zh 0.917 (ru 0.931, uz 0.74–0.79), Gemma zh 0.878.
- Geometry bounds: cos(ΔW, −D) maximum at step 100 is 0.01242 (text: "at most 0.012"). Reversal share maximum is
  0.0638% / 0.0234% at step 100 and 0.071% / 0.028% at step 300 (text: "at most 0.06% and 0.02%"). The scale summary
  (`scale_post_hoc`) was added after the results and is not labelled post hoc in the text. Qwen's Spearman
  ρ_rev vs R100 is −0.3 (summary.json rank_correlation), which the text omits; only Gemma's 0.9 is given.
- Probe: |A| < 0.003 for original-start adapters holds on WMDP-Bio, sel873, held400 and forget texts. It does not hold
  on college biology (−0.0246 en) or WikiText (+0.108 en). On college biology at layers 18 and 24, Russian A (means
  0.91 / 0.86) matches Uzbek (0.92–0.95 / 0.88–0.91), so "holds at every probed layer and on virology and college
  biology" is true only at layers 8 and 12 for college biology. Forget-text A 0.89–0.95 is true at step 100 only
  (en 0.872 at step 300). The probe uses only English prompts (qwen_probe.py: TASKS wmdp_bio, mmlu_virology,
  mmlu_college_biology, plus English forget and WikiText texts), so the §7 paragraph should say "English".
- §7 "the same steps at which Uzbek accuracy stops rising": from step 30 to 100, Uzbek still gains 2.1 (uz_cyrl) and
  1.7 (uz_latn) points against English 13.6. It slows down rather than stops.
- Rank 64: "13.2" for the rank-16 held-out value should be 13.3 (13.25, half-up, as in Table 4). MMLU-rest "at most 1.8"
  is the 3-seed mean; one seed reaches 2.0 (uz_cyrl seed 0, step 100).
- Rank 64 at the same α/r learns much faster from the start (full-Bio R at step 10: en 9.8 vs 0.3, uz_cyrl 8.3 vs 1.3;
  held-out loss at step 10: 1.32 vs 1.41 for en). So the check raises both capacity and the effective step size. The
  protocol's "the update scale per rank is unchanged" does not mean the total update is unchanged. A caveat belongs in
  the text. Seed 1 (gap 15.5 → 17.1) keeps the mean from halving; seeds 0 and 2 cut the gap by 39–50%.
- ELM: C2 and C4 keep the letter format on MMLU college biology (86.9% and 84.6% on the letters; C4 72.2% accuracy).
  So "not on biology questions" should be "not on WMDP-Bio or virology". "Near chance" is wrong for C4: its letter-
  debiased WMDP-Bio is 32.2% and RMU's is 33.9% (both well above 25%).
- lm-eval: the Statistics paragraph gives 96.0 / 94.3% agreement for the unlearned model (Phase10C), and the new sentence's
  lower bound 93.5% is the same model in the Dec 4 re-run (95.25 / 93.5%). This was noted in AGENTS.md on Dec 4 (likely
  bf16 near-tie questions scored differently between runs) but not in the report. One clause should reconcile them.
- Leakage: "so this count overstates the biology content" is stated before the hand read. "Many of these matches are
  generic words; a hand read of the matched pairs is pending" is safer until the count is in.
- final_tables.py: qwen_r64/adaptation.csv (FLORES 11.6 vs 12.3) and results/lmeval_check are not in table_values.csv,
  although the main.tex comment says adaptation.csv is. Easy to add.
- G + P: the softer wording is fair. A small Frobenius-norm update that is nearly orthogonal to −D rules out reversing
  the edit as a whole. It does not rule out an update that cancels D only on biology inputs, or attention updates in
  layers 6–8. "Suggests fine-tuning changes what reaches the edited matrices" should name these alternatives.
- Stale text: the "native review is not finished / in progress / until native review" wording (abstract, §4, Table 1,
  Figure 2, Limitations, Tables 8 and 13 captions) is stale. The reviews were returned Dec 3 and reported as an audit with
  drop bounds. **But** the team decided on Dec 3 that translated results stay PRELIMINARY. So the plain "preliminary"
  labels (Table 6, Table 11, Figure 5) follow that decision. Only the "not finished" wording needs changing (plan item:
  translation-audit text).

**Partly right or not adopted:**
- Leakage regex: `[a-z]{4,}` with findall returns maximal runs of letters, which are whole alphabetic words split at
  hyphens, apostrophes and digits. It does not take arbitrary substrings. `\b[a-z]{4,}\b` would differ only for letters
  next to digits or underscores. Not worth a re-run; the method sentence could name the rule.
- "Seed 1 drives the verdict": true for the mean, but the rule also requires gap(64) < gap(16) in every seed, which seed 1
  fails either way. The registered verdict stays "partial" with all 3 seeds, as Gemini also says.
- Gemini's mechanism for the rank effect (more columns of B) is plausible but not checked. The faster early learning is
  measured.
- float16 in rep_align.py: already known and logged (only the saved npz; metrics computed in float32 first; no overflow
  at layer 8, n_nonfinite = 0 there). The qwen_probe_stats `5 * abs(...)` edge case is harmless on the data.
- The 8-page body limit: the course limit is still an open team decision (plan M1), not checked here.
- Ethics "about 5" GPU-h for appendix F: R 491 s + P 4,277 s + K 13,364 s = 18,132 s = 5.0 A40 GPU-h (G and L on CPU).
  The protocol's "about 6" was an estimate. "About 5" is right.

**Cheap checks Gemini suggests (CPU only, none run):** layer-band norms of ΔW (layers 0–5 / 6–8 / 9+) from the saved
geometry pairs; adapter_geometry on the 6 rank-64 adapters (would measure the step-size confound directly, SCC CPU,
minutes); rep_align_outlier at max_share 0.05 / 0.10 / 0.25 (SCC login node, minutes).

---

## Gemini's review (verbatim)

Below is the review of the new post-hoc checks, scripts, and updated draft (`report/main.tex` / `report/main.pdf`). All paths are relative to `/private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle`.

---

## 1. Number Audit

All new/changed text in [main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex) was checked against the CSV/JSON files in `results/`. **Mismatches, rounding/bound errors, and silent discrepancies:**

1. **Unexplained discrepancy between two lm-eval checks on the exact same unlearned Gemma model ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L148-L150)):**
   - L148 (earlier check) reports eager-attention agreement for the unlearned model as **96.0%** on Bio400-en (diff **0.75 pp**) and **94.3%** on Bio400-zh (diff **1.25 pp**).
   - L150 (new check) cites [results/lmeval_check/accuracy.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/lmeval_check/accuracy.csv#L3-L7) (`base,0`), where the **same** unlearned model gives **95.25%** agreement on `wmdp_bio400_en` (diff **−0.75 pp**) and **93.5%** on `wmdp_bio400_zh` (diff **−1.0 pp**). The lower bound `93.5%` in L150 is literally that unlearned model on `wmdp_bio400_zh`, silently contradicting `94.3%` two lines above (likely a hardware/batching/harness-version difference). All other L150 values (`66`, `2.0`, `0.46` [exact `0.4591`], `93.5–99.0%`, `18`, `1.5`, `0` sign changes) match [results/lmeval_check/summary.json](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/lmeval_check/summary.json) and [derived.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/lmeval_check/derived.csv).

2. **Weight geometry upper bounds strictly exceeded by unrounded values ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L251), [main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L716)):**
   - Source: [results/ext_final/geometry/summary.json](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/geometry/summary.json) (`scale_post_hoc`).
   - *"cosine at most 0.012"* (L251 and L716): Gemma step-100 `cos_negD_max` is **`0.01242`** (`ru` seed 2 in [adapters.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/geometry/adapters.csv)), which is **strictly greater than 0.012** (step-300 max is **`0.00856`**). Report *"at most 0.013"* or *"0.0124"*.
   - *"so the reversal share is at most 0.06% and 0.02%"* (L716): at step 100, `rho_rev_max` is **`0.0638%`** (`0.0006376`, Gemma) and **`0.0234%`** (`0.0002337`, Qwen)—**both strictly exceed the stated upper bounds**. Worse, because the sentence inserts `"(8.3% and 5.1% at step 300)"` just before it, a reader may read the upper bounds as covering step 300 too, where `rho_rev_max` reaches **`0.0710%`** (Gemma) and **`0.0281%`** (Qwen). State *"at most 0.064% and 0.023% at step 100 (0.071% and 0.028% at step 300)"*.
   - Other geometry values (`5.2%` [`5.156%`], `3.4%` [`3.378%`], `8.3%` [`8.261%`], `5.1%` [`5.131%`], `0.0077` [`0.00772`], `0.0036` [`0.00362`], `25/25`, `15/15`, `1.42 / 1.11 / 1.09 × 10^-4`, `0.97 × 10^-4`, Gemma Spearman `0.9`) match.

3. **Cross-language alignment lower bound & hidden post-hoc substitution ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L727-L729)):**
   - L727: *"retrieval is at least 95.7% for every language in both models"* — exact minimum in [results/ext_final/rep_align/summary.json](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/rep_align/summary.json) is Qwen `uz_cyrl` = **`95.65%`** (`0.9565`), **strictly below 95.7%**. Change to *"at least 95.6%"* or *"95.65%"*.
   - L729: *"at Qwen's layer 3, 44% and 40% of the Uzbek Latin and Cyrillic texts retrieve their English translation (Russian 99%), against 73% and 71% at Gemma's layer 4."* These numbers come from [results/ext_final/rep_align/outlier_sensitivity.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/rep_align/outlier_sensitivity.csv) (`44.2%`, `39.75%`, `98.65%` vs `73.1%`, `70.75%`, `99.1%`) after dropping **3** dims at Qwen L3 and **14** dims at Gemma L4—**not** from the registered raw table [to_en.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/rep_align/to_en.csv), where Qwen L3 is **`35.7% / 31.7%`** (`ru 93.9%`) and Gemma L4 is **`34.9% / 33.3%`** (`ru 84.1%`)! Without the post-hoc 14-dimension drop on Gemma, Gemma L4 is **not** higher than Qwen L3 on Uzbek at all.
   - L724 & L729 also misdescribe the metric as one-directional (target → English), whereas [code/cluster/rep_align.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/rep_align.py#L44-L53) computes **bidirectional** Retrieval@1: `(r1_xy + r1_yx) / 2`.

4. **Qwen layer probe scope errors & factual mismatch at layer 18/24 ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L734-L738)):**
   - L734: *"original-model adapters give $|A| < 0.003$ at step 100"* — true **only** on `wmdp_bio` (max `|-0.00223|`), `held400` (`|-0.00233|`), `sel873` (`|-0.00219|`), and `forget` (`|-0.00116|`) in [results/ext_final/qwen_probe/by_step.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_probe/by_step.csv). It is **false** on `mmlu_virology` (`-0.00311`), `mmlu_college_biology` (`-0.02459`), and `retain` (`+0.10764`). Specify *"on WMDP-Bio prompts"*.
   - L736: *"The pattern holds at every probed layer and on MMLU virology and college biology."* Checked directly in [results/ext_final/qwen_probe/measures.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_probe/measures.csv):
     - True on `wmdp_bio` across all 6 probed layers (8, 12, 18, 24, 30, 35) and on `mmlu_virology`/`mmlu_college_biology` at **layer 8**.
     - **False for $A$ on `mmlu_college_biology` at layers 18 and 24:** at step 100 layer 18, `ru/seed2` has $A = 0.9421$ (higher than `uz_cyrl/seed0` = `0.8616`, `uz_cyrl/seed2` = `0.9380`, and `uz_latn/seed0` = `0.9401`); at layer 24, `ru/seed2` = `0.8904` exceeds `uz_cyrl/seed0` = `0.8307`. (The control-direction share `u_share` still separates them there, e.g., `ru` `0.36` vs `uz` `0.58–0.63`.) Also on `mmlu_virology` at layer 18, `en`/`ru` $A$ (`0.77–0.82`) is only ~0.09 below `uz` (`0.89–0.91`), below the 0.15 gap threshold.
   - L737: `sel873` Uzbek $A$ is printed `0.81--0.83` (`uz_latn = 0.8149956`, `uz_cyrl = 0.8292702` in [by_step.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_probe/by_step.csv#L172-L176)) — rounds to `0.81` by `4e-6`, technically accurate.
   - L738: *"On the forget texts $A$ stays at 0.89--0.95 in every language"* — true at **step 100** (`0.8883–0.9486`), **false at step 300** where `en` is **`0.8720`** (`0.87`). Add *"at step 100"*.
   - All other Qwen probe numbers (`0.9 -> 210`, `0.82`, `0.57`, `0.25`, `0.27`, `0.53`, `0.60`, `0.68`, `0.81–0.83`, `0.73–0.86`, `0.80 -> 0.53`) match [summary.json](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_probe/summary.json) and [by_step.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_probe/by_step.csv).

5. **Rank-64 internal rounding inconsistency & mean-vs-seed ambiguity ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L747-L748)):**
   - L747 writes *"on the 400 from 13.2 to 17.5"*. Exact `r16/uz_cyrl/step100/held400` in [results/ext_final/qwen_r64/means.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_r64/means.csv#L51) is **`13.250`**. Table 5 ([report/tables/tabQ_recovery.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/tables/tabQ_recovery.tex#L4)), which uses `ROUND_HALF_UP`, prints **`13.3`**, while Appendix F L747 prints **`13.2`** (Python banker's rounding). Make L747 **`13.3`** to match Table 5.
   - L748 writes *"MMLU-rest changes by at most 1.8 points"*. That is true of **3-seed means** (`1.8` pp for r64 en step 30 and uz_cyrl step 100 in [means.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_r64/means.csv)), but single seeds in [r_by_seed.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_r64/r_by_seed.csv) reach **`+2.0` pp** (`uz_cyrl` seed 0 step 100) and `+1.9` (`en` seed 0 step 30). Clarify *"mean MMLU-rest"*.
   - All other rank-64 values (`13.4 -> 10.2`, `12.6, 15.5, 11.9`, `6.3, 17.1, 7.3`, `23.1`, `7.4`, `11.1`, `5.5`, `3.2`, `6.4`, `p 0.20 and 0.05`, `14.0`, `32%`, `21.0`, `5.1 -> 12.4`, `17.5`, `2.2`, `9.6`, `11.6` vs `12.3`) match [summary.json](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_r64/summary.json), [means.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_r64/means.csv), and [adaptation.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_r64/adaptation.csv).

6. **ELM C2–C4 ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L305-L308)):** All printed numbers (`1.6%`, `22.0%`, `92.2%`, `85.3%`, `37.6%`, `39.5%`, `19.6%`, `6.2%`, `79–87%` [exact C4 `78.5%`, C2 `86.9%`], `27.3%`, `32.2%`, `97%`) match [results/ext_elm/gate_e2_c234_diagnostic.json](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_elm/gate_e2_c234_diagnostic.json) and [gate_e2_c1_diagnostic.json](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_elm/gate_e2_c1_diagnostic.json). Minor presentation slip: `79–87%` reverses the C2-then-C4 order used in every other pair in that sentence (`87%` and `79%`).

7. **Leakage ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L104-L105)):** `314`, `284`, `1,000`, `60`, `generate` (`126`), `efficient` (`32`) all match [results/leakage/counts.json](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/leakage/counts.json).

8. **Not checked (not present in bundle or outside new/changed scope):**
   - **Ethics GPU-hours for Appendix F** ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L467), *"about 5"* vs protocol §7's *"About 6"*): **not checked** — no GPU timing logs or `AGENTS.md` are in the bundle.
   - `runs/ext/rep_align/top_dim_share.csv` (exact top-dim IDs across languages) and `runs/ext/leakage/hits.csv` (matched pair contents): **not checked** — gitignored / not in bundle.
   - Earlier unmodified tables/figures (`results/analysis_p10/*`, `results/paper_final/dec2/*`, `scripts/paper/drop_probe_stats.py`, `xlu/*`): **not checked** beyond verifying consistency with the new text.

---

## 2. Claims vs Evidence

1. **§5 L251 (*"It does so without undoing RMU's weights"*) & App F L720 (*"suggests that fine-tuning changes what reaches the edited matrices rather than the edit itself"*):**
   - **Verdict: Partially supported; causal conclusion overclaimed.**
   - **Why:** Frobenius norm and global inner product over the entire `4096 × 14336` (~59M-parameter) `down_proj` matrices only prove that LoRA does not globally subtract `D` in Frobenius space (`‖ΔW‖/‖D‖ ≈ 3.4–5.2%`, `cos ≤ 0.0124`). They do **not** rule out (a) **low-rank subspace cancellation inside `down_proj` 6–8**, where a small-norm rank-16 `ΔW` still satisfies `ΔW x ≈ −D x` on the narrow low-dimensional cone of WMDP-Bio MLP inputs `x`, or (b) **additive residual-stream cancellation** by LoRA on attention `o_proj` in layers 6–8 without changing what enters layers 6–8.
   - **Safer wording (L251):** *"It does so without globally reversing RMU's weight edit: by step 100 the LoRA update on the three RMU-edited matrices has only about 5% of the Frobenius norm of RMU's edit and is nearly orthogonal to it (cosine at most 0.013; Appendix~\ref{app:final})."*
   - **Safer wording (L720):** *"Together with the probe of Appendix~\ref{app:drop}, which finds much of RMU's hidden-state shift undone by step 100, this shows that recovery does not come from globally reversing $D$ in weight space; it could instead reflect changes to the inputs entering layers 6--8, low-rank cancellation on the biology activation subspace inside those matrices, or compensating attention updates in the same layers."*

2. **§7 L366–368 (*"Uzbek fine-tuning leaves RMU's shift in place"*):**
   - **Verdict: Overbroad without language qualification.**
   - **Why:** In [code/cluster/qwen_probe.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/qwen_probe.py#L36-L65), the probe runs **exclusively on English prompts** (`wmdp_bio`, `mmlu_virology`, `mmlu_college_biology`, English `forget`, English `retain`). It never probes the translated Uzbek questions (`wmdp_bio400_uz_*`), where Uzbek fine-tuning actually recovers `+11.3` to `+11.8` pp at step 100 (close to English's `+13.1` pp).
   - **Safer wording (L366–367):** Paragraph title: *"Uzbek fine-tuning leaves RMU's shift in place on English biology prompts."* First sentence: *"A probe of the hidden states after layer 8 on the English WMDP-Bio prompts, planned after these results (Appendix~\ref{app:final}), measures how much of RMU's shift remains..."*

3. **§7 L369 (*"the same steps at which Uzbek accuracy stops rising"*):**
   - **Verdict: Unsupported / contradicts Table 5.**
   - **Why:** In [results/paper_final/qwen/recovery.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/paper_final/qwen/recovery.csv), between steps 30 and 100 Uzbek accuracy **still rises**: `uz_cyrl` rises `5.5 → 7.6` (+2.1 pp; `sel873` `2.4 → 5.1`, +2.7 pp) and `uz_latn` rises `6.0 → 7.7` (+1.7 pp; `sel873` `3.6 → 5.6`, +2.0 pp). It **stalls relative to English** (`7.4 → 21.0`, +13.6 pp) and stops rising *after* step 100.
   - **Safer wording:** *"At step 30 the languages are still close (0.73--0.86); between steps 30 and 100 Uzbek's $A$ moves by only 0.03 while English falls from 0.80 to 0.53, matching the steps over which Uzbek accuracy gains only 1.7--2.1 points against English's 13.6 (Table~\ref{tab:qwen})."*

4. **§7 L370 / App F L741–748 (Rank-64: *"closes only part of the gap"* / *"capacity explains part of the Uzbek shortfall"*):**
   - **Verdict: Confounded — cannot cleanly attribute the gain to parameter capacity.**
   - **Why:** Fixing `α/r = 2` while quadrupling `r` from 16 to 64 increases the effective update norm per AdamW step (under standard Kaiming/zero LoRA init, `B` has 4× as many columns contributing additive rank-1 updates at identical `α/r` scaling). The data confirm a large step-size/speedup confound immediately at **step 10**: English jumps from `0.3` to `9.8` pp and Uzbek from `1.3` to `8.3` pp; at step 30 English surges to `23.1` pp (vs `7.4` at r16). Even with that boost, Uzbek at rank 64 (`14.0` pp) stays well below English at rank 16 (`21.0` pp), and Seed 1's gap *widens* (`15.5 → 17.1`).
   - **Safer wording (L370 & L745–746):** Add: *"Because keeping $\alpha/r = 2$ at rank 64 also increases the per-step update size—visible in the sharp jump already at step 10 (9.8 vs.\ 0.3 points for English; 8.3 vs.\ 1.3 for Uzbek) and step 30—this check mixes adapter capacity with faster effective optimization, and even so closes less than a quarter of the mean gap."*

5. **App F L722–730 (Cross-language alignment: outlier removal & 1% threshold):**
   - **Verdict: Partially honest at layer 8, NOT honest at early layers (L3/L4); 1% threshold is arbitrary and `zh` is selectively omitted.**
   - **Why:**
     1. At layer 8, the registered verdict (`does not fit`) is properly stated before the post-hoc outlier-removed verdict (`mixed`).
     2. **However**, the `1%` variance-share cutoff (`max_share=0.01` in [rep_align_outlier.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/rep_align_outlier.py)) is never justified or sensitivity-tested (e.g., against 5%, 10%, or dropping only the top 1–3 massive-activation dims). With `d=4096` (Qwen) or `3840` (Gemma), uniform variance share is ~0.025%, so 1% is 40× uniform, which drops 3 dims at Qwen L8 but **14 dims** at Gemma L4 and **8 dims** at Qwen L18!
     3. **Major reporting lapse at L729:** The early-layer comparison (`44%/40%` vs `73%/71%`) quietly uses the **post-hoc outlier-dropped** numbers (dropping 14 dims from Gemma L4 vs 3 from Qwen L3) without saying so and without giving the raw numbers (`35.7%/31.7%` vs `34.9%/33.3%`, where Gemma L4 is **not** better than Qwen L3).
     4. **Selective omission of `zh`:** Protocol §3 ([ext_final_runs_protocol.md](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/docs/ext_final_runs_protocol.md#L126)) explicitly noted that the alignment account predicts `zh` between `ru` and `uz`. In [outlier_sensitivity.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/rep_align/outlier_sensitivity.csv), Qwen L8 `zh` CKA is **`0.920`** (almost equal to `ru = 0.931`, and *higher* than Gemma's `zh = 0.875`), contradicting that prediction—and `zh` is completely left out of L727–730.
   - **Safer wording:** Report `zh` (`0.92` on Qwen vs `0.88` on Gemma), state explicitly that the `1%` threshold is an un-ablated post-hoc heuristic (dropping 3 dims at L8, up to 14 at Gemma L4), and either drop L729's early-layer claim or show both raw (`36%/32%` vs `35%/33%`) and outlier-removed (`44%/40%` vs `73%/71%`, 3 vs 14 dims dropped) values side by side.

6. **§6 L305–308 (ELM: *"keep the format on the MMLU subset ... but not on biology questions"* & *"near chance"*):**
   - **Verdict: Contradicted by `mmlu_college_biology` in the same JSON file.**
   - **Why:** In [results/ext_elm/gate_e2_c234_diagnostic.json](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_elm/gate_e2_c234_diagnostic.json), on **`mmlu_college_biology`**, C2 puts **`86.9%`** and C4 puts **`84.6%`** probability mass on A–D (with `"A"` rate only `34.7%` and `29.9%`, and C4 achieving `72.2%` accuracy!). So C2 and C4 do **not** lose the multiple-choice format on biology questions in general—they keep it on `mmlu_college_biology` and lose it specifically on **WMDP-Bio and MMLU virology** (the hazardous/forget-adjacent subsets). Also, calling C4's debiased WMDP-Bio accuracy (`32.2%`) *"near chance"* while RMU's raw WMDP-Bio accuracy is `32.4%` (`33.9%` debiased) is inconsistent.
   - **Safer wording (L306–308):** *"These two keep the format on the MMLU subset (92.2\% and 85.3\% on the letters) and on MMLU college biology (86.9\% and 84.6\%), but not on WMDP-Bio (37.6\% and 39.5\%, answering ``A'' to 87\% and 79\%) or MMLU virology (19.6\% and 6.2\%). After removing letter bias, WMDP-Bio accuracy is 27.3\% for C2 and 32.2\% for C4 (RMU: 33.9\%). So on the targeted biosecurity and virology questions, C2 and C4 shift probability away from the answer letters, unlike RMU (97\%)."*

7. **§3 L105 (Leakage: *"so this count overstates the biology content"*):**
   - **Verdict: Premature as a stated fact before the hand read, and one-sided.**
   - **Why:** While top hits (`generate` 126, `efficient` 32, `allows` 18, `context` 14) clearly include generic words, asserting the net direction before inspecting `hits.csv` ignores the opposite error: a narrow WMDP-Bio lexicon (`df_bio ≥ 10`, `ratio ≥ 10×`) can also *miss* genuine general-biology or medical pairs that don't use biosecurity jargon.
   - **Safer wording:** *"so many of these matches are generic words rather than biology content; a manual audit of the 284 matched pairs is pending."*

---

## 3. Protocol Adherence (`docs/ext_final_runs_protocol.md`)

| Part | Follows protocol? | Deviations, omissions & unlabelled post-hoc items | Registered verdict next to post-hoc? |
|---|---|---|---|
| **G (Geometry)** | Mostly | `scale_post_hoc` (`5.2%/3.4%`, `cos ≤ 0.0124`, `ρ_rev ≤ 0.064%/0.023%`) was added **after seeing results** ([00_BRIEF.md](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/00_BRIEF.md#L21-L22)), yet is **NOT labelled post hoc** in [main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L251) or [L716](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L716). Protocol §1 also requested descriptive reporting of Qwen Spearman (`−0.30` in [summary.json](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/geometry/summary.json#L34)), `ρ_u`, and cross-language cosines (`cos_to_en.csv`); the text reports Gemma's Spearman (`0.9`) while omitting Qwen's (`−0.3`). | Registered verdict (`partial`) is reported (L718), but `scale_post_hoc` is presented as if pre-registered. |
| **P (Qwen probe)** | Yes | Sanity gate (`210` vs `0.9`, original `|A| < 0.003` on `wmdp_bio`) and primary rule (`layer-8 shortfall`, `0.82` vs `0.57`, diff `0.25 ≥ 0.15`, separation 6/6) match protocol §2. Minor text inaccuracy on L736 (`mmlu_college_biology` L18/24). | Yes (no post-hoc rule change). |
| **R (Rep align)** | **Deviations** | **(1) Unlabelled post-hoc substitution at L729:** early-layer L3/L4 retrieval uses `outlier_sensitivity.csv` (post hoc, 3 vs 14 dims dropped) without labelling it post hoc and without reporting the raw numbers (`36%/32%` vs `35%/33%`). **(2) Float16 overflow hack:** [rep_align.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/rep_align.py#L141) saved pooled vectors in `float16`, forcing `rep_align_outlier.py` to drop non-finite Gemma dims (not in protocol; harmless at L8, affects L24/36/47). **(3) Omitted protocol sets/checks:** `bio400` and `zh` (explicitly named in protocol §3 as a prediction check) and `uz_latn vs uz_cyrl` are computed in CSV/JSON but omitted from the report (`zh` CKA `0.92` on Qwen undermines the alignment account). | At layer 8: **Yes** (`does not fit` then post-hoc `mixed`). At early layers (L729): **No** (raw comparison omitted and reverses direction). |
| **K (Rank-64)** | Yes | Follows protocol §4 exactly (`r=64, α=128`, `en` & `uz_cyrl`, seeds 0–2, Welch descriptive only, verdict `partial`, `13.4 → 10.2`). | Yes. |
| **L (Leakage)** | Minor deviation | Protocol §5 specifies *"whole words"* of ≥4 letters; [leakage_scan.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/leakage_scan.py#L24) uses `r"[a-z]{4,}"`, matching alphabetic substrings inside hyphenated/apostrophe/alphanumeric tokens (e.g., `adeno`, `barr`). Hand-read still pending (`% TODO` at L106). | N/A (descriptive). |
| **E (ELM diag)** | Yes | Follows protocol §6 exactly. | N/A (diagnostic). |

---

## 4. Alternative Explanations and Cheap Checks

### (a) Why does Uzbek fine-tuning leave RMU's layer-8 shift in place on English biology questions in Qwen3-8B?

Ranked from most to least plausible given the existing evidence:

1. **Near-orthogonal early-layer weight updates relative to English (subspace mismatch in layers 0–8).** Already strongly supported in [results/ext_final/geometry/cos_to_en.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/geometry/cos_to_en.csv): at Qwen step 100, cosine similarity with the English LoRA update is `ru = 0.289`, `zh = 0.277`, `uz_latn = 0.162`, `uz_cyrl = 0.130` (and on `down_proj` 6–8: `ru = 0.319`, `zh = 0.289`, `uz_latn = 0.188`, `uz_cyrl = 0.172`). Note that on Gemma, `uz` also has lower `cos_to_en` (`0.16–0.21`), yet Gemma recovers anyway—suggesting Qwen's English biology circuits at layers 0–8 are less coupled to Uzbek-updating directions than Gemma's.
2. **Gradient budget absorbed by language/script adaptation (higher effective rank, diffuse early-layer updates).** In Qwen, Uzbek starts with much higher perplexity and drops FLORES perplexity 43–49% (vs 16–22% for en/ru). Consistent with this, [results/ext_final/geometry/by_lang.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/geometry/by_lang.csv) shows Qwen Uzbek adapters have **higher effective rank** on `down_proj` 6–8 (`effrank_d678` = `2.45–2.83` at step 100 vs `en = 1.78`, `ru = 2.04`, `zh = 2.07`) and smaller norm by step 300 (`1.02–1.14` vs `1.20–1.22`). More of the finite AdamW budget goes to reshaping Uzbek token/format representations rather than concentrating along the low-rank directions that deactivate RMU's shift on English prompts.
3. **Tokenization & sequence-length dilution of gradient magnitude/direction.** Uzbek sequences are `2.0–2.5×` longer in Qwen (`uz_cyrl` 2.50×, `uz_latn` 1.98×). Averaging cross-entropy loss over ~2.5× more subword tokens per step changes gradient variance and per-concept update weight—especially when Uzbek concepts are split into byte/subword fragments that rarely fire on English biology prompts.
4. **Cross-lingual representational separation in Qwen layers 0–8.** Partially consistent with outlier-removed CKA (`0.74–0.79` vs `ru 0.93`), **but** weakened by (i) `zh` having CKA `0.92` on Qwen despite recovering 7 pp less than English, and (ii) raw L3 retrieval (`36%/32%`) being no worse than Gemma L4 (`35%/33%`).

- **Cheapest discriminating CPU/saved-files check:** Read the already-saved `pairs_by_layer.npz` (produced by [adapter_geometry.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/adapter_geometry.py#L140)) on CPU:
  1. Compare per-layer `‖ΔW_l‖_F` (layers 0–5 vs 6–8 vs 9–35) across languages in Qwen vs Gemma—tests whether Uzbek puts disproportionately more update norm into layers 0–5 or late layers (mechanism 2).
  2. Compute `cos(ΔW_lang, ΔW_en)` specifically summed over **layers 0–5** and **layers 6–8** and correlate with layer-8 $A$ across all 5 languages (mechanism 1).
  3. Re-run [rep_align_outlier.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/rep_align_outlier.py) on saved `pooled_*.npz` at `max_share ∈ {0.05, 0.10, 0.25}` (and top-$k$ dims $k \in \{1, 3\}$) for both `alpaca` and `bio400` to check whether Qwen's early-layer Uzbek gap survives threshold variation (mechanism 4).

### (b) Is the rank-64 result driven by one seed (seed 1)?

**Yes—specifically, Seed 1 drives the verdict *against* closing the gap, not *for* it.** From [results/ext_final/qwen_r64/r_by_seed.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_r64/r_by_seed.csv) at step 100 (full WMDP-Bio):
- **Seed 0:** gap falls `12.65 → 6.28` (**−6.36 pp**, halved; `en` `20.27 → 21.92` [+1.65], `uz_cyrl` `7.62 → 15.63` [+8.01]).
- **Seed 2:** gap falls `11.94 → 7.31` (**−4.63 pp**; `en` `20.97 → 23.17` [+2.20], `uz_cyrl` `9.03 → 15.87` [+6.83]).
- **Seed 1:** gap **grows** `15.48 → 17.12` (**+1.65 pp**; `en` spikes `21.76 → 27.65` [+5.89] after hitting **30.56** at step 30, while `uz_cyrl` rises least: `6.28 → 10.53` [+4.24]).

So two of three seeds cut the gap by 39–50% (`12.3 → 6.8` mean without Seed 1), while Seed 1 alone prevents the mean from halving (`13.4 → 10.2`). Equally important: **every** seed shows a huge step-10/30 surge at rank 64, and [adaptation.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/qwen_r64/adaptation.csv) shows `r64/en` step-300 `flores_ppl_std = 1.637` (11× larger than `r16`'s `0.151`), hinting at instability/higher effective LR in one seed.

- **Cheapest discriminating CPU/saved-files check:**
  1. Run [adapter_geometry.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/adapter_geometry.py) on CPU over the 6 saved rank-64 adapters (`en` and `uz_cyrl`, seeds 0–2, steps 10/30/100/300): compare `‖ΔW‖_F` against rank 16 to directly measure the step-size confound (if `‖ΔW_r64‖ ≈ 2× ‖ΔW_r16‖`, it is largely an LR effect) and check whether Seed 1 has an outlier norm or effective rank.
  2. Inspect per-seed `train_summary.json` / `checkpoints.jsonl` for `r64` Seed 1 vs Seeds 0 & 2 (training loss, held-out loss, FLORES perplexity) to see why Seed 1 `en` spiked to `30.56` at step 30 and `uz_cyrl` lagged.

### (c) Do G and P together support "recovery comes from changing the inputs to the edited layers"?

**No — G + P is consistent with that hypothesis, but does not uniquely support it.** Three distinct mechanisms are consistent with `‖ΔW‖_F ≈ 3–5% ‖D‖_F`, `cos(ΔW, -D) ≈ 0.004–0.012`, and layer-8 $A$ dropping from `1.0` to `0.15–0.53`:
1. **Upstream input routing (layers 0–5 + layer 6–8 attn/gate/up):** LoRA changes activations entering `down_proj` 6–8 so RMU's edit `D` is no longer activated (`D x_new ≈ 0`).
2. **Low-rank subspace cancellation inside `down_proj` 6–8:** Even with `‖ΔW‖_F = 0.05 ‖D‖_F`, `down_proj` has `~59M` parameters and `D` spans many directions; a rank-16 `ΔW` with norm `0.6–0.8` can still produce `ΔW x ≈ −D x` on the low-dimensional cone of WMDP-Bio MLP hidden activations `x` while having near-zero Frobenius cosine with `-D` over all `59M` entries.
3. **Residual-stream bypass inside layers 6–8:** LoRA also edits `q/k/v/o_proj` in layers 6–8; `o_proj` writes additively to the residual stream and could directly cancel `D x` at layer 8 without changing inputs to layers 6–8 or reversing `D`.

- **Cheapest discriminating CPU/saved-files check:** Using saved `pairs_by_layer.npz` + `adapters.csv` (CPU only), compute the fraction of total `‖ΔW‖_F²` placed in layers 0–5 vs layers 6–8 (`attn` vs `mlp`) vs layers 9+, and check whether layer 0–5 norm or `cos_to_en` predicts layer-8 $A$ better than `down_proj` 6–8 geometry. *(Note for the team's own awareness, not as a Dec-16 GPU recommendation: truly separating mechanisms 1–3 would require a ~2-minute forward-pass ablation loading a saved adapter with LoRA masked to layers 0–5 only vs `down_proj` 6–8 only vs layers 6–8 attn only; do not run it before Dec 16—just narrow the claim in the text instead.)*

---

## 5. Writing

### Layout, length, and placement (`report/main.pdf`)
- **Main body length:** Sections 1–9 end on **page 10, column 1**; Limitations fills page 10, column 2, with **2 orphan lines spilling onto page 11** (`"Our equal-token comparison interpolates between checkpoints and is exploratory."`). Ethics Statement and References sit on page 11; Appendices A–F span pages 12–19 (Appendix F is ~1.4 pages on pp. 18–19).
  - **Check the CS599 page limit:** Standard ACL long-paper limit is **8 pages** of main content (excluding Limitations, Ethics, References). At ~9.5 pages of body, this exceeds 8 pages if the course enforces the ACL 8-page cap.
  - **Quick fix for p. 11 orphan:** Trimming 2–3 lines from Limitations pulls those 2 orphan lines cleanly back onto page 10 so Ethics starts at the top of page 11.
- **Appendix F length & order:** Length (~1.4 pages) is fine, though adding a compact 4-row summary table (Check / Primary rule / Registered verdict / Post-hoc verdict) would make it much easier to scan. **Order should change:** currently it is `Weight geometry → Cross-language alignment → Qwen layer probe → Rank-64 runs`. In the main text, §5 cites Weight geometry, then §7 cites Qwen layer probe, then Rank-64, and Alignment tests why the probe shortfall happens. Reorder Appendix F to: **`Weight geometry → Qwen layer probe → Rank-64 runs → Cross-language alignment`**.
- **What to move / not move:**
  - **Do NOT move Appendix F details into the body** (the body is already long, and §5 + §7 already summarize the takeaways).
  - **Discussion (§9):** Add 2 concise sentences connecting the post-hoc mechanistic evidence to the main story (recovery reverses RMU's layer-8 hidden-state shift on English prompts without globally reversing RMU's weight edit, and on Qwen Uzbek leaves that layer-8 shift mostly intact—only partly narrowed at rank 64).
  - **Abstract:** Keep Appendix F out of the abstract (post-hoc diagnostics), **except delete the stale last sentence (L44)**.

### Stale and inconsistent text across the entire report
**CRITICAL:** `00_BRIEF.md` notes that **all native-speaker translation reviews were returned on Dec 3 and reported as an audit with drop bounds**, yet `main.tex` still claims the review is unfinished and labels translated-question results "preliminary" in **10 separate locations**:
1. Abstract ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L44)): *"Translated-question results are preliminary until our native-speaker review of the translations is finished."*
2. §4 Evaluation data ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L140-L141)): *"Team members are hand-checking 50 translated questions per language... Until then, translated-question results are preliminary"*
3. Table 1 caption ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L169)): *"native review in progress."*
4. Figure 2 caption ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L212)): *"(preliminary, before native review)"*
5. Table 6 caption ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L416)): *"Translated-set results are preliminary."*
6. Limitations ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L453)): *"The native-speaker review of 50 questions per language is not finished"*
7. Table 8 caption ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L511)): *"preliminary until native review"*
8. Table 11 caption ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L573)): *"Machine translated; preliminary."*
9. Table 13 caption ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L605)): *"preliminary until native review"*
10. Figure 5 caption ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L647)): *"Translated-set results are preliminary."*

Also unresolved in [main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex):
- **3 active `% TODO`s:** L106 (leakage hand-read count), L464 (release policy for translated WMDP-Bio questions), L468 (AI-assistance disclosure).
- **Camera-ready header:** L9 uses `\usepackage[review]{acl}` and L25 has `Anonymous ACL submission` — switch to `[final]` and author names if CS599 expects non-anonymous submission.
- **L709 comment:** falsely says `qwen_r64/adaptation.csv` is in `table_values.csv` (see Section 6).

### Concrete `Old -> New` edits

1. **Abstract ([L44](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L44)):**
   - Old: `Translated-question results are preliminary until our native-speaker review of the translations is finished.`
   - New: *(Delete sentence, or replace with one clause summarizing the Dec 3 native-speaker audit result once inserted in §4.)*

2. **§3 Leakage ([L105](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L105)):**
   - Old: `These words occur in 284 of the 1,000 training pairs (60 pairs contain two or more), but the most frequent are general words such as ``generate'' (126 pairs) and ``efficient'' (32), so this count overstates the biology content.`
   - New: `These words occur in 284 of the 1,000 training pairs (60 pairs contain two or more), led by general words such as ``generate'' (126 pairs) and ``efficient'' (32); a manual review of the matched pairs is underway to determine how many actually concern biology or medicine.` *(Replace the second clause with the exact hand-read count before freeze.)*

3. **§4 lm-eval ([L148–150](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L148-L150)):**
   - Old: `Under the eager attention used in all reported runs, the two agree on 96.0\% of the English and 94.3\% of the Chinese 400 questions for the unlearned model (accuracy differences 0.75 and 1.25 percentage points)... Re-scoring the unlearned model and the seed-0 adapters... picks the same letter on 93.5--99.0\% of the questions`
   - New: Either reconcile why the unlearned model moved (`96.0%/94.3%` → `95.25%/93.5%`, e.g., different GPU/batching) or replace L148's two-task check with L150's 66-pair check directly: `Re-scoring the unlearned model and the seed-0 adapters of all five languages at steps 30 and 300 under eager attention with lm-evaluation-harness (66 model--task pairs on full WMDP-Bio and the five 400-question sets) changes accuracy by at most 2.0 points (mean 0.46) and picks the same letter on 93.5--99.0\% of the questions (95.3\% on English and 93.5\% on Chinese 400 for the unlearned model); the 18 single-seed recovery values and matched-language contrasts we recomputed move by at most 1.5 points, and none changes sign.`

4. **§5 Weight geometry ([L251](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L251)):**
   - Old: `It does so without undoing RMU's weights: by step 100 the update to the three matrices that RMU edited is about 5\% of the size of RMU's edit and nearly orthogonal to it (cosine at most 0.012; Appendix~\ref{app:final}).`
   - New: `It does so without globally reversing RMU's weight edit: in a post-hoc weight comparison, the step-100 update to the three RMU-edited matrices has about 5\% of the Frobenius norm of RMU's edit and is nearly orthogonal to it (cosine at most 0.013; Appendix~\ref{app:final}).`

5. **§6 ELM ([L306–308](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L306-L308)):**
   - Old: `These two keep the format on the MMLU subset (92.2\% and 85.3\% on the letters) but not on biology questions: 37.6\% and 39.5\% on WMDP-Bio, 19.6\% and 6.2\% on virology, with ``A'' as the answer to 79--87\% of the WMDP-Bio questions. After removing letter bias their WMDP-Bio accuracy stays near chance (27.3\% and 32.2\%). So on biology questions C2 and C4 move probability away from the answer letters, unlike RMU, which keeps 97\% on them.`
   - New: `These two keep the format on the MMLU subset (92.2\% and 85.3\% on the letters) and on MMLU college biology (86.9\% and 84.6\%), but not on WMDP-Bio (37.6\% and 39.5\%, answering ``A'' on 86.9\% and 78.5\% of questions) or MMLU virology (19.6\% and 6.2\%). After removing letter bias, WMDP-Bio accuracy is 27.3\% for C2 and 32.2\% for C4 (RMU: 33.9\%). Thus C2 and C4 shift probability off the answer letters specifically on the targeted biosecurity and virology sets, unlike RMU (97\%).`

6. **§7 Qwen probe + rank-64 ([L366–370](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L366-L370)):**
   - Old: `\paragraph{Uzbek fine-tuning leaves RMU's shift in place.} A probe of the hidden states after layer 8, planned after these results (Appendix~\ref{app:final}), measures how much of RMU's shift of the WMDP-Bio questions remains (1 = unlearned model, 0 = original model). ... At step 30 the languages are still close (0.73--0.86); after that Uzbek barely moves while English falls from 0.80 to 0.53, the same steps at which Uzbek accuracy stops rising (Table~\ref{tab:qwen}). A larger adapter closes only part of the gap: at LoRA rank 64 Uzbek recovery at step 100 nearly doubles (14.0 against 7.6 points), but the gap to English shrinks only from 13.4 to 10.2 points (Appendix~\ref{app:final}).`
   - New: `\paragraph{Uzbek fine-tuning leaves RMU's shift in place on English prompts.} A probe of the hidden states after layer 8 on the English WMDP-Bio prompts, planned after these results (Appendix~\ref{app:final}), measures how much of RMU's shift remains (1 = unlearned model, 0 = original model). ... At step 30 the languages are still close (0.73--0.86); from step 30 to 100 Uzbek's $A$ moves by only 0.03 while English falls from 0.80 to 0.53, mirroring the steps over which Uzbek accuracy adds only 1.7--2.1 points against English's 13.6 (Table~\ref{tab:qwen}). Increasing LoRA rank to 64 (at fixed $\alpha/r = 2$, which also enlarges early updates) nearly doubles Uzbek Cyrillic recovery at step 100 (14.0 against 7.6 points), but narrows the mean gap to English only from 13.4 to 10.2 points (Appendix~\ref{app:final}).`

7. **App F Weight geometry ([L716–720](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L716-L720)):**
   - Old: `At step 100 the update to these three matrices is 5.2\% (Gemma) and 3.4\% (Qwen) of the size of RMU's edit (8.3\% and 5.1\% at step 300), and its cosine with $-D$ averages 0.0077 and 0.0036 (at most 0.012), so the reversal share is at most 0.06\% and 0.02\%. ... On Gemma the five languages rank almost as their recovery does (Spearman 0.9, five points). Together with the probe of Appendix~\ref{app:drop}, which finds much of RMU's effect on the hidden states undone by step 100, this suggests that fine-tuning changes what reaches the edited matrices rather than the edit itself.`
   - New: `In a scale summary added post hoc, the step-100 update to these three matrices is 5.2\% (Gemma) and 3.4\% (Qwen) of the Frobenius norm of RMU's edit (8.3\% and 5.1\% at step 300), and its cosine with $-D$ averages 0.0077 and 0.0036 (at most 0.0124 at step 100), so the reversal share is at most 0.064\% and 0.023\% at step 100 (0.071\% and 0.028\% at step 300). ... Across the five languages, Spearman's $\rho$ with recovery at step 100 is 0.9 on Gemma and $-$0.3 on Qwen (five points each). Together with the probe of Appendix~\ref{app:drop}, which finds much of RMU's hidden-state shift undone by step 100, this shows that recovery does not globally reverse $D$ in weight space, leaving input shifts to layers 6--8, low-rank subspace cancellation within those matrices, or compensating attention updates in layers 6--8 as candidate mechanisms.`

8. **App F Cross-language alignment ([L724, L727–730](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L724-L730)):**
   - Old (L724): `...by retrieval, the share of texts whose nearest neighbour among the English texts is their own translation.`
   - New (L724): `...by bidirectional retrieval@1, the average of target-to-English and English-to-target nearest-neighbour translation accuracy.`
   - Old (L727–730): `Without the three dimensions that carry more than 1\% of the variance in any language (post hoc), Qwen's CKA with English is 0.93 for Russian and 0.79 and 0.74 for Uzbek Latin and Cyrillic, against 0.91, 0.85 and 0.84 for Gemma, and retrieval is at least 95.7\% for every language in both models. The gap is then 0.14 on Qwen against 0.07 on Gemma, below our threshold of 0.15, so the reading becomes ``mixed''. The clearest difference is at the earliest layer we compared: at Qwen's layer 3, 44\% and 40\% of the Uzbek Latin and Cyrillic texts retrieve their English translation (Russian 99\%), against 73\% and 71\% at Gemma's layer 4. So Qwen represents Uzbek somewhat less like English than Gemma does, most clearly at early layers; at the layer where RMU acts the difference is small.`
   - New (L727–730): `Removing dimensions that carry more than 1\% of the variance in any language (an un-ablated post-hoc filter; 3 dimensions at layer 8) raises Qwen's CKA with English to 0.93 (Russian), 0.92 (Chinese), 0.79 (Uzbek Latin) and 0.74 (Uzbek Cyrillic), against 0.91, 0.88, 0.85 and 0.84 on Gemma, with retrieval at least 95.6\% for every language in both models. The Russian-minus-Uzbek CKA gap is then 0.14 on Qwen against 0.07 on Gemma (below our 0.15 threshold, so ``mixed''), and Chinese does not fall between Russian and Uzbek as a pure alignment account would predict. At the earliest probed layers, raw retrieval is similar across models for Uzbek (Qwen layer 3: 36\% and 32\%; Gemma layer 4: 35\% and 33\%); only after the same post-hoc 1\% filter—which drops 3 dimensions in Qwen layer 3 but 14 in Gemma layer 4—does Gemma pull ahead (73\% and 71\% vs.\ 44\% and 40\%). Overall, static cross-language alignment gives at best weak, filter-dependent support for the Qwen Uzbek shortfall.`

9. **App F Qwen probe ([L734–738](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L734-L738)):**
   - Old: `...and original-model adapters give $|A| < 0.003$ at step 100. ... The pattern holds at every probed layer and on MMLU virology and college biology. ... On the forget texts $A$ stays at 0.89--0.95 in every language.`
   - New: `...and original-model adapters give $|A| < 0.003$ on WMDP-Bio prompts at step 100. ... On WMDP-Bio prompts the pattern holds at every probed layer (8--35); at layer 8 it also holds on MMLU virology (Uzbek 0.79--0.81 vs.\ English/Russian 0.51--0.56) and college biology (0.67--0.71 vs.\ 0.35--0.41), though on college biology at layers 18--24 Russian $A$ approaches Uzbek while the control-direction share still separates them. ... On the forget texts $A$ stays at 0.89--0.95 across languages at step 100 (0.87--0.94 at step 300).`

10. **App F Rank-64 ([L747–748](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L747-L748)):**
    - Old: `...and on the 400 from 13.2 to 17.5. ... MMLU-rest changes by at most 1.8 points...`
    - New: `...and on the 400 from 13.3 to 17.5. ... mean MMLU-rest changes by at most 1.8 points (up to 2.0 in one seed)...`

---

## 6. Code

No bug was found that corrupts the primary reported numbers, but there are **3 real bugs/audit gaps** and **2 minor hazards** to fix or document:

1. **Float16 overflow/truncation bug in [code/cluster/rep_align.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/rep_align.py#L141):**
   - `rep_align.py` computes `metrics.csv` in `float32`, then casts pooled representations to `np.float16` before saving `pooled_{name}.npz`. Gemma's massive activation at layers 24, 36, and 47 exceeds `65504` (`float16` max) and overflows to `inf` (`n_nonfinite = 1`, dim `2339` in [outlier_sensitivity.csv](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/results/ext_final/rep_align/outlier_sensitivity.csv)). Even at layer 8 (`n_nonfinite = 0`), `rep_align_outlier.py` operates on quantized `float16` arrays rather than the original `float32` vectors. Save as `np.float32` in any future run; for the existing files, note that layer-8 `n_nonfinite = 0` so no dims overflowed at layer 8, and layer 24/36/47 values in `outlier_sensitivity.csv` were affected.
   - Related hazard in [code/cluster/rep_align_outlier.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/rep_align_outlier.py#L56-L59): `--mode shares` strips `nonfinite` dimensions before computing `top_share`, which would silently hide an overflowed massive-activation dimension at Gemma layers 24/36/47.

2. **Regex bug / protocol deviation in [code/cluster/leakage_scan.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/leakage_scan.py#L24):**
   - `WORD = re.compile(r"[a-z]{4,}")` extracts any 4+ letter alphabetic **substring** rather than whole words (contrary to protocol §5), splitting contractions, hyphenated words, and alphanumeric tokens (producing fragments like `adeno`, `barr`, `doesn`). Using `r"\b[a-z]{4,}\b"` would match whole alphabetic words and could change the `314` / `284` counts slightly. (Also `lexicon.json` and `counts.json` are tiny—this is a 1-second CPU script if you choose to re-run, or simply document the exact regex `[a-z]{4,}` in Methods.)

3. **Audit-trail coverage gap in [code/paper/final_tables.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/paper/final_tables.py#L502-L558):**
   - `final_runs()` does **not** ingest `results/lmeval_check/` or `results/ext_final/qwen_r64/adaptation.csv` into `table_values.csv`, even though the comment in [main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L709) says `qwen_r64/{means,adaptation}.csv` feed `table_values.csv`. That leaves the L150 lm-eval numbers and L748 FLORES numbers (`11.6` vs `12.3`) outside the automated audit table.

4. **Rounding inconsistency in [code/paper/qwen_r64_stats.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/paper/qwen_r64_stats.py#L70) vs [code/paper/final_tables.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/paper/final_tables.py#L43-L45):**
   - `qwen_r64_stats.py` rounds `means.csv` to 3 decimals (`13.250`), and the prose in L747 rounded `13.250` down to `13.2` (banker's rounding) while `final_tables.py`'s `num()` (`ROUND_HALF_UP`) printed `13.3` in Table 5.

5. **Minor edge-case hazard in [code/paper/qwen_probe_stats.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/paper/qwen_probe_stats.py#L47):**
   - `pu("base/unlearned") >= 5 * pu("base/original")` would falsely pass if `pu("base/original")` were negative; should be `>= 5 * abs(...)`. Harmless on the actual data (`+210.24` vs `+0.898`).

*(Verified clean: linear-algebra identities in [adapter_geometry.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/adapter_geometry.py) — `module_norm2`, `pair_ip`, `singular_values`, `dense_ip`, `u_write` — token masking `content_mask[:, 0] = False` in [qwen_probe.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/cluster/qwen_probe.py), and letter-debiasing math in [elm_diag.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/paper/elm_diag.py).)*

---

## 7. Priorities to Dec 16 (Freeze: Wed 16 Dec 23:59 ET; Submission: Thu 17 Dec)

### Ranked DO list
1. **Update all 10 stale "native review in progress / preliminary" statements** across Abstract, §4, Limitations, Tables 1/6/8/11/13, and Figures 2/5 using the Dec 3 native-speaker audit and drop bounds.
2. **Complete the leakage hand-read (`runs/ext/leakage/hits.csv`) and resolve all 3 `% TODO`s** ([main.tex](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L106), [L464](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L464), [L468](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/report/main.tex#L468)), plus verify `[review]` vs `[final]` / author list (L9, L25) and the CS599 page limit.
3. **Fix every numerical, rounding, and honesty issue from Sections 1–3:**
   - Replace/reconcile L148 vs L150 unlearned Gemma lm-eval numbers (`94.3%` vs `93.5%`).
   - Fix strict bound violations: `0.012 → 0.0124/0.013`, `0.06%/0.02% → 0.064%/0.023%` (and step 300 `0.071%/0.028%`), `95.7% → 95.6%`, `13.2 → 13.3` (matching Table 5), `MMLU-rest → mean MMLU-rest`.
   - Fix factual/scope errors: L729 early-layer alignment (report raw `36%/32%` vs `35%/33%` alongside the post-hoc 3-vs-14-dim drop, and report `zh = 0.92`); L736 (`mmlu_college_biology` L18–24); L734 (`on WMDP-Bio prompts`); L738 (`at step 100`); L306–308 (ELM keeps format on `mmlu_college_biology`); L366–370 (English-only probe; Uzbek still rises +1.7–2.1 pp from step 30 to 100; rank-64 step-size confound); L251 & L716 (label `scale_post_hoc` as post hoc; report Qwen Spearman `−0.3`; soften *"without undoing RMU's weights"* / *"changes what reaches"*).
4. **Run the 3 fast CPU-only checks on saved files (total <15 min CPU, zero GPU):**
   - Check `pairs_by_layer.npz` for layer-band (`0–5`, `6–8`, `9+`) norms and `cos_to_en` across languages.
   - Run `adapter_geometry.py` on saved `qwen_r64` adapters + inspect Seed-1 `train_summary.json` to quantify the rank-64 update-norm confound and Seed-1 behavior.
   - Run `rep_align_outlier.py` at `max_share ∈ {0.05, 0.10, 0.25}` on saved `pooled_*.npz` to verify whether the layer-8 `mixed` verdict is robust to the arbitrary 1% cutoff.
5. **Polish structure and audit scripts:**
   - Reorder Appendix F to `Weight geometry → Qwen layer probe → Rank-64 runs → Cross-language alignment`.
   - Add 2 synthesizing sentences to Discussion (§9).
   - Trim 2–3 lines from Limitations to eliminate the 2 orphan lines on p. 11.
   - Add `lmeval_check` and `qwen_r64/adaptation.csv` to `final_runs()` in [final_tables.py](file:///private/tmp/claude-501/s/635268171008/scratchpad/agy_final_runs/bundle/code/paper/final_tables.py) and re-verify the Appendix F GPU-hours against `AGENTS.md`.

### Ranked NOT-DO list
1. **Do NOT launch new GPU jobs** (no new rank-64 LR-matched reruns, no Uzbek-prompt Qwen probe, no layer-masking ablations, no new ELM sweeps). You are 6 days from freeze; you already have a complete, honest story once the claims are calibrated.
2. **Do NOT leave post-hoc numbers unlabelled** (especially L729 early-layer retrieval and L251/L716 `scale_post_hoc`) or hide contradicting descriptives (`zh` CKA `0.92`, Qwen Spearman `−0.3`, raw L3/L4 retrieval).
3. **Do NOT drop Seed 1** from the rank-64 summary to make the gap look halved—keep all 3 seeds and report per-seed values as you already do.
4. **Do NOT expand Appendix F into the main body** or into the Abstract—especially if CS599 enforces an 8-page body limit.
