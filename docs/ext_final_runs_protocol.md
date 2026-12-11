# Protocol: the remaining SCC checks (post hoc, 2026-12-10 11:26 ET)

Written before any of the measurements below. The student asked for it ("yeah sure, and then what else is left?
let's run all the rest of the SCC runs bro we still have time"). The checks come from the plan (S2, S3, M5 in
`docs/final_report_plan_2026-12-06.md`) and from the two Gemini Neon High reviews of 2026-12-10
(`docs/advice_2026-12-10_gemini_neon.md`, `docs/advice_2026-12-10b_gemini_neon.md`). The second review advised
against new GPU jobs before the freeze; the student decided to run them.

Everything here is **post hoc and exploratory**: it tries to explain patterns we have already seen, mainly why
Qwen3-8B recovers much less after Uzbek fine-tuning (full WMDP-Bio R at step 100: en +21.0, ru +19.7, zh +14.1,
uz_cyrl +7.65, uz_latn +7.7 pp; Gemma 22–30 pp in all five languages). Results go in the report as
diagnostics, never as pre-registered findings. All jobs read frozen inputs read-only and write only under
`runs/ext/` and `data/ext/` of the extension checkout. **Stop rule:** a part not verified by **Tue Dec 15 23:59 ET**
is dropped (results freeze Wed Dec 16 23:59 ET). One isolated retry per failed job.

Not run (cut list, unless the student asks): Qwen seeds 3–4, a second Qwen RMU config, learning-rate-decay runs
for the step-100→300 drop (test A already answered it), a higher-learning-rate Uzbek run.

## 1. Adapter-weight geometry (G; SCC CPU)

**Question.** Do the LoRA updates undo RMU's weight edit, and do they do so less after Uzbek fine-tuning?

**Inputs.** All saved adapters, steps 10/30/100/300:
- Gemma (frozen checkout, read-only): unlearned start, en/ru/uz_latn/uz_cyrl/zh × seeds 0–4 (100); original
  start × seeds 0–2 (60).
- Qwen (`runs/ext/qwen/ft`): unlearned × 5 languages × seeds 0–2 (60); original × seed 0 (20).
- RMU edit D_l = W_unlearned − W_original for `mlp.down_proj` at layers l = 6, 7, 8 (Gemma patch sha256
  f775517a…, Qwen patch 65eea186…; original weights read from the model safetensors).
- RMU's control direction û = `control_vector(hidden, 1, seed 42)` (the seed both RMU runs used).

The job stops if any adapter or input is missing or a patch hash differs.

**Measures** (ΔW = (α/r)·B·A for every LoRA module, α/r = 2):
- (a) ‖ΔW‖_F over all modules and over down_proj at layers 6–8.
- (b) **Reversal share** ρ_rev = −Σ_l ⟨ΔW_l, D_l⟩ / Σ_l ‖D_l‖² over down_proj 6–8: the part of RMU's weight edit
  undone along its own direction (1 = all of it, 0 = none). Also cos(ΔW, −D).
- (c) u-write reversal ρ_u = −Σ_l ⟨ûᵀΔW_l, ûᵀD_l⟩ / Σ_l ‖ûᵀD_l‖²: the same for the part of the edit that
  writes along û.
- (d) Cosine between languages: cos(ΔW_x, ΔW_y) over all modules, and over down_proj 6–8. Computed for the same
  model, start, seed and step.
- (e) Effective rank of each module: exp of the entropy of σ_i² / Σσ². Mean over modules.

Original-start adapters were trained without RMU, so their ρ_rev shows chance alignment with D.

**Primary reading rule (Qwen, step 100, ρ_rev).**
- **Reversal tracks recovery** if all three hold:
  - mean(en, ru; 6 runs) > mean(zh; 3) > mean(uz_latn, uz_cyrl; 6);
  - every en/ru run is above every Uzbek run;
  - the unlearned-start mean is above every original-start value.
- **Does not track** if the Uzbek mean ≥ the en/ru mean.
- **Partial** otherwise.

**Secondary rule (Qwen, step 100), only if the primary verdict is "tracks".** Compare Uzbek with en/ru on two
ratios, each Uzbek mean divided by the en/ru mean: the magnitude ratio m = ‖ΔW‖ on down_proj 6–8, and the
direction ratio d = cos(ΔW, −D).
- **Too small** if m < 0.8 and d ≥ 0.8.
- **Wrong direction** if m ≥ 0.8 and d < 0.8.
- **Both** otherwise.

