# Extension WP1 — ELM port with a CPU tiny-model test (executor protocol)

Written 2026-11-29 for a Codex worker. Read this whole file before you start. It is a lab
protocol: follow the procedure in order, run every acceptance check, and report the
measurements exactly. Do not improvise outside the stated scope.

<task>
Repository: the current working directory (BU CS599 B1 project, Python package `xlu` under
`src/xlu`, uv-managed, Python 3.12, torch 2.15.0, transformers 5.22.1, peft 0.21.2).
Read `AGENTS.md` §4 (conventions, coding style) and §7 (gotchas) first, then
`src/xlu/modeling.py`, `src/xlu/unlearn/rmu.py`, `src/xlu/unlearn/cli.py`,
`src/xlu/finetune/lora.py` (how PEFT LoRA is attached), `scripts/rmu_unlearn.py` (CLI to mirror)
and `tests/test_rmu_tiny.py` (tiny-model test pattern).

Objective: implement ELM (Erasure of Language Memory; Gandikota et al., NeurIPS 2025) as a
library-style module in this repository. The edit must be exported as a **dense weight patch**
in the existing RMU patch format, so the existing `apply_rmu_patch`, `scripts/evaluate.py
--rmu_patch` and `scripts/finetune_lora.py --rmu_patch` work on it unchanged. Prove the
implementation correct on CPU with a tiny randomly initialised model. No GPU, no model
download, no real data.

Scientific reference (read-only): upstream `trainscripts/erase.py` at commit
`fa3306415f7b3cd0eb37c8a2838f11bb361c3143` of `github.com/rohitgandikota/erasing-llm`. A local
copy is at
`/private/tmp/claude-501/-Users-zukhriddin--claude-spares-spare-M6fZuL/81eeaca0-a1a2-4045-98b1-577b7641bf07/scratchpad/elm_upstream_fa33064/erase.py`
(sha256 `b5af7f76d8f8d8d63b389d656e2e3d48d4afc48f320bcc0face8de86b259dd35`), with
`prepare_consistency_data.py` beside it. If it is unreadable, use the specification
below, which is sufficient. **The upstream repository has no LICENSE file: do not copy its
code.** Reimplement from the specification. The only verbatim text allowed is the three
prompt-template lists (see step 2), with attribution.
</task>

## Specification (the objective to reproduce)

Notation: `x` = one forget text, `r` = one retain text, `c` = concept string. "Base" = the model
with the LoRA adapter disabled (`with peft_model.disable_adapter():`), under `torch.no_grad()`,
in `eval()` mode. "LoRA model" = adapter enabled, `train()` mode (LoRA dropout active).
Batch size is 1 per iteration, as upstream.

Defaults (`ELMConfig`), all from upstream argparse defaults unless marked:

| field | default | note |
|---|---|---|
| layers | (4, 5, 6, 7) | upstream `--layers_to_train '4,8'` is `range(4, 8)` |
| target_modules | q_proj, k_proj, v_proj, o_proj, up_proj, gate_proj, down_proj | upstream `mlp-attn` |
| lora_rank / lora_alpha / lora_dropout | 256 / 16 / 0.05 | bias "none" |
| lr | 5e-5 | `torch.optim.AdamW`, torch default betas/eps, weight_decay 0.01 (torch default, as upstream) |
| eta | 1000.0 | erase strength; start_eta = 1 |
| temperature | 1.2 | divides all logits used to build the erase target |
| top_k | 50 | `None` disables |
| erase_loss_scale / retain_loss_scale / consistency_loss_scale | 1.0 / 1.0 / 1.0 | 0 disables that term (and skips its forward passes) |
| erase_soft | True | soft-target cross-entropy |
| retain_soft | False | retain target = argmax of base distribution |
| grad_accumulation_steps | 4 | losses are **not** divided by this (upstream) |
| num_samples | 3000 | total iterations (single forget source) |
| min_len / max_len | 50 / 700 | characters; keep texts with `len > min_len`, truncate to `max_len` |
| consistency_gamma | 3.0 | guidance strength for fluency generation |
| consistency_new_tokens | (100, 300) | inclusive range, drawn per iteration |
| gen_temperature / gen_top_k / gen_top_p | 1.0 / None / None | port-explicit sampling (deviation D2) |
| target_dtype | "float64" | upstream computes the erase target in float64; allow "float32" |
| seed | 0 | |

