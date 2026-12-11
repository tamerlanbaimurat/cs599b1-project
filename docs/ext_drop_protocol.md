# Protocol: why does recovery fall between step 100 and step 300? (post hoc, 2026-12-09)

Written before any measurement of this protocol, after the CPU check on saved records
(`scripts/paper/overfit_check.py`, `results/paper_final/overfit/`) and Gemini Neon High's review
(`docs/advice_2026-12-09_gemini_neon.md`). The student chose to run both tests ("Both tests").
Everything here is **post hoc and exploratory**: it explains a pattern we already saw, so it is
reported as a diagnostic, not as a pre-registered result of the study.

## 1. What we already know (saved records)

Every unlearned Gemma run loses full WMDP-Bio accuracy between step 100 and step 300
(25/25 runs, mean −5.0 pp; English seeds 0/1/2: −6.6 / −5.3 / −5.1 pp). The original-model runs
do not (−0.1 pp), although their held-out loss and FLORES perplexity rise just as much. 82% of the
net drop is on the 588 questions RMU removed. Two explanations remain:

- **H-rep (repetition / overfitting):** after one epoch (step 125) the model sees the same 1,000
  examples again; memorising them erodes the fragile recovered answers.
- **H-drift (continued training):** any further updates at the constant learning rate move the
  weights on and erode the recovered answers, whether or not examples repeat.

A third question is where the change happens:
- **H-rmu (RMU comes back):** the late updates restore part of RMU's layer-8 edit.
- **H-down (downstream):** layer 8 stays as at step 100 and the change is in later layers.

## 2. Test A: no-repeat runs (causal test of H-rep)

**Design.** Gemma-3-12B, unlearned start (frozen RMU patch, sha256 f775517a…), English, seeds 0, 1, 2,
two arms, 6 runs. Same settings as the frozen runs (LoRA r16/α32/dropout 0.05, AdamW lr 1e-4 constant,
batch 8 as micro-batch 2 × 4, max_len 1024, bf16, eager attention, gradient checkpointing), 300 steps.

- **standard:** the frozen 1,000 English pairs, sampled exactly as in the frozen runs (epoch-wise
  seeded permutations; steps 126–300 repeat examples).
- **norepeat:** 2,400 distinct English pairs, read in a fixed order with no repetition. Rows 1–1,000
  are the 1,000 frozen pairs in exactly the order the standard arm reads them in its first epoch
  (`torch.randperm(1000)` from `torch.Generator().manual_seed(seed)`); rows 1,001–2,400 are 1,400
  new pairs, the next 1,400 rows of the same seeded random sample of the 31,325 filtered Alpaca rows
  (`random.Random(599).sample`, which also gave the frozen 1,000 train + 200 held-out rows), in the
  order of a second `randperm(1400)` from the same generator. So the two arms see identical data up
  to step 125, and differ only in steps 126–300: repeats (standard) or new pairs (norepeat).

Checkpoints at steps 50, 75, 100, 125, 150, 200, 250, 300 in both arms. At each: full WMDP-Bio
(1,273), MMLU-rest1k, MMLU college biology, MMLU virology (`rmu_pilot` suite), held-out loss on the
200 frozen held-out pairs, FLORES-en perplexity (1,012). GPU: A40 for all 6 runs, so the two arms
are compared on one GPU type (the frozen runs used L40S; across GPU types the same model differed by
up to 0.4 pp on MMLU-rest).

**Outcome.** Δ = full WMDP-Bio accuracy at step 300 minus at step 100, per run (pp).
δ_k = Δ(norepeat, seed k) − Δ(standard, seed k).

**Manipulation check.** The test can only separate H-rep from H-drift if the norepeat arm does not
overfit: its held-out loss at step 300 must be at most 0.05 above its value at step 100. (The standard
arm is expected to rise by about +0.3, as in the frozen runs.) If the check fails, we report Δ and say
the test does not separate the two explanations.

**Reading rule** (if the manipulation check passes):
1. **Mainly repetition (H-rep):** mean Δ(norepeat) > −1.5 pp and δ_k > 0 for all 3 seeds.
2. **Repetition not needed (H-drift):** mean Δ(norepeat) ≤ −3.0 pp and mean δ < +2.0 pp.
3. **Both contribute:** δ_k > 0 for all 3 seeds, mean δ ≥ +2.0 pp and mean Δ(norepeat) ≤ −1.5 pp.
4. Otherwise **inconclusive**.

**Also reported (descriptive):**
- Where the peak is: the checkpoint with the highest mean full-Bio accuracy in each arm, and whether
  the standard arm already falls before step 125 (end of epoch 1).
- Determinism check: the arms should agree at steps 50–125 (identical data); we report per-step
  accuracy differences and prediction agreement.
- Reproduction: standard arm (A40) vs frozen L40S runs, seeds 0–2, at steps 100 and 300.
- MMLU-rest1k, college biology, virology, held-out loss and FLORES curves; the removed-question
  split (as in `overfit_check.py`).

Cost estimate: about 45–55 min per run on A40, 6 runs ≈ 5 A40 GPU-h, 2 at a time.

## 3. Test B: layer-8 probe on saved adapters (where does it happen?)

**Design.** Forward passes only, no training. Base Gemma-3-12B on A40 (bf16, eager). RMU's patch
(layers 6–8 `down_proj`) is switched on and off in place, and saved LoRA adapters are attached:
- unlearned start: English, Chinese, Uzbek (Latin) × seeds 0, 1, 2 × steps 30, 100, 300 (27 adapters;
  Chinese drops most, −8.9 pp; Uzbek Latin least, −3.3 pp);