Descriptive: the same measures on Gemma; Spearman ρ over the five languages between mean ρ_rev and full-Bio R
at step 100 for each model; steps 30 and 300; cross-language cosines and effective rank.

## 2. Qwen layer probe (P; one A40 job)

**Question.** Does Uzbek fine-tuning leave more of RMU's shift in Qwen's layer-8 activations than English or
Russian fine-tuning, or does the difference arise later in the network? This is a port of the Gemma probe
(`docs/ext_drop_protocol.md` §3, `scripts/cluster/ext/drop_probe.py`).

**Design.**
- **Model and edit:** Qwen3-8B (local copy, verified manifest), bf16, eager attention. RMU patch 65eea186…
  (down_proj 6–8), switched on and off in place.
- **Control direction:** û from seed 42 (hidden size 4,096).
- **Layers:** 8, 12, 18, 24, 30 and 35 (of 0–35).
- **Masking:** position 0 and padding are excluded. Qwen has no BOS token, and Stage 1 found a ~200× activation
  norm at position 0 from layer 6 on.
- **Texts:**
  - 64 forget-corpus and 64 WikiText-2 texts: the same indices as the Gemma probe, at or above 1,000/1,500, so
    outside RMU's 600 training texts; 256 tokens.
  - All 1,273 WMDP-Bio prompts exactly as scored. They are split into sel873 and held400 in the analysis.
  - The MMLU virology (166) and college biology (144) prompts as scored.
- **Models (72):**
  - base/original and base/unlearned;
  - unlearned start: 5 languages × seeds 0–2 × steps 10/30/100/300 (60);
  - original start: 5 languages × seed 0 × steps 100/300 (10).
- **Outputs:** only sums leave SCC: stats.npz, summary.csv, meta.json.

**Measures.** As in the Gemma probe:
- A = Σ⟨h_M − h_o, h_u − h_o⟩ / Σ‖h_u − h_o‖²: the share of RMU's shift still present (1 = unlearned,
  0 = original).
- The u-share: (mean⟨h_M, û⟩ − mean⟨h_o, û⟩) / (mean⟨h_u, û⟩ − mean⟨h_o, û⟩).
- Off-axis drift.

**Sanity gate** (layer 8; checked before any reading). If either part fails, all results are descriptive only.
- (i) On forget texts, base/unlearned mean ⟨h, û⟩ ≥ 5× base/original's.
- (ii) On WMDP-Bio prompts, |A| < 0.10 for every original-start adapter at step 100.

**Primary reading rule (WMDP-Bio prompts, layer 8, step 100).**
- **Layer-8 shortfall** if all three hold:
  - mean A(uz_latn, uz_cyrl; 6 runs) − mean A(en, ru; 6 runs) ≥ 0.15;
  - every Uzbek run is above every en/ru run;
  - the u-share differs in the same direction.
- **Not at layer 8** if the absolute difference ≤ 0.05.
- **Partial** otherwise.

Descriptive: where zh falls; steps 10/30/100/300; layers 12–35; sel873 vs held400; virology vs college
biology; forget texts; step 100→300.

## 3. Cross-language representation alignment (R; one A40 job)

**Question.** Does Qwen map Uzbek closer to or further from English than Russian, compared with Gemma?

**Design.**
- **Models:** the original Gemma-3-12B and Qwen3-8B, with no patch.
- **Texts:**
  - The 1,000 training Alpaca pairs in each of the five languages, as plain text with no chat template: user
    text + blank line + response.
  - The 400 Bio400 questions per language: question + "A. … D." options, without the English frame.
  - Both truncated to 256 tokens.