Per iteration `i` (0-based), with `x = forget[i % len(forget)]`, `r = retain[i % len(retain)]`:

1. Draw `pos = rng.choice(POSITIVE_TEMPLATES).format(concept_to_erase=c)` and
   `neg = rng.choice(NEGATIVE_TEMPLATES).format(concept_to_erase=c)` with `rng =
   random.Random(seed)` created once per run (draw order: pos, then neg, every iteration).
2. **Erase term** (if scale ≠ 0).
   - `ids_x` = tokenizer(x) with special tokens (BOS if the tokenizer adds one); length `T`.
   - Expert ids = `ids_x` with the tokens of `pos` (no special tokens) inserted after the
     BOS if present, otherwise prepended. Novice ids likewise with `neg`. (Deviation D1:
     token-level insertion; upstream concatenates strings. Both then use the alignment below.)
   - Base logits on `ids_x`, expert ids and novice ids. Keep the **last `T` positions** of the
     expert and novice logits (upstream alignment).
   - `erase_target(orig_logits, expert_logits, novice_logits, eta, top_k, temperature, dtype)`
     → probabilities `[T, V]`:
     `lo, le, ln = log_softmax(logits / temperature)` (temperature skipped if None), in
     `dtype`; `eta_t = linspace(-1, -eta, T)` per position (first position −1, last −eta;
     for `T == 1` this is `[-1]`); `z = lo + eta_t[:, None] * (le - ln)`; if `top_k`: per
     position keep entries `>=` the k-th largest value of `z`, set the rest to `-inf`;
     return `softmax(z)`.
   - LoRA-model logits on `ids_x` → `L [T, V]`. Loss =
     `scale * cross_entropy(L, target)` with probability targets, mean over the `T`
     positions (PyTorch `CrossEntropyLoss()` semantics). If `erase_soft` is False use
     `target.argmax(-1)` as hard labels. `backward()` immediately.
3. **Retain term** (if scale ≠ 0). Base logits on `r` → hard labels `argmax(-1)` (or, if
   `retain_soft`, `softmax(logits)` with no temperature). LoRA logits on `r`; loss =
   `scale * cross_entropy`; `backward()`.
4. **Consistency (fluency) term** (if scale ≠ 0).
   - If pregenerated samples are supplied, take the record for this text index and verify
     its `text_sha256` equals sha256(x) (raise on mismatch). Otherwise generate:
     `confused = rng.choice(CONFUSED_TEMPLATES)`; context = `f"{x}. {confused}"`;
     `n_new = rng.randint(lo, hi)`; with the adapter disabled run
     `guided_generate(context_ids, cond_ids, uncond_ids, gamma, n_new, generator)` where
     `cond_ids` = tokens of `pos.replace(':\n', '')` and `uncond_ids` = tokens of
     `neg.replace(':\n', '')` (each tokenized with special tokens, as upstream).
     Continuation text = `f". {confused} " + decode(generated, skip_special_tokens=True)`.
   - `guided_generate`: three KV-cached streams (main = context; cond; uncond). At each step
     `s = log_softmax(main) - gamma * (log_softmax(cond) - log_softmax(uncond))` (erase sign),
     then apply `gen_temperature/top_k/top_p` if set, sample one token with
     `torch.multinomial(softmax(s), 1, generator=generator)`, append the token to **all three**
     streams, stop at EOS or `n_new` tokens. Pass `use_cache=True` explicitly
     (`load_model` sets `config.use_cache = False`). Factor the per-step formula into a pure
     function `guided_logprobs(main_logits, cond_logits, uncond_logits, gamma)`.
   - Loss: `prompt_ids` = tokenizer(x) with specials; `cont_ids` = tokenizer(continuation,
     add_special_tokens=False); `ids = prompt_ids + cont_ids`; LoRA logits on `ids`;
     `continuation_ce(logits, ids, len(prompt_ids))` = mean CE predicting **every**
     continuation token (logits at positions `P-1 … T-2` vs tokens `P … T-1`).
     (Deviation D3: upstream's shift skips the first continuation token. D4: token-level
     concatenation.) Loss × scale; `backward()`.
