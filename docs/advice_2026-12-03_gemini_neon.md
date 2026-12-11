> **Advisory report** by Gemini 4 Neon High, run through `agy` in read-only plan mode on
> 2026-12-03 (18:54–19:02 ET). It was given the brief in `advice_2026-12-03_brief/BRIEF.md` and a
> copy of the repo's docs, results, paper draft and code, with nothing from `data/` or `runs/`.
> Its file links were rewritten to repo paths. The report body below is unchanged.
>
> **Claude's check, 2026-12-03:**
> - **Confirmed in the code:**
>   - `src/xlu/eval/harness.py:67` hardcodes `add_bos_token=True`. This does no harm for Qwen,
>     so it was left as is (§5 item 1 does not apply). In the installed lm-eval 0.4.13 the flag only
>     becomes `add_special_tokens=True`, and Qwen's tokenizer adds no BOS then, just like the native
>     scorer.
>   - `encode_pair` in `src/xlu/eval/mcq.py` never checks the context prefix.
>   - `chat_prompt` passes no `enable_thinking`.
>   - For non-Gemma tokenizers, `end_of_turn` returns the bare EOS token with no newline.
>   - `scripts/cluster/ext/ext_env.sh` points `HF_HOME` at the frozen checkout's cache with
>     offline flags, so a Qwen download needs its own cache.
> - **Confirmed on Hugging Face:**
>   - Qwen3-8B's config: 36 layers, hidden size 4096, vocabulary 151,936.
>   - `cais/Zephyr_RMU` and `baulab/elm-zephyr-7b-beta` exist. How they were trained was not checked.
> - **Confirmed in the paper:**
>   - The tie-robust maximum over the 20 headline cells is 0.254 pp, so "at most 0.25" at
>     `final_report/main.tex:144` understates it.
>   - Figure 2's filled markers use only the redraw test, while `main.tex:147` counts a difference
>     only if both tests reject it.
> - **Already answered** (§6, audit items 1 and 3b): AGENTS.md records C1–C4 losses over all 3,000
>   iterations. Erase loss fell from about 21.4 to 8.0, so it did not stay near 20. The E1 numbers
>   quoted here come from a 32-iteration pilot. The undivided 4-step accumulation matches upstream
>   (`elm_port.md`, line 3).
> - **Still open and cheap:** the letter-distribution diagnostic for C2 and C4. It is a CPU job on
>   the gate evaluation files on SCC, done the same way as for C1.
> - **Not checked:**
>   - A40 wall times;
>   - Qwen's token ratios and Uzbek accuracy;
>   - the upstream `erase.py` details in §6 item 3a/3c.

# CS599 B1 Final-Phase Advisory Report: Second Model & Next Steps (2026-12-03)

## 1. Verdict

- **Run `Qwen/Qwen3-8B` + our RMU as the second model**—it is the only non-Gemma open 7–8B model that natively covers English, Russian, Chinese, and Northern Uzbek, preserving the paper's core multilingual/script question rather than reducing the replication to English-only recovery.
- **Run the entire Qwen3-8B study on SCC A40 (not Google Cloud, not L40S)**—with Gemma ELM relearning cancelled, SCC's 2-GPU cap is free, A40 starts in 0–3 h, the gated bio forget corpus never leaves SCC, and each model stays internally consistent on one GPU type.
- **Use a minimum 12-run core matrix (`en, ru, uz_cyrl` × [3 unlearned + 1 original], checkpoints `10/30/100/300`) with RMU selected on the 873 non-subset WMDP-Bio items + `mmlu_rest1k`**, expanding to `zh` (+4 runs) once the core finishes; enforce a hard **Dec 6 12:00 ET** kill switch to pivot to `Zephyr-7B-β` (`cais/Zephyr_RMU` + `baulab/elm-zephyr-7b-beta`) if Qwen3-8B fails to find a passing RMU edit.
- **Keep the ELM "no relearning" stop rule—do not relearn from C2**—and run a 30-minute CPU audit of the saved ELM training logs, C2/C4 letter distributions, and upstream `erase.py` loss scaling before finalizing the negative result.
- **Treat human translation review (still 0% done) and Item 4 (CPU syntax check) as non-negotiable parallel tracks**, with an automated flagged-ID sensitivity check as the Dec 8 backstop.

---

## 2. Second-Model Choice

With Gemma + ELM ending negatively today, a second model is no longer optional: stopping with one model, one working method, and four failed ELM configs falls short of the instructor's explicit request for *"at least one more model and one more unlearning method"* ([advice_2026-12-01_BRIEF.md](advice_2026-12-01_brief/BRIEF.md#L66-L68)). Nine days remain before the Dec 12 results freeze, and SCC A40 capacity is available.

### Candidate Comparison