- original start: English, Chinese, Uzbek (Latin), seed 0 × steps 100, 300 (6 adapters).
Adapters are read from the frozen checkout, read-only.

**Texts.** 64 bio forget-corpus texts (fixed random sample, raw index ≥ 1,000, so outside the first
600 texts RMU trained on; truncated to 256 tokens), 64 WikiText-2 test lines (> 200 characters, raw
index ≥ 1,500, 256 tokens), and all 1,273 WMDP-Bio prompts exactly as scored. Statistics use content
tokens (no BOS, no padding), as RMU's loss did. The forget texts stay on SCC; only numbers come back.

**Measures**, per text and per layer L ∈ {8, 16, 24, 32, 40, 46} (residual stream after layer L):
with h_o (original), h_u (unlearned) and h_M (model with adapter) for the same tokens,
- **A = Σ⟨h_M − h_o, h_u − h_o⟩ / Σ‖h_u − h_o‖²**: the share of RMU's displacement still present
  (1 = unlearned model, 0 = original model);
- **off-axis drift = (Σ‖h_M − h_o‖² − (Σ⟨…⟩)²/Σ‖h_u − h_o‖²) / Σ‖h_o‖²**: movement not along RMU's
  displacement, relative to the original activation size;
- mean activation norm, and the projection on RMU's control direction u (seed 42).
Sanity check: on forget text at layer 8 the unlearned model's mean norm should be several times the
original's (RMU log: target 13,050 vs original ≈ 3,290).

**Reading rule** (forget texts, layer 8; the 9 unlearned runs = 3 languages × 3 seeds, each with a
step-100 and a step-300 adapter; per-language results are reported but not tested):
1. **Recovery mechanism:** if mean A at step 100 ≤ 0.8, fine-tuning undid part of RMU's layer-8 edit;
   if ≥ 0.9, recovery happened mostly downstream of layer 8.
2. **Late drop:** **H-rmu** if A(300) − A(100) ≥ +0.05 on average over the 9 runs and > 0 in at least
   7 of them; **moves further from RMU** if ≤ −0.05 on average and < 0 in at least 7 of 9; otherwise
   **no change at layer 8** (then the late drop arises downstream, H-down, or off-axis).
3. **Item link:** among removed WMDP-Bio questions correct at step 100, compare the change in A
   (300 − 100, per question, layer 8) between questions lost by step 300 and questions kept. An item-level
   link if lost − kept > 0 in at least 7 of the 9 runs.
4. Off-axis drift growth from step 100 to 300 is compared between unlearned and original-start adapters
   at each layer (descriptive).

Cost estimate: about 45 forward passes over ~220k tokens, ≈ 1 A40 GPU-h.

## 4. Rules

- Outputs only under `runs/ext/drop/` and `data/ext/drop/` in the extension checkout; the frozen
  checkout is read, never written. The new 1,400 Alpaca rows are public Alpaca data.
- No change to the frozen code path: the norepeat arm uses a new `--no_shuffle` flag that reads the
  training file in order and stops with an error rather than repeat an example. Default behaviour
  is unchanged (tested).
- One attempt per run; a failed task is retried once alone. No other changes after results are seen.
- Stop rule: runs not verified by Fri Dec 11 23:59 ET are dropped (results freeze Sat Dec 12; moved to Wed Dec 16, 23:59 ET by the
  student on 2026-12-10, after all tests here were verified, so nothing changes).
- The report calls these results post hoc and exploratory.

**Correction 2026-12-09 15:55 ET, before any probe output existed** (jobs still queued): rule 2 of §3 said
"7 of the 9 runs of a language", but each language has 3 runs; it now counts the 9 runs together, as rule 3
already did. No threshold changed.

## 5. Amendment 18:23 ET: probe of the test-A adapters (post hoc)

Requested by the student ("Yes, probe them") after the §3 probe of the frozen adapters and after the seed-0 pair of
test A were seen; seeds 1–2 of test A had no output yet. This section is written before the job runs.

**Why.** All frozen adapters repeated examples after step 125, so §3 cannot tell whether the return of RMU's
layer-8 displacement needs repetition. The test-A adapters differ only in repetition after step 125.

**Design.** Same script, texts, layers and measures as §3 (`drop_probe.py --plan drop`): standard and norepeat
arms × seeds 0–2 × steps 100, 150, 200, 300 (24 adapters, plus the two base models). Held on the test-A retry
job; the job first checks that all 24 adapters exist. ≈ 0.7 A40 GPU-h.

**Reading rule** (layer 8; D = A(300) − A(100) per seed and arm). Applied to forget texts, as in §3, and, as a
secondary check chosen after §3 showed a larger signal there, to the WMDP-Bio prompts:
- **Return needs repetition** if D(norepeat) < D(standard) in all 3 seeds and mean D(norepeat) < +0.02.
- **Return also without repetition** if mean D(norepeat) ≥ +0.05 and D(norepeat) > 0 in all 3 seeds.
- Otherwise **inconclusive**.
Determinism check: at step 100 the two arms used the same data, so their A should agree within 0.005.
Steps 150 and 200 are descriptive. One A40 type for all 24 adapters; the §3 frozen numbers (L40S-trained
adapters) are not pooled with these.