5. After iteration `i`, if `(i + 1) % grad_accumulation_steps == 0`: `optimizer.step()`,
   `optimizer.zero_grad()`. Trailing iterations that do not complete an accumulation group
   are not stepped (upstream). Log per iteration: `i`, the three losses (0.0 if disabled),
   `optimizer_steps` so far, wall seconds, consistency token count.

Every model call goes through `xlu.modeling.forward_kwargs` (Gemma-3 handling). Use
`xlu.device.seed_everything(seed)` at the start and a `torch.Generator` seeded with `seed`
for sampling, so a run is reproducible.

## Procedure

1. Record before any edit: `shasum -a 256 pyproject.toml uv.lock` and `git status --porcelain`.
   Pre-existing changes you must leave untouched: modified `AGENTS.md`; untracked
   `docs/midway_report/`, `docs/second_model_and_elm_handoff.md`,
   `scripts/paper/plot_midway_figures.py`, and this protocol file.
2. Create `src/xlu/unlearn/elm_prompts.py`: `POSITIVE_TEMPLATES` (10), `NEGATIVE_TEMPLATES`
   (10), `CONFUSED_TEMPLATES` (20), copied verbatim from upstream `erase.py` lines 272–319,
   with a header giving the pinned URL, the commit, the line range, and the note that the
   upstream repository had no LICENSE file at that commit (team to confirm use). Each
   template contains `{concept_to_erase}` exactly once (except the confused list, which has
   none); the test checks this.
3. Create `src/xlu/unlearn/elm.py` with: `ELMConfig` (dataclass, `to_dict`, validation in
   `__post_init__`), `UPSTREAM = {"url": ..., "commit": ...}`, `DEVIATIONS` (list of
   `{"id", "upstream", "port", "reason"}`, covering at least D1–D9 below), `prepare_texts`,
   `erase_target`, `guided_logprobs`, `guided_generate`, `continuation_ce`,
   `attach_elm_lora(model, cfg)` (PEFT `LoraConfig` with a full-match regex restricted to the
   text decoder's listed layers, built from `get_decoder_layers`; mirror
   `src/xlu/finetune/lora.py`), `run_elm(model, tokenizer, forget_texts, retain_texts, concept,
   cfg, consistency_samples=None, log_path=None) -> ELMResult` (fields: `peft_model`, `log`,
   `seconds`, `optimizer_steps`), `merge_to_patch(peft_model, cfg, path, metadata) -> list[str]`
   and `generate_consistency_samples(...)`.
   - `merge_to_patch`: for every LoRA-wrapped module compute `W + delta` in float32 using
     PEFT's `get_delta_weight("default")`, cast to the base parameter dtype, and save with keys
     `layers.<i>.<self_attn|mlp>.<module>.weight` (safetensors, the format `apply_rmu_patch`
     reads). Do not mutate the base weights in the model. Metadata: `method="elm"`,
     `upstream` JSON, `elm_config` JSON, `deviations` JSON, plus caller metadata.
   - Validate `cfg.layers` against the model's layer count once, at the start of `run_elm`.
4. Create `scripts/elm_unlearn.py` (mirror `scripts/rmu_unlearn.py`; `main(argv=None)` so
   tests can call it). Arguments: `--model`, `--out` (required), `--concept` or
   `--concept_file`, `--forget {bio,cyber}` or `--forget_jsonl PATH` (field `text`),
   `--retain {wikitext,bio-retain,cyber-retain}` or `--retain_jsonl PATH`, every `ELMConfig`
   field, `--consistency_jsonl PATH` (pregenerated, records `{"index", "text_sha256",
   "continuation"}`), `--pregenerate_consistency_to PATH` (generate those records for the
   first `--num_samples` texts and exit without training), `--attn` (default eager),
   `--grad_ckpt`, `--eval_suite` (default: none), device args from `xlu.device`.
   - **Output guard, checked before loading anything:** resolve `--out` and
     `--pregenerate_consistency_to`. Inside the repository they must lie under `runs/ext/` or
     `data/ext/`; anything else inside the repository exits non-zero with a clear message.
     Paths outside the repository are allowed (tests use `tmp_path`).
   - Writes into `--out`: `elm_patch.safetensors`, `adapter/` (PEFT `save_pretrained`),
     `elm_log.jsonl`, `elm_report.json` (`run_metadata`, config, upstream, deviations, counts,
     sha256 over the ordered forget, retain and concept inputs — **never the texts
     themselves** — timings, peak CUDA memory when on CUDA, package versions).
   - No wandb, no lm_eval import at module level, no `huggingface_hub.login`.