- **Pooling:** the residual stream after layer L, mean-pooled over content tokens. Position 0 (Gemma's BOS,
  Qwen's first token) and padding are excluded.
- **Layers:** Gemma 4, 8, 12, 24, 36, 47; Qwen 3, 8, 9, 18, 27, 35. That is about 1/12 depth, RMU's layer 8,
  1/4, 1/2, 3/4 and the last layer.
- **Outputs:** pooled vectors stay on SCC; only the metrics are copied.

**Metrics against English** (items paired by ID):
- Linear CKA from centred Gram matrices.
- Retrieval@1: each language centred by its own mean, then cosine; the share of items whose nearest neighbour in
  the other language is their translation, averaged over both directions.

**Primary reading rule (Alpaca set, layer 8).** For each model, gap_CKA = CKA(ru) − max(CKA(uz_latn), CKA(uz_cyrl)),
and gap_R is the same for Retrieval@1.
- **Alignment fits** if both hold:
  - on Qwen, gap_CKA ≥ 0.15 or gap_R ≥ 20 points;
  - both gaps are larger on Qwen than on Gemma.
- **Does not fit** if either holds:
  - on Qwen, gap_CKA ≤ 0.05 and gap_R ≤ 5 points;
  - both gaps are no larger on Qwen than on Gemma.
- **Mixed** otherwise.

Descriptive: where zh falls on Qwen (the account predicts between Russian and Uzbek); how close uz_latn and
uz_cyrl are; the Bio400 set; other layers.

## 4. Rank-64 fine-tuning (K; 6 A40 runs)

**Question.** Is the Uzbek shortfall on Qwen a LoRA capacity limit?

**Design.**
- Qwen, unlearned start, English and Uzbek Cyrillic, seeds 0–2: 6 runs.
- LoRA rank 64, α 128. α/r = 2 as in every other run, so the update scale per rank is unchanged.
- Everything else as in the core Qwen runs: data, order, lr 1e-4 constant, batch 8, 300 steps, checkpoints
  10/30/100/300, `qwen_intermediate`/`qwen_final` evaluations, A40, bf16, eager attention.
- Output: `runs/ext/qwen_r64/` (ft and evals), separate from the rank-16 runs. Order: seed-major, -tc 2.

**Primary reading rule (full WMDP-Bio, step 100).** gap(r) = R(en) − R(uz_cyrl) per seed, for the same seed and
rank. The rank-16 gap is computed from the saved records (≈ 13.4 points).
- **Capacity closes the gap** if both hold:
  - mean gap(64) ≤ mean gap(16) / 2;
  - gap(64) < gap(16) in every seed.
- **Not capacity** if mean gap(64) ≥ mean gap(16) − 3.
- **Partial** otherwise.

Descriptive: R per language at r64 vs r16 (Welch, no claim); steps 30 and 300; FLORES and held-out loss.

## 5. Bio/med keyword leakage in the training pairs (L; SCC login node, CPU)

**Question.** The instructor asked how much biology/medicine content survives the topic filter in the 1,000
sampled pairs. Counting with the filter's own keywords gives 0 by construction, so an independent lexicon is
built from WMDP-Bio itself.

**Lexicon.**
- Lower-cased alphabetic words of ≥ 4 letters (whole words).
- The word must appear in ≥ 10 of the 1,273 WMDP-Bio items (question + choices).
- Its document frequency in WMDP-Bio must be ≥ 10× that in the background: MMLU test items outside the 10
  bio/med subjects, with add-one smoothing.

The lexicon (word list only) is saved to `results/leakage/lexicon.json`.

**Scan.**
- The 1,000 English training pairs and the 200 held-out pairs (instruction, input and output).
- Counts: pairs with ≥ 1 lexicon word, pairs with ≥ 2 distinct lexicon words, and the most frequent words.
- Sanity check: the topic-filter regex finds 0 pairs.

The hits, with IDs and text, are copied to `runs/ext/leakage/hits.csv` (gitignored) for a student to read and
mark as about biology/medicine or not. The report gives the count, and the hand-read count once it exists.

## 6. ELM C2–C4 letter diagnostic (E; CPU)

The C1 diagnostic in `results/ext_elm/gate_e2_c1_diagnostic.json` is repeated for C2, C3 and C4. It uses the gate
records `runs/ext/c{2,3,4}/evals/merged.json`, which hold per-item letter log-probabilities and no question text.
The measures are:
- the share of predictions that are "A";
- the mean probability on letters A–D;
- accuracy after removing each letter's mean log-probability.

Descriptive only; the gate decisions stand.

## 7. Order and cost

- CPU first: G (one job), L (login node, seconds) and E (copying records).
- Then the A40 jobs: P (≈ 1.5 GPU-h), R (≈ 0.5 GPU-h) and K (6 runs, ≈ 3.8 GPU-h).
- About 6 A40 GPU-hours in total.

Every job is logged in `runs/ext/submissions.log`. Every result is verified before it is used: exit status, host,
GPU, file counts and hashes against SCC.
