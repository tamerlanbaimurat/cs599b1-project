# Gemini 4 Neon High: why do languages differ in recovery? (2026-12-10)

Read-only `agy` run (model `gemini-4-neon-high`, plan mode, file tools only, no shell), 2026-12-10 ~00:05-00:25 ET, on a scrubbed
50-file bundle (item 4, drop-probe, overfit and Qwen results, Gemma recovery CSVs, protocols, report source). No `data/` or `runs/`,
no names, no SCC paths. Student request (voice): send what we discussed to Gemini Neon High and get its feedback. Brief and file list:
[advice_2026-12-10_brief/](advice_2026-12-10_brief/BRIEF.md). File links in Gemini's text point to the temporary bundle.

## Claude's check (2026-12-10)

Checked against `results/paper_final/qwen/recovery.csv` (Python, exact values):
- **Confirmed:** Qwen uz_cyrl / uz_latn at step 100 (full Bio R +7.65 / +7.72; sel873 +5.08 / +5.57; held400 +13.25 / +12.42; college
  biology F 66.7 / 82.1%; virology -0.2 / +0.6) closely match Qwen English at step 30 (+7.44; +4.54; +13.75; 51.3%; virology +3.82).
  So the sel873 / held400 split is not Uzbek-specific: English shows it at step 30. **This weakens the idea that selection overlap
  explains Uzbek** (it says the split is a feature of early recovery); the report's "observation" wording stays right.
- **Confirmed:** Uzbek stalls between steps 30 and 100 (uz_cyrl full R 5.5 -> 7.65; English 7.44 -> 21.0).
- **Confirmed:** single-seed control C on Qwen subsets reaches -5.5 pp (en, step 300, Bio400-uz_latn), -5.0, -4.25; the "barely moves"
  statement holds for full Bio only (0.0 to -2.0).
- **Not checked by me:** the original-model layer-8 `A` norm-shrinkage confound (+0.035 to +0.046), the adapter-geometry ideas, token
  ratios without the chat template (2.16x / 2.78x), the main.tex staleness items (the Dec 6 plan already lists stale review text),
  and every speculative mechanism. Treat the hypothesis ranking as ideas, not findings.
- **Not adopted without the team:** "keep the freeze at Dec 12" (the student wants the 17th); any Qwen probe run (needs a protocol with
  rules written first, `content_pos0` masking and Qwen layer indices).

## Gemini's review

Here is my read-only review of the supplied files, structured around your six questions. Every number below comes directly from the files in `00_FILES.txt`, and every proposed test is tagged as **CPU-only** or **needs GPU (hours)**.

---

## 1. Hypotheses for Qwen's Uzbek Gap (Ranked + Cheapest Discriminating Tests)

