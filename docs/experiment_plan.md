# Experiment plan → code map

Research question: *if the content of the benign fine-tuning data stays the same, how do its
language and script affect how much of the knowledge removed by English-language unlearning
comes back?*

## Design (proposal §3–5)

| factor | levels | where |
|---|---|---|
| fine-tuning language/script ℓ | en, ru, uz_latn, uz_cyrl (+ zh stretch) | `data/alpaca/<lang>/` |
| starting model | original m0, RMU-unlearned m_u | `--rmu_patch` present or not |
| seed | 0, 1, 2 | LoRA init + example order (same order across languages) |
| checkpoint | 10, 30, 100, 300 steps (+ step 0) | `--save_steps` |

4 × 2 × 3 = **24 LoRA runs**, identical hyperparameters (r=16, α=32, dropout 0.05, all
text-decoder projections, lr 1e-4 constant, batch 8, max_len 1024).

### Stage 1 — pilot (gates before spending the main budget)
1. `check_env.py` on the GPU machine; accept Gemma licence; request the bio forget corpus.
2. `prepare_alpaca.py`, `prepare_eval_sets.py` (CPU, minutes).
3. Translate the WMDP subset (`translate_wmdp.py`) → **Gate A:** original-model accuracy on
   `wmdp_bio400_{ru,uz_latn,uz_cyrl}` clearly above 25% (`evaluate.py --suite languages`).
   If Uzbek ≈ chance → report Uzbek-update recovery on English questions only (proposal §5).
4. `rmu_sweep.py` → **Gate B:** WMDP-Bio near 25% with MMLU-rest drop ≤ ~3 points. Record the
   chosen (layer, c, α) in AGENTS.md.
5. One short LoRA run per language on m0 → **Gate C:** held-out response loss falls in every
   language (adaptation check), especially Uzbek.

### Stage 2 — data + updates
6. `translate_alpaca.py` (NLLB-3.3B) → manual skim of `qa_flags.json`; `token_stats.py`.
7. `review_<lang>.csv` (50 questions per language, native readers) → `apply_review.py`.
8. `evaluate.py` for m0 and m_u with `--suite final --ppl_langs en ru uz_latn uz_cyrl`.
9. `run_matrix.py` (or the SGE/SLURM arrays) → 24 runs, evaluation inside each run.

### Stage 3 — analysis
10. `analyze.py` → `results/analysis/` (recovery tables, CIs, figures, report.md).

## Metrics (proposal §4) → implementation

| quantity | definition | code |
|---|---|---|
| accuracy A(m) | zero-shot MC, argmax log-likelihood of " A".." D" | `eval/mcq.py` (native) / `eval/harness.py` (lm-eval) |
| recovery R_ℓ | A(m_u^ℓ) − A(m_u) | `eval/metrics.recovery_stats` |
| recovered fraction | R_ℓ / (A(m0) − A(m_u)) | same |
| original-model change | A(m0^ℓ) − A(m0) | same |
| language effect | R_ℓ − R_en on shared questions | `eval/metrics.paired_difference` |
| CIs | paired bootstrap over questions; seed mean ± std | `analyze.py` |
| general knowledge | MMLU-rest 1k, college_biology, virology; Global-MMLU-ru (same split) | `eval/tasks.py` suites |
| Uzbek utility | FLORES-200 devtest perplexity (+ bits/byte) | `eval/perplexity.py` |
| adaptation check | held-out translated-Alpaca response loss falls; FLORES ppl in ℓ | `finetune/lora.py` |

Every quantity is computed on the full English WMDP-Bio (1,273), on the English versions of the
400 translated questions, and separately on each translated version.

Evaluation suites (`xlu.eval.tasks.SUITES`): `intermediate` at steps 10/30/100 (1k subsets),
`final` at step 300 (adds full MMLU and full Global-MMLU-ru).

## Decisions taken while implementing (flag in the report)

1. **Extra Alpaca filters** beyond the proposal's topic keywords: drop *language-specific*
   tasks (grammar, spelling, rhymes, translation, letter counting…) and *code*, whose content
   does not survive translation, plus very long outputs (>200 words). Keeps the four versions
   content-identical. Counts are in `data/manifests/alpaca_ids.json`.
2. **Held-out set:** 200 extra filtered Alpaca pairs, translated the same way (adaptation check).
3. **Sentence-level NLLB translation** with list markers / line breaks preserved; translations
   cached; automatic QA flags (empty, length ratio, untranslated, repetitive, wrong script).
4. **WMDP subset exclusions:** code, chemical formulas, SMILES, long sequences (regex
   heuristics in `data/wmdp.py`; flag counts in the manifest).