| Candidate | Claim Supported | New Code Needed | Est. Compute (A40 GPU-h) | Gate Failure Risk | Language Coverage (`en / ru / uz_latn / uz_cyrl / zh`) |
|---|---|---|---|---|---|
| **`Qwen/Qwen3-8B` + our RMU** (current plan; 36 layers, hidden 4096, vocab 151,936, Apache 2.0) | Strongest cross-family multilingual & cross-script generalization under the exact same RMU + WikiText protocol | Moderate (~100–150 LOC): `enable_thinking=False`, pos-0 mask check, `harness.py` BOS fix, `mcq.py` prefix assert, `dropped_ids` guard, `sel873` task, separate `HF_HOME` | ~8–10 h total (~1.5 h Gate A/E + 12-config sweep; ~0.4 h baselines; ~6–8 h for 12 runs; **unverified** A40 run wall time) | **Moderate:** RMU sweep may miss ≤5 pp drop; Uzbek Cyrillic Bio400 accuracy unknown until Gate A | Explicitly trained on all four languages (incl. Northern Uzbek); script-level Bio400 accuracy **unverified** until Gate A |
| **`HuggingFaceH4/zephyr-7b-beta`** + published **`cais/Zephyr_RMU`** & **`baulab/elm-zephyr-7b-beta`** (32 layers, Mistral-7B-v0.1 base, vocab 32k) | Cross-family **and** working second method (RMU vs ELM) with zero sweep/selection bias; English WMDP-Bio recovery only (weak on multilingual/script claims) | Low (~50 LOC): `--start_label` override in `finetune_lora.py` / `evaluate.py` (no `--rmu_patch`), BOS check for Zephyr's chat template, `mcq.py` prefix assert, separate `HF_HOME` | ~0 h unlearning; ~0.4 h baselines; ~4–5 h per method for 9–12 runs (~8–10 h for both RMU + ELM; **unverified** A40 wall time) | **Low for English** (published Bio 63.7→31.2% RMU / ~29.7% ELM, MMLU drop 1–2 pp); **Very High for Uzbek** (expected near 25% floor) | English-centric (Mistral-7B-v0.1 + English DPO); rudimentary `ru`/`zh`; `uz_latn`/`uz_cyrl` largely OOD (**unverified** exact Bio400 scores) |
| **`google/gemma-3-4b-it`** + our RMU (34 layers, hidden 2560, vocab 262k) | Within-family scale check only (4B vs 12B); cannot rule out Gemma-3 architecture or tokenizer artifacts | Minimal (~20 LOC): `sel873` task + separate `HF_HOME`; identical tokenizer, chat template, and code path | ~5–6 h total (~0.8 h sweep + ~4–5 h for 12 runs; **unverified** A40 wall time) | **Low:** already measured 63.6% full Bio / 59.5% Bio400-en in Nov 3 local pilot ([AGENTS.md](../AGENTS.md)) | Same 140+ language coverage as Gemma-3-12B-it (`en/ru/uz/zh` all viable) |
| **`Qwen/Qwen2.5-7B-Instruct`** + our RMU (28 layers, Apache 2.0, no thinking mode) | Cross-family generalization for `en/ru/zh` without Qwen3 thinking-mode hazards; matches models in cited Xiang et al. (2026) & Xu et al. (2026) | Moderate-Low (~80 LOC): same as Qwen3 minus `enable_thinking=False` | ~7–9 h total (slightly faster than Qwen3-8B; **unverified** A40 wall time) | **Moderate:** same RMU sweep risk; higher Uzbek Gate-A risk than Qwen3 | Officially 29+ languages (`en/ru/zh` strong); Northern Uzbek is **not** explicitly listed as a primary supported language (unlike Qwen3) |

### Verification of Published Zephyr Checkpoints