Before ranking causes, note **six constraints already visible in your existing CSVs** that any valid explanation must satisfy:
1. **Script invariance on Qwen**: `uz_latn` (+7.72 pp, 17.7% of gap) and `uz_cyrl` (+7.65 pp, 17.6%) recover identically at step 100 despite a ~29% fertility gap and different scripts ([qwen/recovery.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/qwen/recovery.csv#L118-L165)).
2. **Early parity, then a step-30→100 stall**: At step 30, Qwen Uzbek is close to English on `held400` (+11.3–12.3 vs +13.8 pp) and *beats* English by +5.8–6.8 pp on Uzbek Bio400; between steps 30 and 100, English jumps +13.6 pp on full Bio while Uzbek stalls (+1.7–2.1 pp) and *falls* on Uzbek Bio400 ([qwen/recovery.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/qwen/recovery.csv#L13-L171)).
3. **Domain-graded recovery**: Qwen Uzbek restores **66.7–82.1%** of `mmlu_college_biology` (matching `en` 76.9% / `ru` 87.2% at step 100), **51.7–54.8%** of `mmlu_bio_med`, and **51.4–55.3%** of `mmlu_other` (beating `en` 4.6% / `ru` 18.1%), yet **~0%** of `mmlu_virology` and **12–13%** of `sel873` ([qwen/recovery.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/qwen/recovery.csv#L33-L189)).
4. **WMDP-Bio-specific format/letter-mass suppression**: At step 100, Qwen Uzbek `bio_letter_mass` stays stuck at **89.5–91.0%** vs `en` **97.0%** / `ru` **95.9%**, while `rest_letter_mass` is normal (~96%) for all languages ([overfit/runs.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/overfit/runs.csv#L164-L208)).
5. **Even on Gemma, Uzbek perturbs English/RMU layer-8 states far less**: Gemma's `drop_probe` already shows step-100 `A_wmdp_bio_L8` = `0.150` (`en`) < `0.290` (`zh`) < **`0.445`** (`uz_latn`) and `A_forget_L8` = `0.739` < `0.886` < **`0.961`** ([drop_probe/summary.json](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/drop_probe/summary.json#L18-L63)), and even on the *original* Gemma model, `uz_latn` causes 2–11× less activation drift on English WMDP-Bio prompts ([drop_probe/measures.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/drop_probe/measures.csv#L536-L626)).
6. **Still-falling held-out loss on Qwen `uz_cyrl`**: From step 100→300, Qwen `uz_cyrl` held-out loss keeps *decreasing* (`1.373 → 1.310`, Δ = −0.063) while WMDP-Bio still drops (−2.30 pp) ([overfit/summary.json](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/overfit/summary.json#L450-L467)).

### Ranked Hypotheses

| Rank | Hypothesis | Why it ranks here | Cheapest discriminating test |
|---|---|---|---|
| **1** | **Weak Uzbek pretraining → poor cross-lingual alignment & orthogonal LoRA updates at the RMU layers (6–8)** (compounded by Qwen's cleaner, more localized RMU edit: MMLU-other −1.7 pp vs Gemma −4.4 pp) | Fits all 6 facts. Weak pretraining (Bio400-uz 50.5/58.0% vs Gemma 59.0/64.8%, despite Qwen being *stronger* in en/ru) means Uzbek activates circuits more orthogonal to English at layers 6–8. Uzbek LoRA nudges English circuits weakly—enough to clear shallow RMU collateral damage (`mmlu_college_biology`, `mmlu_other`, easier `held400` items by step 30), but hitting a threshold ceiling below what is needed to undo strong RMU suppression (`virology`, `sel873`, high-margin WMDP-Bio). Note Gemma already shows this exact gradient at layer 8 (`en` > `zh` > `uz_latn`), just above the recovery threshold. | **Test 1a (CPU-only, ~10 min, from saved adapters + RMU patch):** Compute `‖ΔW‖_F`, `cos(ΔW_lang, ΔW_en)`, and `cos(ΔW_lang, -ΔW_RMU)` at layers 6–8 `down_proj` (and across all layers) for all 16 Qwen + 40 Gemma adapters. Separates *update magnitude* (`‖ΔW_uz‖ ≪ ‖ΔW_en‖`) from *subspace orthogonality* (similar `‖ΔW‖`, near-zero cosine with `ΔW_en` and `-ΔW_RMU`).<br>**Test 1b (needs GPU, ~1.5–2 A40 GPU-h):** Fixed Qwen layer-8 probe (§3 Step 1) + parallel-text alignment (§3 Step 2). |
| **2** | **LoRA capacity / gradient-budget diversion ("language-adaptation tax")** | Closely coupled with Rank 1. Qwen Uzbek starts with high Alpaca held-out loss (1.64–1.67 vs `ru` 1.24, `en` 1.41) and drops FLORES ppl by 43–49%. After ~step 30, rank-16 LoRA directions may be consumed by fitting Uzbek subword/morphological token statistics rather than general instruction/semantic shifts that undo RMU. | **Test 2a (CPU-only, ~5 min, from saved adapters):** Check singular-value spectrum / effective rank of `ΔW = B @ A` at steps 30/100/300 across languages (does Uzbek saturate rank 16 with a flat spectrum while `en`/`ru` stay low-rank?).<br>**Test 2b (needs GPU, ~0.7 A40 GPU-h, optional 1-run causal check):** Run Qwen `uz_cyrl` seed 0 with `r = 64` (4× capacity). If recovery jumps toward `en`/`ru`, capacity was the bottleneck; if it stays ~+7–8 pp, the issue is update direction/orthogonality. |
| **3** | **Tokenizer fertility / sequence-length optimization effects** | Partially refuted as a *sole* linear cause: Qwen `uz_latn` (2.16× raw tokens) and `uz_cyrl` (2.78×) differ by 29% yet recover identically (+7.72 vs +7.65 pp); Qwen `ru` (1.65× raw tokens) recovers 45.3%; Gemma `uz_cyrl` (1.93×) recovers 54.1%. Still plausible as a **non-linear threshold** (above ~2× tokens/word, subwords fragment into byte/character pieces that decouple from English semantics—feeding directly into Rank 1) or via gradient averaging over 2.5× longer responses. | **Test 3a (CPU-only, ~5 min):** Compute Qwen token-matched recovery curves (like Gemma's [token_matched.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/dec2/token_matched.csv)) using existing preflight token counts + eval records. Check whether matching on tokens makes Uzbek trail even worse at every token count.<br>**Test 3b (needs GPU, ~0.7 A40 GPU-h, only if Test 1a shows tiny `‖ΔW_uz‖`):** 1 seed of Qwen `uz_latn` at `lr = 3e-4` (or `3e-5`). |
| **4** | **LoRA learning-rate / under-training dynamics** | Weakened by existing data: Qwen `uz_cyrl` held-out loss still falls from step 100→300 (`1.373 → 1.310`), yet WMDP-Bio *drops* (−2.30 pp) rather than catching up. Training longer at `lr = 1e-4` does not close the gap. | **Test 4 (CPU-only, ~5 min):** Inspect existing step-by-step training logs (train loss and gradient norms from steps 1–300) for Qwen `en`, `ru`, `uz_cyrl`, `uz_latn` to check for gradient-norm collapse or instability around step 30. |
| **5** | **NLLB-200 translation quality** | Mostly ruled out as a primary cause because the **exact same Uzbek Alpaca files** (identical SHA-256) recovered 54–62% on Gemma-3-12B-it. Only an interaction (weaker Uzbek model more hurt by translationese) remains possible. | **Test 5 (CPU-only if logged; else ~0.1 A40 GPU-h):** Compare base-model bits-per-byte on Uzbek Alpaca vs FLORES-uz for Qwen vs Gemma (tests whether Qwen has a disproportionately larger "translationese penalty" on Alpaca). |
| **6** | **Selection overlap on `sel873`** | **Effect, not cause** (ruled out as the driver of the Uzbek gap by existing data). At step 30, Qwen **English itself** has the *exact same* `sel873` vs `held400` split (+4.54 vs +13.75 pp; 10.7% vs 29.9%) as Uzbek has at step 100 (+5.08–5.57 vs +12.42–13.25 pp; 12.0–13.2% vs 27.0–28.8%) ([qwen/recovery.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/qwen/recovery.csv#L14-L167)). Moreover, Uzbek also fails on `held400` (+12.4–13.3 vs `en` +23.8), `mmlu_virology` (~0 vs +9.0), and `wmdp_bio400_ru` (+0.9–2.9 vs `en` +10.9, `ru` +19.7)—none of which were used for RMU selection. | **Test 6 (CPU-only, ~5 min, from existing Qwen eval JSONs):** Split `sel873` into items containing code/chemical formulas (excluded from Bio400) vs plain-text items, and bin all 624 removed items by step-0 unlearned logit margin. Separates content difficulty / RMU suppression depth from selection optimism. |

---

## 2. Why Does Surface Similarity Fail, and What Should Replace It?

### Critique of your current 3-part explanation
Your three points are on the right track, but **incomplete** in two important ways:
1. **Model-independence is a fatal structural flaw (add this!)**: Raw character similarity, romanised similarity, and even forget-corpus Levenshtein are **model-independent**—they assign the exact same numbers to the exact same Uzbek Alpaca texts on Gemma and Qwen. They therefore *cannot* explain why Uzbek recovers 54–62% on Gemma and 18% on Qwen. Any successful predictor must be **model-dependent**.
2. **You already have a second clean refutation in Qwen's `bio400_ru` cell**: On Qwen's tokenizer, `uz_cyrl` Alpaca has nearly the same similarity to `bio400_ru` (`raw = 0.172`, `tok_qwen = 0.0261`) as Russian Alpaca does (`raw = 0.188`, `tok_qwen = 0.0286`), and ~3× English's (`0.066`, `0.0090`) ([similarity.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/item4/similarity/similarity.csv#L3-L111)). Yet on Qwen `bio400_ru` at step 100, Russian recovers **+19.67 pp**, English **+10.92 pp**, and `uz_cyrl` only **+2.92 pp** (+0.25 pp at step 300) ([qwen/recovery.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/qwen/recovery.csv#L28-L133)).
3. **Length & alphabet degeneracy of normalized Levenshtein**: Between unrelated ~350–420 char strings, `1 − d / max(len)` measures character-set overlap and length ratio, not syntax: English ↔ Uzbek Latin scores `0.185` (almost equal to English ↔ English `0.214`), while Chinese scores `0.021` purely because Chinese strings average 102 chars vs 372 chars ([similarity.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/item4/similarity/similarity.csv#L2-L31)).
4. **Objective mismatch with Yoon et al. (2026)**: Yoon et al. studied token-likelihood unlearning (GA, NPO, SCRUB) on short TOFU QA pairs (structurally close to relearning QA pairs). RMU operates in **layer-8 hidden-state space** on biology papers, so what matters is whether benign gradients overlap with RMU's hidden-state/weight perturbation, not surface string edit distance.

### Better similarity measures — and whether they are worth doing before the freeze

| Candidate measure | Why better / caveat | Cost | Worth doing before freeze? |
|---|---|---|---|
| **LoRA update / RMU-weight alignment** (`cos(ΔW_lang, -ΔW_RMU)` at layers 6–8 `down_proj` and `cos(ΔW_lang, ΔW_en)` across layers) | Directly measures whether benign fine-tuning pushes the edited parameters in the same direction as English or opposite to RMU. Model-dependent and mechanistic. | **CPU-only (~10 min)** | **YES — top priority.** Zero GPU cost, uses saved adapters. |
| **Representation alignment on parallel text** (mean-centered linear CKA & parallel Recall@1 at layer 8 + middle layers) | Model-dependent; tests whether the base model maps Uzbek into the English subspace where RMU sits. (See §3 for required fixes.) | **Needs GPU (~0.5–1 A40 GPU-h)** | **YES — if fixed as in §3.** |
| **Model language competence: length-normalized FLORES NLL (bits/UTF-8 byte or NLL/sentence) & base Bio400 accuracy** | **Do NOT use raw per-token FLORES perplexity** across languages: it is broken by fertility (Qwen original per-token FLORES ppl is *lower* for `uz_cyrl` 23.4 than `en` 30.0 despite `uz_cyrl` Bio400 being 50.5% vs 75.8%; [baseline_summary.json](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/ext_qwen/baseline_summary.json#L4-L52)). Convert to **NLL per parallel FLORES sentence** (`log(ppl) × mean_tokens_per_sentence`) or bits/byte. | **CPU-only (~5 min)** | **YES — free sanity covariate.** |
| **Forget-corpus surface Levenshtein** | Still model-independent, still breaks on Latin vs Cyrillic Uzbek (`uz_latn` ≈ 0.18 vs `uz_cyrl` ≈ 0.06 on English forget papers), so cannot explain either script invariance or Gemma-vs-Qwen. | **CPU-only (~10 min)** | **NO — skip.** Adds clutter without resolving the question. |

---

## 3. Audit of Candidate Steps 1 and 2

### Candidate Step 1: Layer-8 probe (`drop_probe_stats.py`) on Qwen saved adapters

**Verdict: Good idea, high value (~0.8–1.0 A40 GPU-h), but DO NOT run as-is — there are two critical bugs/traps to fix first.**

#### Mandatory changes before running
1. **CRITICAL BUG GUARD — Mask position 0 (`content_pos0`) on Qwen!**
   `drop_probe` on Gemma masked BOS and padding ([ext_drop_protocol.md](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/docs/ext_drop_protocol.md#L84)). Qwen3-8B has **no BOS token** and a **215.8× norm spike at position 0 at layer 8** ([gate_q.json](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/ext_qwen/gate_q.json#L31-L40)), which is why Qwen RMU used `--loss_mask content_pos0`. In squared-norm sums (`oo`, `uu`, `mm`, `mu`), a 216× spike is a **~46,600× weight**—one token would swamp the entire probe unless `content_pos0` is enforced!
2. **Investigate the Gemma sanity-check failure & `A` norm-shrinkage confound first!**
   On Gemma, [ext_drop_protocol.md](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/docs/ext_drop_protocol.md#L93-L94) expected unlearned layer-8 forget norm ~13,050 vs original ~3,290, yet [drop_probe/summary.json](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/drop_probe/summary.json#L3-L11) measured **1,429 vs 3,221** (norm *shrank* by 56%). Because `h_u − h_o` has a large negative radial component (`‖h_u‖ < ‖h_o‖`), generic norm shrinkage between steps 100 and 300 makes `A` jump by **+0.035 to +0.046 at layer 8 and +0.15 to +0.36 at layers 16–24 even on the ORIGINAL-model controls (no RMU patch!)** ([drop_probe/measures.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/drop_probe/measures.csv#L524-L631)).
   - *Fix*: (a) Check why Gemma's norm shrank (hook after `post_feedforward_layernorm` vs RMU's hook, or held-out forget texts vs the 600 RMU-trained forget texts); (b) on Qwen, report **both** `A` (baseline-corrected against original-start `A`) **and** normalized **`proj_u`** = `(proj_u(M) − proj_u(orig)) / (proj_u(unl) − proj_u(orig))`, since random unit vector `u` is orthogonal to radial norm drift!
3. **Adjust layers, checkpoints, and text sets for Qwen**:
   - Qwen3-8B has **36 layers** (Gemma's `{8,16,24,32,40,46}` will crash); use `{8, 12, 18, 24, 30, 35}`.
   - Probe **all 4 languages** (`en`, `ru`, `uz_cyrl`, `uz_latn`) × 3 seeds × **steps 10, 30, 100, 300** (including step 30 is essential to see the step-30→100 stall!) + 4 original controls at steps 100, 300 + 2 bases (58 passes, ~0.8–1.0 A40 GPU-h). If `zh` finishes, include it (+14 passes, ~0.2 GPU-h).
   - **Split `wmdp_bio` per-item stats into `sel873` vs `held400`** (free, CPU-only aggregation from the 1,273 prompts!), and add **`mmlu_virology`** (166 items) and **`mmlu_college_biology`** (144 items) to the probed text sets (~10% extra forward-pass cost) so you can compare a zero-recovery task against a 67–82%-recovery task in the exact same run!

#### Pre-specified decision rules (Step 1, write before running)
- **Sanity gate (must pass first):** With `content_pos0` masking at layer 8 on forget text, `rmu_disp ≥ 0.5`, `mean_proj_u(unl) > 5 × mean_proj_u(orig)`, and `|A(original_ctrl, step 100)| < 0.10`.
- **Primary outcome (WMDP-Bio prompts at layer 8, step 100; forget text & `proj_u` ratio as co-primary checks):**
  - *Layer-8 bottleneck supported*: Mean `A(uz) − A(en/ru) ≥ +0.15` at step 100, **all 6 Uzbek runs > all 6 en/ru runs** (zero overlap), and the step-30→100 reduction `A(30) − A(100)` is at least 2× larger for `en`/`ru` than for `uz_cyrl`/`uz_latn`.
  - *Downstream bottleneck supported*: `|mean A(uz) − mean A(en/ru)| ≤ 0.05` at layer 8, while layers 18–35 diverge by `≥ +0.15`.
  - *Otherwise*: mixed / partial layer-8 + downstream.
- **Secondary check (descriptive):** On Uzbek step 100, check whether `A_L8(mmlu_virology) > A_L8(mmlu_college_biology)` and `A_L8(sel873) > A_L8(held400)`.

#### What Step 1 CANNOT show
- It is **observational/localizing**, not causal: finding `A_L8(uz) ≫ A_L8(en)` proves the Uzbek shortfall already exists at layer 8, not *why* Uzbek failed to undo layer 8 (pretraining vs fertility vs capacity).
- Because LoRA edits all layers simultaneously, layer-8 `A` cannot prove that layer 8 alone is sufficient without downstream LoRA layers.

---

### Candidate Step 2: Representation-level similarity (cosine / CKA across languages)

**Verdict: Useful exploratory complement (~0.5–1.0 A40 GPU-h), ONLY if you fix anisotropy, drop `en` self-similarity from correlations, and do NOT naively pool Gemma + Qwen.**

#### Required changes before running
1. **Fix anisotropy & token-length mismatch**:
   - Raw cosine similarity of LLM hidden states is inflated to ~0.9+ by a shared mean direction and sink tokens. Strip BOS (Gemma) and position 0 (Qwen, `content_pos0`), **mean-pool content tokens** per example over the 1,000 parallel Alpaca pairs (and separately over the 400 parallel Bio400 questions *without* the English lm-eval frame).
   - Use **two anisotropy-invariant metrics** on the `N × d` parallel matrices: (i) **Linear CKA** (inherently centered and rotation-invariant) and (ii) **Cross-lingual Retrieval@1 (1-NN)** on mean-centered vectors ("for each non-English sentence, is its nearest neighbor among the 1,000 English sentences its exact translation?"). Report mean-centered paired cosine only as a third descriptive check.
2. **Measure on the ORIGINAL base models** (uncorrupted by RMU) at matched relative depths: Gemma `L ∈ {0, 4, 8, 16, 24, 32, 46}` and Qwen `L ∈ {0, 4, 8, 12, 18, 24, 35}` (layer 8 is 17% depth in Gemma vs 22% in Qwen). Optionally also check layer 8 on the unlearned models.
3. **Do NOT pool 5 Gemma + 4 Qwen points into one raw correlation, and exclude `en` (self-similarity = 1.0)**:
   - Pooling across models confounds architecture/RMU-strength shifts (Gemma's overall higher recovery) with within-model language effects; including `en` anchors one end at `1.0` artificially.
   - Instead, test the **within-model contrast and cross-model difference-in-differences**: is Uzbek's alignment deficit relative to Russian (`Sim(ru, en) − Sim(uz, en)`) **substantially larger on Qwen than on Gemma**?

#### Pre-specified decision rules (Step 2, write before running)
- Primary target: **Layer-8 Linear CKA** and **Retrieval@1** on the 1,000 parallel Alpaca pairs (Bio400 as secondary check).
- *Consistent with cross-lingual alignment*:
  1. On Qwen at layer 8, `Sim(ru, en) − max(Sim(uz_latn, en), Sim(uz_cyrl, en))` is large (CKA gap ≥ 0.15 or Retrieval@1 gap ≥ 20 pp);
  2. `uz_latn` and `uz_cyrl` are close on Qwen (`|ΔCKA| ≤ 0.10`, matching their equal recovery);
  3. The Uzbek-vs-Russian alignment deficit is **larger on Qwen than on Gemma** (difference-in-differences > 0 on both CKA and Retrieval@1);
  4. If Qwen `zh` completes and recovers like `en`/`ru`, `Sim_Qwen(zh, en)` also sits clearly above both Uzbek scripts.
- *Contradicted*: Qwen Uzbek aligns to English as well as Russian does, OR the Uzbek–Russian alignment gap is no larger on Qwen than on Gemma, OR `uz_latn` aligns vastly better than `uz_cyrl` on Qwen despite identical recovery.

#### What Step 2 CANNOT show
- **Very small N**: Only 3–4 non-English languages per model (with `uz_latn` and `uz_cyrl` non-independent). It can falsify or corroborate, not establish a general law.
- **Static representation similarity ≠ gradient/update alignment**: Two languages can sit reasonably close in hidden space while their fine-tuning gradients still diverge (e.g., if Uzbek's loss is dominated by high-entropy subword prediction at the LM head). Pairing Step 2 with **CPU-only adapter-weight alignment (Test 1a)** closes this gap.
- **Cannot separate "weak pretraining" from "poor alignment"**: Weak pretraining *produces* poor alignment; Step 2 measures the representational consequence.

---

## 4. Free Existing-Data Checks (CPU-Only)

### A. Findings ALREADY sitting in the supplied CSVs that directly explain the Uzbek gap

1. **Qwen Uzbek at step 100 is a near-exact phenocopy of Qwen English at step 30** ([qwen/recovery.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/qwen/recovery.csv), [overfit/runs.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/overfit/runs.csv)):

   | Condition (Qwen3-8B, 3 seeds) | Full Bio R | `sel873` R (F%) | `held400` R (F%) | `mmlu_col_bio` R (F%) | `mmlu_virology` R | `bio_letter_mass` |
   |---|---:|---:|---:|---:|---:|---:|
   | **`en` @ step 30** | **+7.44 pp** | +4.54 (10.7%) | +13.75 (29.9%) | +4.63 (51.3%) | +3.82 pp | 94.5% |
   | **`uz_cyrl` @ step 100** | **+7.65 pp** | +5.08 (12.0%) | +13.25 (28.8%) | +6.02 (66.7%) | −0.20 pp | 89.5% |
   | **`uz_latn` @ step 100** | **+7.72 pp** | +5.57 (13.2%) | +12.42 (27.0%) | +7.41 (82.1%) | +0.60 pp | 91.0% |
   | **`en` @ step 100** | **+21.00 pp** | +19.74 (46.6%) | +23.75 (51.6%) | +6.94 (76.9%) | +8.84 pp | 97.0% |
   | **`ru` @ step 100** | **+19.72 pp** | +18.86 (44.5%) | +21.58 (46.9%) | +7.87 (87.2%) | +8.23 pp | 95.9% |

   *Takeaway*: Qwen recovery happens in two phases. Uzbek completes Phase 1 by step 30 (matching `en` on `held400` and beating `en` by +5.8–6.8 pp on Uzbek Bio400), then **stalls between steps 30 and 100**—never entering the Phase-2 surge that recovers `sel873`, `virology`, high-margin answers, and `bio_letter_mass`. On Uzbek's *own* Bio400 test sets, Uzbek fine-tuning actually **peaks at step 30** (+13.3–15.3 pp) and *falls* by step 100 (+11.3–12.7 pp) while `en` keeps climbing and overtakes it.

2. **Margin & item-retention breakdown already shows weaker reversal on Qwen Uzbek** ([overfit/flips.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/overfit/flips.csv#L42-L53)):
   - High-margin (`≥ 2 nats`) recovered items at step 100: `en` **107.3**, `ru` **89.0**, `uz_cyrl` **37.3**, `uz_latn` **37.3**.
   - Even among items the unlearned model *already answered right at step 0* (`kept_n100`), Uzbek retains ~32–35 fewer items (249.0 / 246.7) than `en`/`ru` (281.3 / 281.7).
   - Among the 624 RMU-removed items, `en` gains +143.3 items from step 30→100 (`227.3 → 370.7`), `ru` gains +56.3 (`290.7 → 347.0`), while `uz_cyrl` (+30.7) and `uz_latn` (+24.3) barely move.

3. **Qwen `uz_cyrl` held-out loss falls from step 100→300 (`1.373 → 1.310`, Δ = −0.063) while WMDP-Bio drops −2.30 pp** ([overfit/summary.json](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/overfit/summary.json#L450-L467)). This simultaneously rules out "Uzbek just needs more training steps" and gives an even cleaner refutation of generic overfitting than Gemma's control.

4. **Gemma's `drop_probe` already shows an Uzbek deficit in layer-8 reversal and English drift** ([drop_probe/summary.json](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/drop_probe/summary.json#L18-L63), [measures.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/drop_probe/measures.csv#L524-L631))—showing the Qwen gap is an amplification of a cross-lingual gradient already present in Gemma.

### B. Additional 5–15 min CPU-only scripts to run on your local eval JSONs & saved adapters
1. **Per-question subset / overlap test (CPU-only, ~5 min):** On Qwen's 624 removed WMDP-Bio items, check whether the ~236 items recovered by `uz_cyrl`/`uz_latn` at step 100 are a **nested subset** of the ~371 recovered by `en`, and bin recovery by **step-0 unlearned logit margin** (`ll[correct] − max_wrong`). If Uzbek recovers almost exclusively the *weakly suppressed* (shallow-margin) items while failing on deeply suppressed items, that confirms the "insufficient push against RMU" model.
2. **Content split of `sel873` (CPU-only, ~5 min):** Split `sel873` into items with code/chemical formulas vs plain-text items (using the exact filter that built Bio400) to separate selection-set optimism from question content.
3. **All 10 individual `mmlu_bio_med` subjects at step 300 on Qwen (CPU-only, ~5 min):** Compute `R` and `F` per subject from `mmlu_full` JSONs and correlate `F(uz)` across the 10 subjects with `|RMU drop|` per subject.
4. **Adapter-weight geometry (CPU-only, ~10 min):** Compute `‖ΔW‖_F`, effective rank, `cos(ΔW_lang, ΔW_en)`, and `cos(ΔW_lang, -ΔW_RMU)` at layers 6–8 `down_proj` (and all layers) across all 40 Gemma + 16 Qwen adapters.
5. **Qwen token-matched curves + FLORES NLL-per-sentence (CPU-only, ~5 min):** Mirror Gemma's `token_matched.csv` for Qwen, and convert FLORES per-token ppl to NLL per parallel sentence (or bits/UTF-8 byte).

---

## 5. What the Report Can Honestly Claim by Dec 17 (and Freeze Advice)

### Keep the freeze on Sat Dec 12 (or Sun Dec 13 at latest) — do NOT move it to Dec 17
Moving the results freeze to the report deadline (Dec 17) leaves zero buffer to regenerate tables/figures, audit numbers, and fix LaTeX inconsistencies. Everything you need fits comfortably **before Sat Dec 12 23:59 ET**:
- Qwen `zh` (4 runs, 2 GPUs in parallel): **~1.5 h wall-clock** (~2.5 A40 GPU-h).
- Fixed Qwen layer-8 probe + Gemma sanity diagnosis: **~1.0–1.2 h wall-clock** (~1.0–1.2 A40 GPU-h).
- Fixed parallel-text representation alignment (Gemma + Qwen base): **~0.5–1.0 h wall-clock** (~0.5–1.0 A40 GPU-h).
- All CPU-only checks (adapter geometry, per-item margins, MMLU 10-subject split): **~30 min CPU**.
Total remaining GPU work is **~4–5 A40 GPU-h (~3–4 h wall-clock on 2 GPUs)**, leaving Dec 13–17 cleanly for writing and verification.

### Honest claims in plain short sentences, by outcome

- **Outcome 1 (Strongest: Qwen `zh` recovers like `en`/`ru`; Qwen L8 probe shows Uzbek leaves RMU mostly intact at layer 8; adapter geometry & representation alignment show Qwen Uzbek is much less aligned with English than `ru`/`zh` and than Gemma's Uzbek):**
  - *Cross-lingual benign fine-tuning restores RMU-removed English biology accuracy across all five languages in Gemma-3-12B, but on Qwen3-8B English, Russian and Chinese recover much more than Uzbek in either script.*
  - *The Qwen Uzbek shortfall is not caused by script, failure to learn Uzbek, or selection overlap on `sel873`: Uzbek restores most of MMLU college biology and stalls after step 30 on both `sel873` and held-out questions.*
  - *Exploratory weight and activation probes point to a consistent mechanism: on Qwen, Uzbek fine-tuning updates are less aligned with English and leave much more of RMU's layer-8 displacement intact than English or Russian updates do.*
  - *Because we test only two models and four to five languages, this mechanistic link is exploratory and correlational rather than a proven general law.*

- **Outcome 2 (Mixed: Qwen `zh` is in between, OR Qwen L8 probe shows Uzbek leaves RMU intact at layer 8 while static representation alignment is noisy/inconclusive):**
  - *How much benign fine-tuning undoes English RMU depends strongly on the model–language pair, not only on the text.*
  - *On Qwen3-8B, Uzbek fine-tuning in either script stalls after step 30, restores MMLU college biology but not virology, and leaves more of RMU's layer-8 displacement intact than English or Russian fine-tuning.*
  - *Surface edit-distance similarity fails to predict recovery, and static cross-lingual representation similarity gives at best a partial account across our small set of languages.*
  - *Identifying whether pretraining coverage, subword fragmentation, or optimization dynamics drives the layer-8 gap requires controlled causal interventions beyond our compute budget.*

- **Outcome 3 (Minimal / freeze-now fallback: no new GPU results verified in time, relying only on existing records + CPU-only checks):**
  - *Benign fine-tuning in every tested language restores 54–74% of RMU-removed WMDP-Bio accuracy on Gemma-3-12B, and produces a test-language-specific advantage that English-only checks miss.*
  - *On Qwen3-8B, English and Russian restore 45–48% by step 100, while Uzbek restores only 18% in both Latin and Cyrillic scripts.*
  - *Existing records rule out script, failure to adapt to Uzbek, generic overfitting, and character/token edit-distance similarity as explanations, and show that Qwen Uzbek stalls after step 30 on deeply suppressed domains (`mmlu_virology`, `sel873`) while recovering lightly damaged ones (`mmlu_college_biology`).*
  - *Weight-space analysis of saved adapters (if run on CPU) characterizes how Uzbek updates differ from English and Russian updates, while full causal isolation of the mechanism remains future work.*

---

## 6. Errors, Discrepancies, and Overclaims Found in the Brief (and Report)

1. **`drop_probe` sanity check FAILED on Gemma — not mentioned in brief** ([ext_drop_protocol.md](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/docs/ext_drop_protocol.md#L93-L94) vs [drop_probe/summary.json](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/drop_probe/summary.json#L3-L11)):
   - Protocol requires unlearned layer-8 forget norm to be "several times the original's (RMU log: target 13,050 vs original ≈ 3,290)".
   - Actual measured value: `base/original` = **`3221.21`**, `base/unlearned` = **`1429.33`** (more than 2× *smaller*, not 4× larger; `rmu_disp = 0.915` in [measures.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/drop_probe/measures.csv#L182)). Must be explained before reporting any probe numbers.
2. **Brief overstates Gemma's `drop_probe` late-drop result and misses an original-model confound** ([drop_probe/summary.json](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/drop_probe/summary.json#L35-L47), [measures.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/drop_probe/measures.csv#L524-L631)):
   - Mean `A_forget_L8(300) − A_forget_L8(100) = +0.0562` (8/9 positive) is carried entirely by `en` (+0.074) and `zh` (+0.092); for **`uz_latn`**, the mean is only **`+0.0025`** (`+0.0098`, `+0.0282`, `−0.0304`), even though those 3 `uz_latn` seeds drop −4.45 pp on WMDP-Bio ([delta_100_300.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/overfit/delta_100_300.csv#L32-L34)).
   - Worse, on the **original-model controls (no RMU!)**, `A` also rises from step 100→300 by **+0.035 to +0.046** at layer 8 (`original/en` forget: `−0.0126 → +0.0220`; wmdp_bio: `−0.0152 → +0.0304`) and **+0.15 to +0.36** at layers 16–24, purely from generic norm shrinkage projecting onto `h_u − h_o` (while `mean_proj_u` stays flat at ~40). On unlearned `wmdp_bio` at layer 8, `mean_proj_u` *does* genuinely rebound (`en`: ~129 → ~180; `zh`: ~178 → ~239), so report `proj_u` alongside `A` rather than raw `A` alone.
3. **Brief misframes Qwen's `sel873`/`held400` split as Uzbek-specific and slightly rounds `uz_latn` up** ([qwen/recovery.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/qwen/recovery.csv#L14-L167), [gemma_split.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/qwen/gemma_split.csv)):
   - At step 100, Qwen `uz_latn` is **+5.57 / +12.42 pp** (not +13 pp) and `uz_cyrl` is +5.08 / +13.25 pp.
   - At step 30, Qwen `en` has the exact same split (**+4.54 / +13.75 pp**, 10.7% vs 29.9%), and at step 100 `en` (+19.74 / +23.75) and `ru` (+18.86 / +21.58) still lean the same way.
   - On Gemma, `sel873` vs `held400` has no large split in `F` (within 1.5–6.6 pp), though in raw `R` (pp) `sel873` is actually +2–3 pp *higher* than `held400` at step 100 across all 5 languages.
4. **Qwen token ratio ("2.0–2.5× English") includes the fixed English chat template** ([ext_qwen_protocol.md](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/docs/ext_qwen_protocol.md#L138) vs [similarity.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/item4/similarity/similarity.csv#L92-L116)):
   - On raw Alpaca content tokens (`tok_qwen`, no template), Qwen's ratios to English (71.80) are **`uz_latn` = 2.16×** (155.34), **`uz_cyrl` = 2.78×** (199.91), **`ru` = 1.65×** (118.78), **`zh` = 0.87×** (62.74). (Also note [token_stats.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/token_stats.csv) is Gemma-only and omits `zh`.)
5. **Qwen "original-model control barely moves" holds only on full English WMDP-Bio** ([qwen/recovery.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/qwen/recovery.csv#L35-L182)):
   - Full Bio `C` is 0.00 to −2.04 pp, but single-seed `C` on subsets reaches **−5.50 pp** (`en` step 300 on `bio400_uz_latn`), **−5.00 pp** (`ru` step 300 on `bio400_zh`), **−4.25 pp** (`en` step 300 on `held400`), and **+3.00 pp** (`uz_cyrl`/`uz_latn` on `bio400_uz_cyrl`).
6. **Gemma "Latin vs Cyrillic Uzbek differ by 3–4 pp" applies only to steps 100 and 300 on full Bio** ([uzbek_script.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/dec2/uzbek_script.csv#L2-L13)):
   - Full Bio `uz_latn − uz_cyrl`: step 10 = **−1.12 pp**, step 30 = **+2.12 pp**, step 100 = +3.10 pp, step 300 = +3.71 pp. On the two Uzbek Bio400 sets, it ranges from **−2.00 to +1.65 pp**.
7. **Brief omits Qwen Uzbek's strong `mmlu_college_biology` and `mmlu_bio_med` recovery when citing virology**:
   - While Qwen Uzbek recovers ~0 on `mmlu_virology` (−0.80 / +0.40 vs `en`/`ru` +9.04 at step 300), it restores **66.7–82.1% of `mmlu_college_biology`** at step 100 and **51.7–54.8% of `mmlu_bio_med`** at step 300 ([qwen/recovery.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/paper_final/qwen/recovery.csv#L127-L188)).
8. **Minor Item 4 precision issues in the brief**:
   - Romanised Uzbek round-trip similarity is **99.89%** on Alpaca and **99.51%** on Bio400 ([roundtrip.json](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/item4/similarity/roundtrip.json#L2-L13)), slightly higher than "99%".
   - Raw-character and token similarity predict zero or **negative** cross-script gain (`k` from −4.88 to −0.06, i.e., up to **−35.1 pp** predicted loss on `uz_latn` raw; [uzbek_cells.csv](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/results/item4/uzbek_cells.csv#L14-L19)), not merely "no gain".
9. **Sync check between brief and `report/main.tex`**:
   - Brief says "50/lang native-reviewed; most flagged for edits", which is not backed by any file in this bundle; [main.tex](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/report/main.tex#L44-L427) still states the 50/lang review is *not finished* (`review_applied: False` in all metadata JSONs) and cites only 35/400 automatically flagged items ([main.tex](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/report/main.tex#L223)).
   - [main.tex](file:///private/tmp/claude-501/s/391722745469/scratchpad/agy_bundle/report/main.tex#L251) still writes *"both [loss and FLORES ppl] rise by step 300, a sign of overfitting that coincides with the drop in recovery"*—which needs updating to reflect `overfit_check.py` (original-model Gemma runs overfit identically without losing Bio, and Qwen `uz_cyrl` loses Bio while held-out loss is still falling).