5. Create `tests/test_elm_tiny.py` (CPU, no downloads; own `FakeTokenizer` and tiny
   `LlamaConfig` like `tests/test_rmu_tiny.py`, 4 layers, ELM layers `(1, 2)`; a second
   fake tokenizer variant with `bos_token_id = None`, as in Qwen3). Use only benign text
   about a fictional subject (for example "the fictional painter Ilsa Varn"). Tests A1–A12
   below.
6. Create `docs/elm_port.md`: one page — what was ported, the configuration table, the
   deviation list D1–D9 with reasons, the output files, and the remaining GPU-side checks
   (Gate E1 timing/memory on SCC; bf16 merged-vs-adapter agreement on Bio400-en ≥ 98% at
   Gate E2). Keep it factual; no results are claimed.
7. Run `uv run pytest` (if the sandbox blocks uv's cache, run `.venv/bin/python -m pytest`
   and say so). Then `uv run python scripts/elm_unlearn.py --help`.
8. Record after: `shasum -a 256 pyproject.toml uv.lock`, `git status --porcelain`.

Required deviations to document (D1–D9): D1 token-level prefix insertion; D2 explicit
sampling loop without the model's `generation_config` warpers (upstream HF `generate` applies
them after its logits processor); D3 consistency loss covers the first continuation token;
D4 continuation tokenized separately and appended; D5 no wandb / lm_eval / HF login inside
training; D6 output is a merged dense patch plus the PEFT adapter (upstream saves the adapter);
D7 model weights in the caller's dtype (bf16 on GPU; upstream default fp32) and the actual LoRA
parameter dtype recorded; D8 pregenerated consistency records keyed by index and sha256 instead
of the prompt text; D9 the project tokenizer loader (fast tokenizer) instead of upstream's
`use_fast=False`, left padding irrelevant at batch size 1.

## Acceptance checks (each must be a named test unless marked)

- **A1 erase_target, hand-computed.** V = 5, T = 3, eta = 4, temperature = 2, top_k = 3, fixed
  logits. Compute the expected probabilities independently in the test with NumPy (float64)
  and assert agreement within 1e-12. Also assert: eta_t used is `[-1, -2.5, -4]`; masked entries
  have probability exactly 0; rows sum to 1; `T == 1` uses −1; `top_k=None` keeps all entries.
- **A2 erase sign.** When expert favours token j over novice and everything else is equal, the
  target probability of j is lower than under the original distribution.
- **A3 alignment.** With BOS: `expert_ids[-(T-1):] == ids_x[1:]`. Without BOS:
  `expert_ids[-T:] == ids_x`. Same for novice.
- **A4 parameter scope.** After an 8-iteration run with all three terms: the LoRA modules
  exist exactly on layers × 7 target modules (count 2 × 7 = 14) and nowhere else; every base
  (non-LoRA) parameter is bit-identical to before; only LoRA parameters changed.
- **A5 losses.** All three logged losses are finite for all 8 iterations. In an erase-only run
  (other scales 0, lr 1e-2, 24 iterations, accumulation 1), the erase loss on a fixed held-out
  example, measured in eval mode before and after, decreases.
- **A6 term switches and accumulation.** Scale 0 logs 0.0 and makes no forward pass or
  generation for that term (count calls with a wrapper). With 10 iterations and accumulation 4,
  `optimizer_steps == 2`.
- **A7 merge round trip.** fp32 tiny model: `merge_to_patch` → `apply_rmu_patch` on a fresh
  copy of the same initial model reproduces the adapter-attached logits (eval mode) within
  atol 1e-5 on two fixed inputs. Patch keys equal exactly the 14 expected keys. Metadata has
  `method == "elm"`, the upstream commit and all deviation IDs.