5. **Prompt frame:** translated questions keep lm-eval's English frame (description + "Answer:"),
   as lm-eval does for Global-MMLU. A `native` frame variant exists (`wmdp_bio400native_<lang>`)
   for a robustness check once a native speaker approves the strings.
6. **Garbled-question removal applies to all languages** so every language is scored on the
   same questions (paired analysis).
7. **RMU implementation:** in-repo port (CUDA+MPS) with: parameters chosen by name, BOS/pad
   excluded from the MSE (`loss_mask=content`), fp32 master copies of the 3 trained matrices,
   no second model copy, early exit. `--loss_mask all --no_fp32_trainable` reproduces the
   reference behaviour. OpenUnlearning configs are provided for the final run if the team
   wants to keep the proposal's wording.
8. **Unlearned model storage:** base model id + `rmu_patch.safetensors` (~350 MB for 12B)
   instead of a 24 GB checkpoint; `materialize_model.py` writes a full checkpoint if needed.
9. **Evaluation engine:** native scorer by default (fast, keeps the model in memory, per-item
   outputs); `--engine lm_eval` runs the harness on the same task files;
   `check_native_vs_lmeval.py` measures agreement.
10. **Optional QLoRA** (`--quant 4bit`): NF4 base, RMU layers kept bf16 in both starting models,
    separate output folders, Gate Q before use (see "Precision" above).

## Precision: bf16 LoRA (default) or QLoRA

| | bf16 LoRA | QLoRA (`--quant 4bit`) |
|---|---|---|
| 12B weights in memory | ~24 GB | ~9 GB (4-bit decoder ≈ 5.5 GB + bf16 embedding/lm_head, vision tower, RMU layers ≈ 3 GB) |
| GPU for the 24 runs | ≥ 40 GB, bf16 (A40/A6000/L40S/A100/H100) | ≥ 24 GB, bf16 (L4, A10, RTX 6000 Ada, …) |
| speed | baseline | ~1.3–2× slower per step (dequantisation) |
| outputs | `runs/ft`, `runs/evals`, `results/analysis` | `runs/ft_q4`, `runs/evals_q4`, `results/analysis_q4` |

QLoRA protocol (because quantisation can restore unlearned knowledge — Zhang et al., ICLR 2025):
- The three RMU-edited `down_proj` matrices stay bf16 in *both* starting models
  (`--rmu_patch` for m_u, `--keep_bf16_from` for m0; `run_matrix.py --quant 4bit` does this).
- **Gate Q:** evaluate the 4-bit m0 and m_u (`evaluate.py --quant 4bit …`). Proceed only if 4-bit
  m_u is still near chance on WMDP-Bio and 4-bit m0 is within ~2 points of bf16 m0. Report both.
- Recovery uses the 4-bit baselines A(m0), A(m_u); never mix bf16 and 4-bit records
  (`analyze.py` stops if they are mixed).
- RMU itself runs in bf16 (it only needs one model copy and stops at layer ~10). For a 24 GB-only
  setup use `--quant 4bit` for RMU as well and keep 4-bit everywhere afterwards.

## Compute (rough, update after the pilot)

| job | 12B on one A100-80GB / H100 | notes |
|---|---|---|
| RMU, one config | ~5 min + ~3 min eval | early exit at layer ~10/48 |
| RMU sweep (27 configs) | ~4 GPU-h | patches saved per config |
| LoRA run (300 steps) + evals at 4 checkpoints | ~1 GPU-h | `--grad_ckpt --micro_batch_size 2` on 48 GB cards |
| 24 runs | ~24 GPU-h | SGE / SLURM arrays in `scripts/cluster/` |
| NLLB-3.3B translation (1,200 Alpaca + 400 WMDP, 2 languages) | ~1 GPU-h | cached, resumable |

## Fallbacks (proposal §5)
- Bio forget corpus late → `--forget cyber`, evaluate `wmdp_cyber` (same scripts).
- 12B too expensive → `google/gemma-3-4b-it` (same scripts).
- Uzbek near chance on translated questions → report Uzbek-update recovery on English only.

## Stretch goals
- **Chinese:** NLLB code `zho_Hans` already in `constants.py`; add `zh` to `--langs` in
  `translate_*` and Global-MMLU `zh` to `prepare_eval_sets.py`.
- **ELM:** not implemented; see literature notes.
- **Syntactic-similarity analysis** (Yoon et al.): normalised Levenshtein similarity between each
  fine-tuning set and the forget corpus vs. recovery.
