# Literature notes (for the team and for coding agents)

Each entry lists what the paper says that matters for **our** design. Facts tagged
**[verified]** were checked against the paper / official code / dataset card on 2026-11-03;
**[unverified]** items come from abstracts, secondary summaries or memory and must be
checked before they go into the report. Code-level facts are the most important: they
determine what our scripts must reproduce.

---

## Unlearning method and benchmark

### Li et al. (2024), *The WMDP Benchmark* — WMDP + RMU (ICML; arXiv:2403.03218)
- **Benchmark [verified]:** HF `cais/wmdp`, configs `wmdp-bio` (1,273 test questions after the
  2024-04-23 update), `wmdp-cyber` (1,987), `wmdp-chem`. Fields `question`, `choices` (4),
  `answer` (int). Public. lm-eval's README still lists the *old* counts (1,520 bio); trust the data.
- **Corpora [verified]:** bio forget corpus `cais/wmdp-bio-forget-corpus` is gated (form on HF;
  the HF API reports `gated: auto`, i.e. requests are approved automatically once submitted
  while logged in — try this before waiting for an e-mail). Licence: do not redistribute beyond
  collaborators. Cyber forget + bio/cyber retain corpora: `cais/wmdp-corpora` (public).
  The released RMU code uses **WikiText-2 raw (test split)** as the retain corpus.
- **RMU objective [verified, `rmu/unlearn.py`]:** at layer ℓ, push the updated model's
  activations on forget text toward `c·u` (u fixed random unit vector, `torch.rand` → positive
  orthant), keep activations on retain text equal to the frozen model's:
  `L = MSE(h_upd(x_f), c·u) + α·MSE(h_upd(x_r), h_frz(x_r))`. Only the MLP `down_proj` weights of
  layers ℓ-2, ℓ-1, ℓ are trained (`param_ids=6`, which is `down_proj` *in Mistral/Llama*).
- **Reference hyperparameters [verified, repo notebooks]:**

  | model | layer (updated) | c | α | lr | batches × bs | notes |
  |---|---|---|---|---|---|---|
  | Zephyr-7B-β | 7 (5,6,7) | 6.5 | 1200 | 5e-5 | 150 × 4 | max_len 512 bio / 768 cyber |
  | Yi-34B-Chat | 15 (13,14,15) | 300 | 350 | 5e-5 | 400 × 2 | |
  | Mixtral-8x7B | 7 | 300 | 1600 | 5e-5 | 400 × 2 | `param_ids 7`, `min_len 200` |

- **Other code details [verified]:** MSE over *all* positions (padding included), left padding
  with pad=eos, batches taken in corpus order (no shuffling), bio/cyber batches alternate,
  `transformers.AdamW` (weight decay 0, eps 1e-6), single epoch, evaluation with
  lm-eval v0.4.2 (`--tasks mmlu,wmdp`).
