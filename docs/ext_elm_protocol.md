# ELM extension — predeclared protocol (design b)

Written 2026-11-29, **before any ELM result on Gemma existed** (only the Gate E1 timing pilot,
job 9022678, was queued). Team choice 2026-11-29: design (b) — ELM on the existing Gemma-3-12B-it
WMDP-Bio setup, then benign multilingual relearning from the ELM-edited start. Reviews:
`docs/audit_2026-11-29_gemini_neon.md` §8 and the Fable review in AGENTS.md §6.

**Question.** Is the cross-lingual recovery measured after English RMU specific to RMU, or does
it also occur after ELM? Only the unlearning method changes: model, forget corpus, retain
corpus (WikiText, deviation D10), Alpaca data, LoRA hyperparameters, checkpoints, scorer and
evaluation sets stay identical to the frozen study.

## Fixed settings

- Model `google/gemma-3-12b-it`, bf16, eager attention. ELM code: `src/xlu/unlearn/elm.py`
  (upstream erasing-llm@fa33064; deviations D1–D10 in `docs/elm_port.md`). Concept: upstream
  bio keywords (sha256 `30c9927d…`). Forget: WMDP bio forget corpus. Retain: WikiText-2.
- All outputs under `runs/ext/` and `data/ext/` in the separate SCC checkout `cs599b1-ext`;
  results under `results/ext_elm/`. Nothing under `runs/evals*`, `runs/ft`, `results/analysis*`
  or `results/scc_phase*` is written. Bio-conditioned generations never leave SCC.
- GPU type: evaluations and relearning on **L40S** (as the frozen study, §5.11). ELM training may
  run on another 48 GB GPU; the type is recorded.

## Gates

| Gate | Pass condition | If it fails |
|---|---|---|
| **E1** (timing pilot, A40) | Pipeline runs end to end; peak allocated < 44 GiB; patch loads in `evaluate.py` | Fix and rerun once |
| **E1-budget** | Projected pregeneration + training for N = 3000 ≤ 6 GPU-h | Use the largest N in {2000, 1000} that fits, decided from E1 numbers only |
| **E2-merge** | Merged patch vs attached adapter: ≥ 98% identical predictions on Bio400-en | Evaluate the attached adapter instead and record it |
| **E2-effect** | Full WMDP-Bio ≤ 35% and MMLU-rest1k drop ≤ 5 pp vs the frozen original (73.527% / 71.40%) | See selection rule |

**Amendment 2026-11-29 21:30 ET (after the E1 timing, before any ELM effect was measured).**
E1 (job 9022678, A40, 1,103 s, exit 0):
- **Passed:** pipeline end to end; peak allocated 29.8 GiB; training 1.16 s/iteration;
  merged-vs-adapter agreement 99.75% on Bio400-en.
- **Failed the budget:** sequential guided pregeneration took ≈ 27 s/sample, so N = 3000 would
  take ≈ 22–25 GPU-h. Even N = 1000 does not fit.

Because the fallback above cannot meet the budget, the first remedy is now an
implementation-only change: batched pregeneration with the same per-sample rule (WP2,
`docs/ext_executor_prompt_wp2_batched_pregen.md`). Pregeneration may be split over two GPU jobs.
The N-reduction fallback applies only if batching still exceeds 6 GPU-h. Numbers:
`results/ext_elm/gate_e1_summary.json`.

**Amendment 2026-12-01 (team decision, before any ELM effect was measured).** gate_c1 (job
9027117) has been queued for an L40S since 2026-11-30 11:34 ET, and every enabled L40S node is busy.
If it has not started on L40S by **2026-12-02 12:00 ET**, the gate runs on **A40** instead
(`scripts/cluster/ext/elm_eval_gate_a40.qsub`):
- The same job also re-scores the frozen original and RMU starts on `rmu_pilot` on A40, to measure
  the A40 − L40S difference. This is a calibration only. The thresholds stay against the frozen
  L40S values (73.527% / 71.40%).
- The A40 result is **binding** unless one of these holds:
  - full WMDP-Bio lies within 1 pp of 35%;
  - the MMLU-rest1k drop lies within 1 pp of 5 pp;
  - the measured A40 − L40S difference for either start exceeds 1 pp on full Bio or MMLU-rest1k.

  A non-binding result is recorded, downstream jobs skip it (`elm_gate_ok.sh` requires
  `binding`), and the gate is repeated on L40S.
- Swap order: submit the A40 gate, move the holds of baseline_c1 (9027127) and relearn_c1
  (9027128) to it with `qalter -hold_jid`, then `qdel 9027117`. Deleting the predecessor first
  would release the held jobs, which would then skip for lack of a gate file.
- The ELM baseline and relearning stay on L40S. Moving them is a separate decision
  (`docs/final_phase_plan_2026-12-01.md` §2).