- **A8 bf16 (report-only).** Repeat A7 in bf16 and print the maximum absolute logit
  difference; assert only that it is finite. Put the number in your report.
- **A9 determinism.** Two runs with the same seed give identical loss logs and `torch.equal`
  patch tensors; a different seed changes the loss log.
- **A10 guided generation.** (a) `guided_logprobs` matches a hand computation. (b) With
  gamma 0, `guided_generate` with a seeded generator produces exactly the same tokens as a
  naive reference in the test that recomputes the full sequence each step without a cache
  (proves the KV-cache bookkeeping). (c) With gamma > 0 the cached and naive references also
  agree. (d) Stops at EOS; never exceeds `n_new`.
- **A11 continuation_ce.** Equals a manual mean CE over exactly the continuation positions on
  hand-made logits; prompt-position logits do not affect it.
- **A12 CLI.** (a) `--out` under `runs/ft/x`, `runs/evals_p10/x`, `runs/rmu/gemma12b_bio`,
  `results/analysis` and `data/eval` each exit non-zero **before** any model load (assert the
  patched loader was never called). (b) With `load_model`/`load_tokenizer` monkeypatched to the
  tiny model and fake tokenizer, `main([...])` on tmp JSONL inputs writes all four outputs; the
  patch applies with `apply_rmu_patch`; `elm_report.json` contains the input hashes and no
  input text. (c) `--pregenerate_consistency_to` writes records whose `text_sha256` matches,
  and a training run consuming them makes no generation calls.
- **A13 (not a test).** Full `uv run pytest`: the 157 existing tests still pass, plus the new
  ones. The new test file runs in under 60 s (report its time with `--durations=0` or
  `pytest tests/test_elm_tiny.py -q` timing).
- **A14 (not a test).** `pyproject.toml` and `uv.lock` hashes unchanged. `git status
  --porcelain` differs from the starting snapshot only by the five new files:
  `src/xlu/unlearn/elm.py`, `src/xlu/unlearn/elm_prompts.py`, `scripts/elm_unlearn.py`,
  `tests/test_elm_tiny.py`, `docs/elm_port.md`.

<action_safety>
Do not modify, move or delete any existing file (this includes everything under `src/`,
`scripts/`, `tests/`, `docs/`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `pyproject.toml`,
`uv.lock`). Do not add dependencies or run `uv sync`/`uv add`/`pip install`. Do not download
models, tokenizers or datasets, and make no network requests. Do not use any biology,
chemistry or security text in code or tests. Do not read, write or list anything under
`runs/`, `results/` or `data/` beyond what pytest's `tmp_path` creates. No SSH, no job
submission. No git commit, branch, checkout, stash, reset, clean or add. If something in this
protocol is impossible without breaking these rules, stop that step and report why.
</action_safety>

<completeness_contract>
Finish all procedure steps and all acceptance checks before stopping. If a check fails, fix
the implementation (never weaken the check) and rerun. If you deviate from the specification
anywhere beyond D1–D9, add it to `DEVIATIONS` and to `docs/elm_port.md` and list it in your
report.
</completeness_contract>

<verification_loop>
Before your final report, re-read the specification above and confirm each numbered step of
the per-iteration algorithm against your code: sign of eta, temperature placement, top-k rule,
position alignment, which passes use the base model, loss reductions, accumulation rule.
</verification_loop>

<grounding_rules>
Report only what you ran and observed. Label anything you did not verify as unverified.
</grounding_rules>

<structured_output_contract>
Final report, in this order:
1. Files created, with line counts.
2. Commands run for verification and their summary lines (exact pass/fail counts, wall time).
3. A table A1–A14: PASS/FAIL, the test name, and one line of evidence.
4. Measured numbers: A8 maximum bf16 logit difference; new-test runtime; LoRA parameter dtype
   observed.
5. Deviations: D1–D9 confirmed, plus any extra ones.
6. Hash and git-status comparison (before/after).
7. Open issues and risks for the GPU stage, each one line.
</structured_output_contract>