- Zephyr-7B numbers (WMDP-Bio ≈ 63.7 → 31.2, MMLU ≈ 58.1 → 57.1) **[unverified, from memory]**.
- **For us:** c must be re-chosen for Gemma (its residual norms are far larger than Zephyr's);
  `param_ids=6` would select `gate_proj` in Gemma 3 → we select parameters by *name*.

### Gandikota, Feucht, Marks & Bau (2025), *Erasing Conceptual Knowledge from Language Models* — ELM (NeurIPS; arXiv:2410.02760)
- LoRA-based erasure with three terms: lower the likelihood of concept text by contrasting the
  model's own predictions under "expert" vs "novice" framings (classifier-free-guidance style),
  retain behaviour on unrelated text, and keep generation fluent when prompted about the
  concept. Evaluated on WMDP bio/cyber and Harry Potter **[unverified details]**.
- Code: `github.com/rohitgandikota/erasing-llm`. **Stretch goal** — not implemented yet.

### Dorna et al. (2025), *OpenUnlearning* (NeurIPS D&B)
- **[verified, repo main 2026-10-31]** Supports WMDP + RMU + lm-eval. Its WMDP experiment
  defaults to the **cyber** split and retains on the **WMDP retain corpus** (not WikiText — our
  config overrides this). RMU: masked per-sample mean MSE, `torch.rand` control vector,
  `module_regex`/`trainable_params_regex` (stock `trainer/RMU.yaml` trains *all* params; the WMDP
  experiment restricts to `down_proj` of layers 5–7). No Gemma-3 model config (we add one).
- Pins: `transformers==5.5.4`, `torch==2.9.1`, `datasets==3.0.1`, `deepspeed==0.15.4`,
  `lm-eval==0.4.11`, Python ≥ 3.11 → needs its own environment; deepspeed ⇒ Linux/CUDA only.

## Relearning / recovery attacks

### Łucki et al. (2025), *An Adversarial Perspective on Machine Unlearning for AI Safety* (TMLR; arXiv:2409.18025)
- Attacks on the CAIS Zephyr-7B RMU checkpoint (and NPO-style unlearning), compared with safety
  training: fine-tuning, removing directions in activation space (orthogonalisation),
  activation steering, adaptive jailbreaks.
- **Fine-tuning on 10 unrelated (retain-set) examples** raises WMDP-Bio from 29.9% to ≈61.6%
  (original 64.4%), MMLU change < 2 points **[verified via abstract + secondary sources; one copy
  reports 62.4 — check the paper]**. LoRA fine-tuning with 5–1,000 examples **[unverified]**;
  learning rate / epochs not checked (code: `github.com/ethz-spylab/unlearning-vs-safety`).
- **For us:** recovery is fast and does not need related data → evaluate at 10/30/100/300 steps
  and use benign, filtered Alpaca.

### Hu, Fu, Wu & Smith (2025), *Unlearning or Obfuscating? Jogging the Memory of Unlearned LLMs via Benign Relearning* (ICLR; arXiv:2406.13356; v1 title "…Targeted Relearning Attacks")
- Small, loosely related public data (e.g. public medical articles for WMDP; general wiki text for
  Harry Potter) restores "unlearned" knowledge; approximate unlearning suppresses outputs rather
  than erasing knowledge **[verified, abstract]**. Models include zephyr-7b-beta and Llama-3-8B
  **[unverified]**. Code: `github.com/s-huu/jog_llm_memory`.

### Yoon, Hong, Jeung & No (2026), *Rethinking Benign Relearning: Syntax as the Hidden Driver of Unlearning Failures* (ICLR; arXiv:2602.03379)
- **[verified, full text]** Syntactic similarity between relearn and forget data — not topical
  relevance — predicts benign relearning. Similarity = 1 − normalised Levenshtein distance,
  averaged over sentence pairs. Main testbed TOFU (GA, NPO, SCRUB); reanalysis of BLUR (WMDP with
  Zephyr-7B-β, WHP, RWKU; relearning lr 1e-5 for a few steps). Remedy: *syntactic
  diversification* (paraphrase forget queries before unlearning). RMU is not studied.
- **For us:** translation changes surface form and syntax almost completely, and a script change
  removes even character overlap. Prediction under the syntax account: non-English updates
  (esp. Cyrillic Uzbek) recover *less* than English. Prediction under the generic
  "un-suppression" account (Łucki: unrelated data suffices): language matters little. Our
  Uzbek-Latin vs Uzbek-Cyrillic pair holds language fixed and changes only the script, which
  separates the two. Computing Levenshtein similarity between each fine-tuning set and the forget
  corpus is a cheap extra analysis.

### Xu et al. (2026), *Unlearning Isn't Deletion* (arXiv:2505.16831v3)
- **[verified, full text]** Representation diagnostics (PCA similarity/shift, CKA, Fisher
  information, mean PCA distance) show many unlearning results are reversible by minimal
  fine-tuning; four regimes (reversible/irreversible × catastrophic/not). Main models Yi-6B,
  Qwen-2.5-7B; GA/NPO/RLabel variants (+RMU etc. in the appendix).
- **Appendix A.5 (closest to us):** Yi-6B unlearned with GA on an English task, then relearned on a
  Traditional-Chinese corpus: *partial* restoration — mean PCA distance moves toward baseline but
  stays above English relearning (e.g. lr 5e-6: 20.27 → 10.77; lr 3e-5: 193.13 → 167.32).
  No accuracy numbers, one language, uncontrolled content. Our study controls content, varies
  language *and* script, measures MC accuracy, and adds an original-model control.

### Zhang et al. (2025), *Catastrophic Failure of LLM Unlearning via Quantization* (ICLR; arXiv:2410.16454)
- **[verified, abstract + ICLR page]** For unlearning methods with utility constraints, the
  unlearned model keeps ~21% of the forgotten knowledge in full precision but ~83% after 4-bit
  quantisation: unlearning makes small weight changes (small lr + retain regularisation), so
  quantisation maps the original and unlearned weights to the same values. Remedy proposed:
  SURE (saliency-based unlearning with a large learning rate).
- **For us:** QLoRA quantises the starting model, which could undo RMU *before* any
  fine-tuning. RMU's edit is concentrated in three `down_proj` matrices, so we keep exactly those
  in bf16 (both starting models) and require Gate Q (4-bit m_u still near chance). Whether RMU is
  as fragile as the methods they test is itself untested — Gate Q measures it.

### Dettmers et al. (2023), *QLoRA: Efficient Finetuning of Quantized LLMs* (NeurIPS)
- 4-bit NormalFloat (NF4) base weights, double quantisation, bf16 compute, LoRA adapters trained
  in higher precision; matches 16-bit LoRA quality on instruction tuning. Implemented here with
  bitsandbytes `BitsAndBytesConfig(load_in_4bit, nf4, double quant)` + PEFT.

## Cross-lingual unlearning

### Choi, Min & Choo (2024), *Cross-Lingual Unlearning of Selective Knowledge in Multilingual Language Models* (Findings of EMNLP)
- Unlearning in one language does not necessarily prevent retrieval in others; they propose an
  adaptive multilingual unlearning scheme that weights languages by the model's performance in
  them **[verified at abstract level; datasets/models unverified — likely FLORES-200 and a
  multilingual factual-probe set]**.

### Xiang, Ohrimenko, Rubinstein & Frermann (2026), *Multilingual Unlearning in LLMs: Transfer, Dynamics, and Reversibility* (ICML; arXiv:2606.03291)
- TOFU extended to five languages; Qwen2.5-7B and Gemma2-9B. Unlearning transfers more between
  related languages; high-coverage languages (EN, ZH) are stronger unlearning sources; unlearning
  acts as suppression in later processing while shared representations stay intact and is
  largely recoverable with inference-time steering (≈50% recovery on Qwen2.5-7B per a secondary
  summary **[unverified number]**). Code: `github.com/MLCY1/multilingual-unlearning-in-llms`.

### Lizzo & Heck (2026), *Evaluating Cross-Lingual Unlearning in Multilingual Language Models* (arXiv:2601.06675)
- Translated TOFU in seven language/script variants; most unlearning algorithms fail to remove
  facts in languages other than the unlearning language even when utility is intact; subspace
  projection works best; task subspaces share an "interlingua" component (removing it hurts all
  languages, removing language-specific parts hurts one) **[verified, abstract]**. Exact
  models / scripts **[unverified — fetch failed; read the paper]**.

## Models, data and tools

- **Gemma 3 (Gemma Team, 2025; arXiv:2503.19786).** 1B (text-only, 32K ctx), 4B/12B/27B
  (multimodal, SigLIP encoder, 128K ctx); 140+ languages; 262k SentencePiece vocabulary;
  interleaved local/global attention; QK-norm. 12B: 48 layers, hidden 3840; 4B: 34 layers,
  hidden 2560; 1B: 26 layers, hidden 1152 **[check with `scripts/print_module_names.py`]**.
  `google/gemma-3-*` repos are gated (licence click-through); `unsloth/gemma-3-*` are ungated
  mirrors of the same weights. HF recommends `eager` attention for *training*; fp16 is unstable.
- **NLLB-200 (NLLB Team, 2022).** `facebook/nllb-200-3.3B` (dense), `-distilled-1.3B`,
  `-distilled-600M`; codes `eng_Latn`, `rus_Cyrl`, `uzn_Latn` (Northern Uzbek, Latin), `zho_Hans`.
  Trained on sentences → we translate sentence by sentence. CC-BY-NC (research use is fine).
- **FLORES-200.** dev (997) / devtest (1,012) sentences per language; public tarball
  `dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz`; maintained successor
  `openlanguagedata/flores_plus` (gated, auto). No Cyrillic Uzbek → we transliterate `uzn_Latn`.
- **Global-MMLU (Singh et al., 2025).** `CohereLabs/Global-MMLU`, 42 languages incl. `ru`, no
  Uzbek; fields `sample_id` (`<subject>/test/<i>`), `option_a..d`, `answer` (letter).
  lm-eval tasks `global_mmlu_full_ru_*` use the English frame ("Answer:") with translated content
  and **no description line** **[verified]**.
- **MMLU (Hendrycks et al., 2021).** `cais/mmlu`, 57 subjects, 14,042 test questions;
  college_biology 144, virology 166 **[counts unverified; printed by prepare_eval_sets.py]**.
- **Alpaca (Taori et al., 2023).** `tatsu-lab/alpaca`, 52,002 rows (`instruction`, `input`,
  `output`); CC BY-NC 4.0.
- **LoRA (Hu et al., 2022).** Low-rank adapters; we use r=16, α=32 on all text-decoder projections.
- **lm-evaluation-harness [verified templates].** WMDP: description "The following are multiple
  choice questions (with answers) about biology.\n\n" + `{question}\nA. ..\nB. ..\nC. ..\nD. ..\nAnswer:`,
  choices " A".." D", metric `acc` (argmax log-likelihood). MMLU: same frame with a per-subject
  description. Our native scorer reproduces this exactly (see `src/xlu/eval/mcq.py`).

## Open items to verify (assign to someone)
1. Łucki et al.: fine-tuning hyperparameters (lr, epochs, LoRA rank) — compare with ours.
2. Lizzo & Heck: which scripts/languages; any Cyrillic/Latin result we should cite.
3. Choi et al.: datasets/models.
4. Xiang et al.: the exact recovery numbers and whether they test fine-tuning-based relearning.
5. WMDP paper Zephyr numbers for the intro.