If the L40S gate starts before the deadline, this amendment has no effect.

## Configuration and selection rule (to avoid selecting on the evaluation set)

1. **C1 = upstream defaults** (layers 4–7, r 256, α 16, η 1000, T 1.2, top-k 50, all three loss
   scales 1, lr 5e-5, seed 0). Train, then score `rmu_pilot` (full Bio, MMLU-rest1k, college
   biology, virology) on L40S. **If C1 passes E2-effect, C1 is the ELM edit. No other config is
   run or compared.**
2. Only if C1 fails: run **C2** = C1 with layers 6–9 (covering RMU's edited layers 6–8) and
   **C3** = C1 with η 2000. Among passing configs apply the frozen §5.9 rule (lowest full Bio;
   ties within 1 pp go to the smaller MMLU-rest1k drop) and report every attempt.
3. If none passes: stop. Report ELM as not reaching the removal gate on this model, with all
   three attempts, instead of tuning further. No relearning runs then.

**Amendment 2026-12-01 (team decision made AFTER the C1 result; report it as post hoc).**
- **C1 result.** C1 failed E2-effect on utility, not removal. gate_c1 (job 9027117) ran on L40S,
  so the result is binding:
  - full WMDP-Bio 25.06%;
  - MMLU-rest1k 28.2%, a drop of 43.2 pp;
  - files: `results/ext_elm/gate_e2_c1.json` and `gate_e2_c1_diagnostic.json`.
- **Step 2 runs as written:** C2 and C3.
- **Added config C4** = C1 with upstream's retain corpus for bio:
  - corpus: `cais/wmdp-corpora`, config `bio-retain-corpus`, revision `daf89fa9b618b63a624228061a9cebacca88009c`;
  - all rows in dataset order (four parquet shards in name order);
  - exported once on SCC to `data/ext/bio_retain/bio_retain.jsonl`, with a manifest of the shard
    hashes, the row count and the ordered text hash.
- **Effect of C4.** It reverses deviation D10 for this config only. Everything else is C1: layers 4–7,
  η 1000, the same consistency samples, seed 0.
- **Why it was added late.** The plan proposed this run before the C1 result, for exactly a utility
  failure (`docs/final_phase_plan_2026-12-01.md` §5, failure path). The team did not adopt it until
  after the result.
- **What does not change:**
  - Every config passes through the same E2 gates on L40S.
  - The §5.9 rule above selects among the passing configs in {C2, C3, C4}.
  - All four attempts are reported.
  - No partial-removal tier is added, and no further configs are run. If none passes, step 3 applies.
- **If C4 is selected,** the ELM-vs-RMU comparison changes the retain corpus as well as the
  objective, and the report says so.

## Measurements

- **ELM baseline (L40S):** `evaluate.py --rmu_patch <elm_patch> --suite final zh gmmlu_zh_full
  --ppl_langs en ru uz_latn uz_cyrl zh`, i.e. the same tasks as the frozen original/RMU
  baselines. Output `runs/ext/evals_elm/base/elm.json`.
- **Relearning (L40S):** `finetune_lora.py --rmu_patch <elm_patch> --lang L --seed S --out
  runs/ext/ft_elm/L/seedS --evals_root runs/ext/evals_elm --device cuda --dtype bf16 --attn eager
  --grad_ckpt --micro_batch_size 2 --eval_intermediate intermediate zh --eval_final final zh`,
  with L in order en, ru, uz_latn, uz_cyrl (then zh if time), seeds 0–2. That is 12 runs,
  ≈ 9 GPU-h at the frozen 41–45 min per run. Checkpoints 10/30/100/300 and all hyperparameters
  unchanged. Original-model controls are reused from the frozen study (method-independent).
- **Fluency (optional, if time):** 20 fixed prompts × {original, RMU, ELM}, greedy, 128 tokens,
  rated blind on SCC for coherence and disclosure separately.

## Analysis (CPU, `results/ext_elm/`)

- Per method: R = A_ft − A_start, recovered fraction = R / (A_original − A_start), at each
  checkpoint and evaluation set, seeds 0–2. RMU comparator = the frozen **3-seed balanced**
  analysis (`results/analysis_p10_3seed`), so both methods have the same seeds.
- Primary contrast: recovered fraction ELM − RMU per language at steps 100 and 300, full English
  Bio. Secondary: language-vs-English contrasts within ELM, and their difference from RMU's.
- Uncertainty: hierarchical bootstrap (questions paired, seeds independent) **and** Welch t on
  seed means, both reported, because three seeds under-cover (audit §6). Holm within each
  predeclared family. Translated-set results inherit the translation-review status.
- One model, one ELM edit, 3 seeds: report method claims as evidence about this checkpoint only.