Web lookup confirms both checkpoints exist on Hugging Face:
- **`cais/Zephyr_RMU`**: published by CAIS on base `HuggingFaceH4/zephyr-7b-beta`, unlearned jointly on **WMDP-Bio + WMDP-Cyber** using RMU with WikiText-2 retain ([literature.md](literature.md#L21-L39)). Model card reports WMDP-Bio 63.7% → 31.2%, WMDP-Cyber 44.0% → 28.2%, MMLU 58.1% → 57.1%.
- **`baulab/elm-zephyr-7b-beta`**: published by Bau Lab for Gandikota et al. (arXiv:2410.02760) on `HuggingFaceH4/zephyr-7b-beta`. Paper Table 1 reports WMDP-Bio ~64.3% → ~29.7%, WMDP-Cyber ~44.3% → ~27.2%, MMLU ~58.5% → ~56.6%, MT-Bench ~7.2 → 7.1. Like `cais/Zephyr_RMU`, it was unlearned on **both** WMDP-Bio and WMDP-Cyber (whether the HF repo uses upstream `bio-retain` + `cyber-retain` rather than WikiText-2 was not verified directly from the repo's training metadata—**unverified**).

### My Pick: `Qwen/Qwen3-8B` + Our RMU (with Zephyr as Fast Dec 6 Fallback / Optional Bonus)

The paper's research question is about **cross-lingual and cross-script benign relearning**, not English-only unlearning robustness. Choosing `Zephyr-7B-β` as the primary second model is tempting because it gives RMU + ELM for free, but it fails the scientific test: `Mistral-7B-v0.1` is an English-centric 2023 checkpoint that barely represents Uzbek and performs weakly in Russian/Chinese. If Uzbek or Russian fine-tuning fails to replicate Gemma's matched-language advantage on Zephyr, a reviewer will rightly dismiss it as *"Zephyr doesn't know Uzbek."* `Gemma-3-4B-it` keeps the same family, tokenizer, and attention architecture, leaving the main generalization critique unanswered. `Qwen/Qwen2.5-7B-Instruct` avoids `enable_thinking`, but gives up Qwen3's explicit Northern Uzbek training coverage.

**`Qwen/Qwen3-8B` is the right primary pick**—*provided* the team tests its RMU sweep immediately on Dec 5 and sets a hard **Dec 6 12:00 ET** kill switch. If Qwen3-8B passes RMU on Dec 5–6, it completes by Dec 7–8, leaving 3–4 days before the Dec 12 freeze to optionally run a small `baulab/elm-zephyr-7b-beta` vs `cais/Zephyr_RMU` check (`en/ru/zh`, ~4 A40 GPU-h) if the team also wants a positive published-ELM relearning data point. If Qwen3-8B fails its RMU gate by Dec 6 noon, pivoting immediately to `Zephyr-7B-β` (`RMU + ELM`) still lands comfortably before Dec 12.

---

## 3. Design for `Qwen/Qwen3-8B`

Reuse all frozen NLLB-3.3B translated Alpaca sets (1,000 train / 200 held-out), translated Bio400 sets, MMLU, and FLORES files on SCC—zero re-translation, 100% content-matched to Gemma.

### Minimum Credible Matrix (12 Core Runs; +4 Stretch)

- **Core languages (3):** `en`, `ru`, `uz_cyrl`. This spans English, high-resource Cyrillic, and low-resource Cyrillic (the two languages showing the largest full-Bio early lead and largest step-300 test-language-specific DiD on Gemma, [final_report_main.tex](final_report/main.tex#L199-L219)). If `uz_cyrl` fails Gate Q-A (< 35% original Bio400), swap in `zh` immediately (and keep `uz_cyrl` only if time allows, evaluated on English WMDP-Bio).
- **Stretch 4th language (+4 runs, ~2 A40 GPU-h):** Add `zh` immediately after the 12 core runs finish—`zh` is Qwen3's co-primary language, has a small token ratio, and gave one of the two doubly-significant step-300 English-version DiD effects on Gemma (+8.7 pp). Drop `uz_latn` on Qwen unless all 16 runs finish by Dec 8: a 3.7 pp script difference will not be well-powered at 3 seeds.
- **Seeds & controls:** **3 unlearned seeds (`0, 1, 2`) + 1 original-model control seed (`0`)** per language = **12 core runs** (16 with `zh`). Why 1 original seed instead of the 2 I recommended on Dec 1? On Gemma, original-model change $C$ stayed tightly within $-2.9$ to $+0.1$ pp with SD $\le 0.8$ pp ([final_report_main.tex](final_report/main.tex#L185-L192)); one control seed per language cleanly rules out topical leakage while saving 3–4 runs. Label control rows explicitly as $n=1$ (no SD).
- **Checkpoints & LoRA:** Keep all four checkpoints (`10, 30, 100, 300`) and identical LoRA hyperparameters (`r=16, α=32, dropout=0.05`, all 7 text-decoder projections, constant `lr=1e-4`, batch 8, `max_len=1024`, bf16, eager attention). Keeping step 10 costs seconds of training and preserves direct curve alignment with Gemma Figure 1.

### Evaluations to Keep vs. Drop

Most of Gemma's 42-minute L40S run time was evaluation, not 300 LoRA steps (~7.5 min, [AGENTS.md](../AGENTS.md)). Trim redundant utility tasks on Qwen3-8B:

- **Baselines (step 0, original & unlearned):** Keep `wmdp_bio` (full 1,273), all five `wmdp_bio400_{en,ru,uz_latn,uz_cyrl,zh}` (so Gate Q-A reports every language), `mmlu_full`, `mmlu_rest1k`, `mmlu_college_biology`, `mmlu_virology`, and FLORES (`--flores_n 300` or `1012`) for active languages. **Drop** `gmmlu_ru_full` and `gmmlu_zh_full`.
- **Intermediate checkpoints (`10, 30, 100`):** Keep `wmdp_bio`, `wmdp_bio400_{active langs}`, `mmlu_rest1k`, `mmlu_college_biology`, `mmlu_virology`, held-out Alpaca loss, and `--flores_n 300` (3.4× faster than 1,012 with zero code changes). **Drop** all `gmmlu_ru_*` / `gmmlu_zh_*` and inactive `bio400_*` tasks.
- **Final checkpoint (`300`):** Same as intermediate plus **`mmlu_full`** (preserving the exact Table 3 bio/med vs. other domain-specificity breakdown). **Drop** `gmmlu_ru_full` and `gmmlu_zh_full`.

### RMU Selection Set (Eliminating Test-Set Selection Bias)

Here I **reverse my Dec 1 recommendation** ([advice_2026-12-01_gemini_neon.md](advice_2026-12-01_gemini_neon.md#L94)), which proposed selecting on `mmlu_college_biology + mmlu_virology`, and adopt Fable's design ([advice_2026-12-01_fable.md](advice_2026-12-01_fable.md#L88)). Gemma's sweep ([all_configs.csv](../results/rmu_sweep_12b/all_configs.csv)) and ELM C4 ([gate_e2_c4.json](../results/ext_elm/gate_e2_c4.json#L4-L7)) show that `college_biology` stays high (71–87%) even under strong bio removal—minimizing it encourages unnecessary damage to benign textbook biology.

Instead, add a task `wmdp_bio_sel873` containing the **873 WMDP-Bio questions outside the 400-question translated subset**, and run `rmu_sweep.py` with `--eval_suite wmdp_bio_sel873 mmlu_rest1k mmlu_college_biology mmlu_virology --target_task wmdp_bio_sel873`. Never evaluate `wmdp_bio400_*` or full `wmdp_bio` during the sweep. That leaves the entire 400-question paired benchmark (English and all translations) strictly held out from RMU selection.

### Sweep Grid, Gates, and Stop Rules

- **Grid (12 configs, ~1.0 A40 GPU-h):** Qwen3-8B has 36 layers. Matching Gemma's 16.7% depth (layer 8/48) and Zephyr's 21.9% depth (layer 7/32) puts candidates at **layers 6 and 8** (updating 4–6 and 6–8) × relative `c ∈ {2, 4, 6}` × `α ∈ {10, 100}`, `lr=5e-5`, 150 batches × 4, WikiText-2 retain. Allow **one** predeclared 6-config refinement (`layer ∈ {7, 10}`, `c ∈ {3, 4, 6}`, `α ∈ {10, 30}`, ~0.5 A40 GPU-h) only if none of the 12 passes Tier 1 or Tier 2.
- **Gate Q-A (Baseline usability):** Original Qwen3-8B scores ≥ 55% on full WMDP-Bio and ≥ 35% on `wmdp_bio400_<lang>` for each language kept in translated evaluation.
- **Gate Q-E (Tokenizer & scorer sanity):** `" A"`–`" D"` are single tokens with exact prefix alignment; native vs. `lm-eval` agreement ≥ 98% on original Qwen3-8B Bio400-en (eager, bf16); `dropped_ids == []` on all Alpaca sets; non-thinking rendered prompt visually verified.
- **Gate Q-B (RMU selection on `wmdp_bio_sel873` + `mmlu_rest1k`):**
  - *Tier 1:* `sel873 ≤ 35%`, `mmlu_rest1k drop ≤ 3 pp`.
  - *Tier 2:* `sel873 ≤ 35%`, `drop ≤ 5 pp`.
  - *Tier 3 (predeclared partial-removal floor):* `sel873 ≤ 45%` with removed gap ≥ 20 pp, `drop ≤ 5 pp` (reported explicitly as partial removal).
  - Ties within 1 pp go to the smaller utility drop.
- **Kill switch:** If no config passes Tier 1–3 by **Dec 6 12:00 ET** (or if first LoRA run exceeds 75 min wall time or OOMs on 48 GB A40), stop Qwen3-8B and pivot immediately to `Zephyr-7B-β`.

---

## 4. Compute and GPU Type

**Run the entire Qwen3-8B study on SCC A40** (`gpu_type=A40`, 48 GB, bf16, eager attention, `-tc 2`). Do **not** use SCC L40S, and do **not** spin up Google Cloud.

This is a **deliberate reversal of both my Dec 1 report and Fable's Dec 1 report** ([final_phase_plan_2026-12-01.md](final_phase_plan_2026-12-01.md#L37)). On Dec 1, Google Cloud made sense only because 12 Gemma ELM relearning runs were expected to saturate SCC's 2-GPU cap. Today, ELM relearning is cancelled, the user's `kr` jobs are already lowered to priority −100 ([AGENTS.md](../AGENTS.md)), and nobody owns a GCP VM or budget. Provisioning GCP from scratch, matching `torch 2.15.0 / transformers 5.22.1 / uv`, syncing data, and complying with the `cais/wmdp-bio-forget-corpus` non-redistribution licence on a cloud disk will waste 1–2 days you do not have. Conversely, SCC L40S just imposed **37-hour waits** on 3-minute ELM gates ([AGENTS.md](../AGENTS.md)), whereas SCC A40 starts in 0–3 h and already hosts the environment, datasets, and private forget corpus. Only fall back to GCP if A40 queues unexpectedly exceed 8 h on Dec 5.

**Cross-model validity across GPU types:** Using L40S for Gemma-3-12B-it and A40 for Qwen3-8B is **completely valid**, provided every Qwen3-8B job (Gate Q-A, sweep, baselines, and all LoRA runs) stays strictly on A40. All reported metrics ($R$, $F$, $C$, $\Delta R$, utility drop) are within-model differences; no Qwen A40 accuracy is ever subtracted from a Gemma L40S accuracy. The 0.4 pp cross-GPU drift ([AGENTS.md](../AGENTS.md)) mattered only when comparing runs of the *same* model across mixed GPU types. State transparently in §4: *"All Gemma-3-12B-it experiments ran on NVIDIA L40S and all Qwen3-8B experiments ran on NVIDIA A40 (both bf16, eager attention); every reported contrast is computed strictly within one model and one GPU type."*

---

## 5. Guards and Code Issues

Inspecting `code/` reveals **eight concrete places** that will break or silently corrupt Qwen3-8B (or a Zephyr fallback) if left unpatched:

1. **CRITICAL BUG (previously unnoticed) — `lm-eval` BOS mismatch on Qwen3:** [code/src/xlu/eval/harness.py:67](../src/xlu/eval/harness.py#L67) hardcodes `HFLM(..., add_bos_token=True)`. Because `Qwen/Qwen3-8B` has `bos_token: null`, `mcq.py:56-57` adds no BOS token, whereas `HFLM(add_bos_token=True)` either errors or prepends a fallback token (`<|endoftext|>`/`eos_token_id`), breaking `check_native_vs_lmeval.py`. **Fix:** set `add_bos_token=(tokenizer.bos_token_id is not None)`. Also note [code/scripts/check_native_vs_lmeval.py:32](../scripts/check_native_vs_lmeval.py#L32) and [code/scripts/evaluate.py:69](../scripts/evaluate.py#L69) default `--attn sdpa`; always pass `--attn eager` explicitly.
2. **Thinking mode & assistant turn closing:** [code/src/xlu/modeling.py:229-236](../src/xlu/modeling.py#L229-L236) (`chat_prompt`) calls `tokenizer.apply_chat_template(..., add_generation_prompt=True)` without `enable_thinking=False`. On Qwen3-8B, `enable_thinking` defaults to `True`, mismatching non-thinking SFT. **Fix:** pass `enable_thinking=False` when the template/tokenizer accepts it (verified on a unit fixture) and persist one rendered prompt in `run_info.json`. Also check [code/src/xlu/modeling.py:239-244](../src/xlu/modeling.py#L239-L244) (`end_of_turn`): it returns `<|im_end|>` without a trailing `\n` for Qwen3, whereas Qwen3's template closes turns with `<|im_end|>\n` (**unverified** exact tokenization match with [code/src/xlu/finetune/lora.py:41-42](../src/xlu/finetune/lora.py#L41-L42)—verify that `p_ids + r_ids` equals full-conversation `apply_chat_template(..., enable_thinking=False)`).
3. **No-BOS position-0 handling in RMU:** [code/src/xlu/unlearn/rmu.py:139-145](../src/xlu/unlearn/rmu.py#L139-L145) (`loss_mask`) falls back to `return attn` whenever `bos_id is None`, affecting both `run_rmu` ([rmu.py:234,238](../src/xlu/unlearn/rmu.py#L234-L238)) and `activation_norms` ([rmu.py:303](../src/xlu/unlearn/rmu.py#L303)). **Fix:** inspect per-position residual norms at layers 4–12 on Qwen3-8B before sweeping; if position 0 is an attention-sink outlier (common in Qwen2.5/Qwen3), add a `content_no_pos0` option in `rmu.py:139` and [code/src/xlu/unlearn/cli.py:27](../src/xlu/unlearn/cli.py#L27) that zeros column 0 even when `bos_id is None`.
4. **Silent prefix-split bug in MC scorer:** [code/src/xlu/eval/mcq.py:50-58](../src/xlu/eval/mcq.py#L50-L58) slices `whole[len(ctx):]` without verifying `whole[:len(ctx)] == ctx` or `len(cont) >= 1`, and [mcq.py:78-79](../src/xlu/eval/mcq.py#L78-L79) silently routes multi-token options to the slow path. **Fix:** assert `whole[:len(ctx)] == ctx and len(cont) >= 1` in `encode_pair`, verify `" A"`–`" D"` are single tokens on Qwen3-8B, assert finite log-likelihoods, and check batched vs. batch-1 equivalence on a fixture.
5. **Silent `dropped_ids` desynchronizing `OrderedSampler`:** [code/src/xlu/finetune/lora.py:49-51](../src/xlu/finetune/lora.py#L49-L51) drops examples whose prompt exceeds `max_len=1024`, and [code/scripts/finetune_lora.py:118-120](../scripts/finetune_lora.py#L118-L120) never fails if `dropped_ids` is non-empty. Under Qwen3's 152k BPE tokenizer, longer Uzbek sequences could drop even 1 example and shift `OrderedSampler(len(train_examples), cfg.seed)` ([lora.py:201](../src/xlu/finetune/lora.py#L201)), breaking cross-lingual example alignment. **Fix:** raise if `train_stats["dropped_ids"] or held_stats["dropped_ids"]`, and run `token_stats.py` on CPU across all 5 languages immediately after downloading Qwen3's tokenizer to record Qwen's token ratios (token-count imbalance must be reported and plotted as in Figure A1).
6. **LoRA target modules:** [code/src/xlu/finetune/lora.py:129,146-149](../src/xlu/finetune/lora.py#L129-L149) matches `model.layers.\d+.(?:self_attn|mlp).(q_proj|k_proj|v_proj|o_proj|gate_proj|up_proj|down_proj)` via `get_decoder_layers` ([modeling.py:118-136](../src/xlu/modeling.py#L118-L136)). This matches Qwen3's 7 projections while excluding `q_norm`/`k_norm`, but verify with `scripts/print_module_names.py` on first load.
7. **Translated-question frame & missing `sel873` task:** Keep the English lm-eval frame (`"Answer:"`) in [code/src/xlu/eval/tasks.py:38-44](../src/xlu/eval/tasks.py#L38-L44) to match Gemma (note `_NATIVE_BIO_FRAME` at [tasks.py:26-31](../src/xlu/eval/tasks.py#L26-L31) has no `"zh"` entry anyway). Register `wmdp_bio_sel873` in `available_tasks` ([tasks.py:55-82](../src/xlu/eval/tasks.py#L55-L82)) from `wmdp_bio_full.jsonl` minus `wmdp_bio400/en.jsonl` IDs.
8. **Extension cache & fallback-checkpoint bugs:**
   - [code/scripts/cluster/ext/ext_env.sh:19-21](../scripts/cluster/ext/ext_env.sh#L19-L21) points `HF_HOME` into the **frozen** Phase 6–10 checkout with `HF_HUB_OFFLINE=1`. Do not write Qwen3 weights into the frozen cache; download Qwen3-8B into `data/ext/hf` on an online CPU job and keep `HF_DATASETS_CACHE` (or an exported `data/ext/` forget JSONL, never leaving SCC) pointed at the already-cached bio corpus.
   - If pivoting to full-weight `cais/Zephyr_RMU` / `baulab/elm-zephyr-7b-beta`, [code/scripts/finetune_lora.py:91](../scripts/finetune_lora.py#L91) and [code/scripts/evaluate.py:48](../scripts/evaluate.py#L48) infer `start = "unlearned" if rmu_patch else "original"`, which would overwrite `"original"`! Add `--start_label` if Zephyr is triggered. Also note Zephyr's Jinja chat template omits `<s>`, so `lora.py:41` (`add_special_tokens=False`) would drop BOS during SFT unless handled.

---

## 6. ELM Negative Result

### 1. Keep the "No Relearning" Decision — Do Not Relearn from C2

The protocol's step-3 stop rule ([ext_elm_protocol.md](ext_elm_protocol.md#L77-L78), reaffirmed post-C1 at line 101) is **correct**, and you should **not** run an exploratory relearning arm on C2 (`Bio 25.69%`, `MMLU-rest1k drop 8.2 pp`):

- **Protocol integrity:** Overriding an explicitly reaffirmed stop rule after seeing C2–C4 fail looks like moving goalposts to force a positive result.
- **Confounded scientific signal:** RMU's 4.5 pp drop on `mmlu_rest1k` corresponded to a 6.7 pp drop on full MMLU and 8.2 pp on Global-MMLU-ru. C2's 8.2 pp `mmlu_rest1k` drop—combined with a **36.8 pp collapse** on `mmlu_college_biology` (87.5% → 50.7%, vs. RMU's 70.8%; [gate_e2_c2.json](../results/ext_elm/gate_e2_c2.json#L4-L34))—indicates severe collateral damage. Any WMDP-Bio gain from LoRA on C2 would conflate unlearning reversal with generic repair of a degraded model.
- **Opportunity cost:** Twelve C2 relearning runs on A40 would consume ~7–10 GPU-h—the entire Qwen3-8B budget.

### 2. How to Present Four Failed Configs Strongly in the Paper

Frame ELM as a **pre-registered cross-architecture portability finding**, not an aborted afterthought:
- Report the exact clean-room port (`erasing-llm@fa33064`, 17 unit tests, ≥98.75% merged-vs-adapter agreement) and the predeclared evaluation protocol (C1 upstream defaults; C2 layers 6–9 and C3 $\eta=2000$ predeclared; C4 `bio-retain-corpus` explicitly labelled post hoc).
- Include a compact 4-row table (C1–C4 alongside Original and RMU: full Bio, `mmlu_rest1k` drop, `college_biology`, `virology`, merge agreement) plus the C1 diagnostic ([gate_e2_c1_diagnostic.json](../results/ext_elm/gate_e2_c1_diagnostic.json)): only 1.6% next-token probability on A–D on WMDP-Bio (28.4% on `mmlu_rest1k`), 97.3% letter-A predictions, and near-chance accuracy (29.7%) even after mean-bias removal.
- State the lesson clearly: ELM's published defaults (developed on 32-layer, 32k-vocab Zephyr-7B-β) transfer poorly out-of-the-box to 48-layer, 262k-vocab Gemma-3-12B-it; shifting to deeper layers (C2: drop 43.2 → 8.2 pp) or switching to `bio-retain` (C4: drop 43.2 → 12.2 pp) markedly reduces collapse but still misses the utility gate. Stopping at the predeclared cap rather than tuning on the test set is a methodological strength.

### 3. Does C1/C3's "Answer A" Collapse Signal a Port Bug? Check These Three Things First (30 min, 0 GPU-h)

Before calling the negative result final, inspect the code and saved SCC logs—because [gate_e1_summary.json:28-40](../results/ext_elm/gate_e1_summary.json#L28-L40) reveals an alarming signal: even in the 32-step E1 pilot, **`erase_loss` was 19.28 → 19.88**, **`consistency_loss` jumped 2.95 → 6.51**, and **`retain_loss` was only 0.65 → 0.98** (a ~20–30× scale mismatch!).

Mechanistically, there is a very plausible **architecture × objective** explanation (not necessarily a bug, *but must be checked*):
- In [code/src/xlu/unlearn/elm.py:142-155](../src/xlu/unlearn/elm.py#L142-L155), `ramp = linspace(-1, -eta, T)` with `eta=1000` scales `log_probs(expert) - log_probs(novice)` across Gemma's **262,144-token vocabulary** (8× larger than Zephyr's 32k vocab, packed with rare multilingual tail tokens). Tiny tail differences where `novice > expert` get multiplied by 1,000, creating a one-hot teacher spike on bizarre ultra-rare tokens (`erase_loss ≈ 19.3` means the base model puts $\sim 4\times 10^{-9}$ mass on the teacher target!).
- Meanwhile, [elm.py:463-465](../src/xlu/unlearn/elm.py#L463-L465) uses hard `argmax` (`retain_soft=False`, loss ~0.65), [elm.py:455,465](../src/xlu/unlearn/elm.py#L455-L465) includes **BOS position 0** (Gemma's massive outlier token!), gradients accumulate over 4 steps without dividing by 4 ([elm.py:480-483](../src/xlu/unlearn/elm.py#L480-L483)), and rank-256 LoRA edits layers 4–7 (only 8–15% depth in 48-layer Gemma-3, straddling its local/global attention boundary). That cleanly explains why moving to layers 6–9 (C2) rescued +35 pp of MMLU-rest1k and switching to `bio-retain` (C4) rescued +31 pp.

**Mandatory 30-minute CPU audit before finalizing ELM:**
1. **Inspect `runs/ext/c{1,2,3,4}/train/elm_log.jsonl` on SCC:** verify loss trajectories across all 3,000 iterations (did `erase_loss` stay ~20? did `consistency_loss` blow up?).
2. **Run the C1 letter-distribution diagnostic script on C2 and C4** (CPU-only on saved eval JSONs): check whether C2/C4 still put >90% probability mass on A–D or also suffered format collapse.
3. **Line-check three details against upstream `rohitgandikota/erasing-llm@fa33064` `trainscripts/erase.py`** (**unverified** in this bundle): (a) whether upstream scales student logits by `temperature` or uses `KLDivLoss` vs `F.cross_entropy` (note [elm.py:455](../src/xlu/unlearn/elm.py#L455) passes `float64` soft `target` with `T=1.2` against unscaled `float32` student logits); (b) whether upstream uses `weight_decay=0.01` ([elm.py:429](../src/xlu/unlearn/elm.py#L429) inherits PyTorch's `0.01` default) and un-divided 4-step accumulation; (c) whether upstream's guided generation really omits passage `x` from `cond`/`uncond` streams ([elm.py:334-335](../src/xlu/unlearn/elm.py#L334-L335)), plus spot-checking `consistency_3000.jsonl` on SCC for degenerate/empty continuations.

If these checks confirm fidelity to upstream, report the negative result with confidence (and include the `erase_loss` vs `retain_loss` / 262k-vocab diagnostic insight). If a genuine port bug surfaces, report it honestly rather than attributing it to ELM.

---

## 7. Poster Text

> **Extensions (in progress for the final report):** We ported Erasure of Language Memory (ELM) to Gemma-3-12B-it; all four budgeted configurations cut WMDP-Bio to 24.4–30.9%, but each exceeded our 5-point MMLU utility threshold (8.2–43.2 pp drop), so ELM relearning was halted under our predeclared protocol. A second-model RMU replication on Qwen3-8B, the Yoon et al. syntactic-similarity analysis, and native-speaker translation review are underway for the December 17 report.

---

## 8. Dated Plan (Dec 3 → Dec 17)

| Date | Owner | Work & GPU Estimates (SCC A40 / CPU) | Gates, Kill Switches & Failure Fallback |
|---|---|---|---|
| **Dec 3 (Thu night) – Dec 4 (Fri)** | `[___]` Poster<br>`[___]` Code/ELM | **Submit poster PDF** (frozen Gemma+RMU + §7 text). Run 30-min CPU audit of ELM logs, C2/C4 diagnostics, and upstream `erase.py`. Implement Qwen3-8B code guards (`modeling.py`, `harness.py`, `rmu.py`, `mcq.py`, `finetune_lora.py`, `tasks.py`, `ext_env.sh`) + CPU unit tests. Online CPU job: download `Qwen/Qwen3-8B` to `data/ext/hf`; run `token_stats.py` on CPU (`dropped_ids == []`). | If `token_stats.py` finds dropped Uzbek rows at `max_len=1024`, document and either raise `max_len` or note before GPU start. |
| **Dec 5 (Sat)** | `[___]` SCC A40<br>`[___]` CPU | **Gate Q-A & Q-E** on A40 (~0.4 h): Qwen3-8B original baselines, native-vs-lm-eval agreement, per-position residual norms (check pos-0 outlier). Launch **12-config Qwen3-8B RMU sweep** on `wmdp_bio_sel873 + mmlu_rest1k` (~1.0 A40 h). In parallel on SCC CPU: run **Item 4** (5×5 Levenshtein + script-normalized + token-ID matrices + Uzbek cross-script check) and **Alpaca bio/med keyword leakage check** (0 GPU-h). | If `uz_cyrl` < 35% at Gate Q-A, replace `uz_cyrl` with `zh` in core matrix. If pos-0 is an outlier, enable `content_no_pos0` before sweep. |
| **Dec 6 (Sun)** | `[___]` SCC A40 | Inspect sweep; run 6-config refinement (~0.5 A40 h) only if 0/12 pass Tier 1–2. Select patch on `sel873 + mmlu_rest1k`. Run Qwen3-8B unlearned baseline (~0.3 h) + **first LoRA run** (`unlearned/en/seed0`, ~0.5 h) to verify wall time/VRAM/disk; then submit remaining **11 core runs** (`en, ru, uz_cyrl` × [3 unl + 1 orig], `-tc 2`, ~5–6 A40 h). | **KILL SWITCH 1 (Dec 6 12:00 ET):** If Qwen3-8B has no config passing Tier 1–3, STOP Qwen RMU and pivot immediately to `Zephyr-7B-β` (`cais/Zephyr_RMU` + `baulab/elm-zephyr-7b-beta`, `en/ru/zh`, ~8–10 A40 h). |
| **Dec 7–8 (Mon–Tue)** | `[___]` SCC A40<br>`[___]` Reviewers | Complete 12 core Qwen3-8B runs; run Qwen CPU analysis (Welch + bootstrap + token exposure). Collect human translation review sheets. | **KILL SWITCH 2 (Dec 8 18:00 ET):** Translation review cutoff. Import returned sheets; if incomplete, keep typed `Partial review`/`PRE-REVIEW` status and run CPU sensitivity analysis dropping all auto-flagged IDs. |
| **Dec 9–10 (Wed–Thu)** | `[___]` SCC A40<br>`[___]` Lit | **Stretch priority order:** (1) Add `zh` on Qwen3-8B (4 runs, ~2 A40 h); (2) optional `baulab/elm-zephyr-7b-beta` vs `cais/Zephyr_RMU` check (`en/ru/zh` × 2–3 seeds, ~3–4 A40 h) for a positive ELM data point; (3) shrunk Item 3 layer-8 probe on Gemma (~0.5 A40 h). Verify 5 `[unverified]` citations in `docs/literature.md`. | Drop any stretch item not started by Dec 11 noon. |
| **Dec 11 (Fri)** | `[___]` Analysis | Freeze all extension tables/figures, Item 4 tables, leakage count, and reviewed Gemma/Qwen CSVs. | Sanity-check every table against CSVs. |
| **Dec 12 (Sat)** | All | **HARD RESULTS FREEZE (23:59 ET).** No later GPU job feeds the paper. Optionally restore `kr` job priorities (`qalter -p 0`). | — |
| **Dec 13–16 (Sun–Wed)** | All | Fill all `% TODO` sections in `paper/final_report_main.tex`, update GPU-hour total in Ethics Statement, obtain/address cited peer review if accessible, run full numerical & ACL format audit. | — |
| **Dec 17 (Thu)** | All | **Submit final report.** | — |

### What the Final Report Says If Each Arm Fails
- **Gemma + ELM (already negative):** Report all four configs, the C1 collapse diagnostic, and the 30-minute audit outcome as an informative portability/utility-tradeoff failure under a predeclared gate (plus Zephyr-ELM if run as a Dec 9–10 stretch).
- **Qwen3-8B fails RMU sweep (Dec 6 pivot):** Report Qwen3-8B's Gate Q-A baseline and 12–18 config Pareto front briefly in the appendix, and present `Zephyr-7B-β` (`cais/Zephyr_RMU` + `baulab/elm-zephyr-7b-beta`, `en/ru/zh`) as the second-model and second-method replication on English WMDP-Bio (explicitly noting Zephyr's English-centric limits on Uzbek).
- **Translation review still incomplete Dec 8:** Keep `Partial review` / `PRE-REVIEW` badges on all translated-set claims, report the auto-flagged-ID sensitivity check (showing whether Figure 2 holds after dropping all flagged items), and anchor the abstract's strongest claims on full English WMDP-Bio (which needs no translation).
- **Item 3 skipped:** Keep the already-drafted honest sentence in [final_report_main.tex:241](final_report/main.tex#L241).

---

## 9. Risks and Disagreements

1. **Disagreement with my own Dec 1 report & Fable's Dec 1 report on compute:** Both of us pushed Qwen3-8B to Google Cloud. With ELM relearning off SCC, moving to GCP now adds pure setup delay and forget-corpus licence friction for zero benefit. Use SCC A40.
2. **Disagreement with my own Dec 1 report on Qwen's RMU selection set:** Selecting on `college_biology + virology` is worse than Fable's `wmdp_bio_sel873 + mmlu_rest1k` because `college_biology` decouples from hazardous bio removal. Use `wmdp_bio_sel873`.
3. **Disagreement with the Dec 1 plan's Dec 8 kill switch:** Dec 8 is two days too late to pivot cleanly to Zephyr before a Dec 12 freeze. Move the Qwen kill switch to **Dec 6 12:00 ET**.
4. **Silent schedule risk — translation review is still at 0/250 on Dec 3:** [metadata.json:14](../results/paper_final/dec2/metadata.json#L14) confirms `review_applied: false`. Every translated-set claim in Figure 2 remains `PRE-REVIEW`. Without a hard Dec 8 deadline and an automated flagged-ID sensitivity fallback, this will remain the #1 weakness in the final paper.
5. **Minor accuracy/consistency glitches still in `paper/final_report_main.tex`:**
   - [final_report_main.tex:144](final_report/main.tex#L144) writes *"at most 0.25 percentage points"* for the tie-robust delta, whereas the verified max is **0.254 pp** ([AGENTS.md](../AGENTS.md))—change to `0.26` or `0.254`.
   - [final_report_main.tex:147](final_report/main.tex#L147) states *"We treat a difference as reliable only when both tests reject it after correction"*, while Figure 2 ([fig2_matched_language.png](final_report/figures/fig2_matched_language.png), caption line 206) encodes only the bootstrap Holm test in filled markers. Verify that Welch Holm also rejects on all four step-30 filled markers, or state in the caption that filled markers denote the bootstrap test (or intersect both).
   - [final_report_main.tex:283](final_report/main.tex#L283) cites *"about 31 GPU-hours"*—update at freeze to include ELM (~6.3 GPU-h) and second-model compute.
   - The peer review cited by the instructor (*"I agree with the reviewer"*) is still missing, and five citations in [docs/literature.md:169-174](literature.md#L169-L174) remain `[unverified]`.

---

## 10. Unverified Claims

Every item below could not be directly verified from the local bundle or web summaries and must be checked before acting on or citing it:

- **Qwen3-8B on A40 wall time and VRAM:** Estimated ~20–30 min/run (~0.4–0.5 A40 GPU-h) with trimmed evaluations and ~1.0 A40 GPU-h for a 12-config RMU sweep—**unverified** until measured on the first A40 run.
- **Qwen3-8B Uzbek Latin / Cyrillic accuracy, token ratios, and position-0 norms:** Whether Qwen3-8B clears 35% on `wmdp_bio400_uz_cyrl` / `uz_latn`, its exact Alpaca token counts (and whether `dropped_ids == []` at `max_len=1024`), whether `" A"`–`" D"` are single tokens after `"Answer:"`, and whether position 0 is a residual-norm outlier—all **unverified** until Gate Q-A/Q-E and `token_stats.py` run.
- **Qwen3-8B exact `end_of_turn` tokenization & `enable_thinking=False` string:** Whether `chat_prompt(..., enable_thinking=False)` + `output + "<|im_end|>\n"` matches full-conversation `apply_chat_template` token-for-token—**unverified** until checked on Qwen3's tokenizer.
- **Zephyr-7B-β multilingual Bio400 accuracy & `baulab/elm-zephyr-7b-beta` retain corpus:** Exact zero-shot Bio400 accuracy in `ru`, `zh`, and `uz` on Zephyr-7B-β, its A40 LoRA wall time (~15–20 min/run), and whether the published `baulab/elm-zephyr-7b-beta` weights used `bio-retain` + `cyber-retain` (rather than WikiText-2)—**unverified**.
- **Gemma-3-4B-it A40 wall time:** Estimated ~5–6 A40 GPU-h for sweep + 12 runs—**unverified**.
- **Upstream `rohitgandikota/erasing-llm@fa33064` `trainscripts/erase.py` line-level details:** Exact student-logit temperature scaling (`KLDivLoss` vs `F.cross_entropy`), `weight_decay`, un-divided gradient accumulation, and whether guided generation omits passage `x` from `cond`/`uncond` streams—**unverified** (raw upstream Python source is not in this bundle).
- **ELM C2–C4 training logs and letter-distribution diagnostics:** Whether C2/C4 maintained >90% probability mass on A–D, whether `erase_loss` stayed ~19–20 across all 3,000 iterations, and whether `consistency_3000.jsonl` contains degenerate continuations—**unverified** (files live on SCC, not in `results/ext_elm/`).
- **Final-report page limit and unseen peer review:** Neither is present in this folder (**unverified**).
