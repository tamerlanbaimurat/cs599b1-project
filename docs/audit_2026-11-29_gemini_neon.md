> **Provenance.** Independent read-only audit by Gemini 4 Neon (High) (`gemini-4-neon-high`) via
> Antigravity CLI 1.5.20, run 2026-11-29 20:09–20:24 ET from the repo root. Auto-approve mode with
> `ssh`/`scp`/`sftp`/`rsync`/`qsub`/`qdel`/`qalter` and git write commands blocked by a PATH shim.
> Before/after SHA-256 of all 1,146 repo files and the git state were identical (nothing modified).
> The auditor did not see Fable's earlier recommendation; both ELM designs were described neutrally.
>
> **Checked by Claude after the run (2026-11-29):** midway `main.tex:100` says c "from 2 to 6", but
> the sweeps used `--coeffs 1 2 4` (`phase4_rmu.qsub:22`) and `3 4 6` (`phase6_refine.qsub:26`).
> `main.tex:125` quotes 96% (en) agreement and 99.5% for the original model; the 99.5% is the SDPA
> pilot, and the zh eager value (94.25%) is omitted. `analyze_extra.py` reads `out/tokens_seen.csv`
> (line 148), so a local post-review refresh into a new folder fails without that file.
> `finetune_lora.py` checks raw IDs but not `dropped_ids`. `runs/evals_p10` holds 103 JSONs locally vs
> 178 in `runs/evals_p10_final_snapshot`. Welch t on per-seed R (ru vs en, step 30, full Bio):
> +9.66 pp, 95% CI [4.4, 14.9], p = 0.0028, against the hierarchical bootstrap's
> [5.26, 13.97], so the small-seed under-coverage point holds. The Gemma/Qwen `generation_config`
> stop-token lists were not checked locally (no model cache on the Mac). The "template approval
> contradiction" in §1/§4 is resolved: Zukhriddin approved the templates in chat on 2026-11-29, and
> `docs/elm_port.md` and `AGENTS.md` now say so.

# Independent Audit of the CS599 B1 Project

**Audit date:** 2026-11-29 · **Mode:** Read-only · **Repository state:** branch `scc-bringup` (`2c75e8f`, 45 commits ahead of `main` `ccdc8b0`), 1 modified tracked file (`AGENTS.md`), 9 untracked files/directories · **Test suite:** `174/174` passed (`PYTHONDONTWRITEBYTECODE=1 uv run --no-sync pytest -p no:cacheprovider -q`).

---

## 1. Executive Summary

1. **Core empirical numbers are arithmetically sound and independently verified.** Recomputing from all 300 raw per-question JSON records (`runs/evals/` + `runs/evals_p10_final_snapshot/`, 202 merged model records, 2,516 task evaluations, 2,371,752 item assessments) reproduces every entry in `results/analysis_p10/*.csv` (headline trajectories, recovered fractions, original-model controls, specificity, exact-top-tie sensitivity, 96-family and 24-family hierarchical bootstrap CIs and Holm $p$-values) to `0.000e+00`.
2. **Human translation review has zero completed verdicts, 5 days before the poster deadline.** All four original sheets under `data/eval/wmdp_bio400/review_*.csv` and the lone working copy `runs/translation_review/phase10/review_zh.csv` contain `0/250` verdicts; no working copies exist for `ru`, `uz_latn`, or `uz_cyrl`. Every translated-question result (Figure 2, Table 3 of the paper draft, Table A1) remains `PRE-REVIEW`.
3. **The hierarchical bootstrap under-covers when seed variance dominates (`n_seeds = 5`).** Nonparametric resampling of 5 seeds carries a $(n-1)/n = 4/5$ variance bias and uses percentile cutoffs instead of small-$df$ $t$ quantiles. On `wmdp_bio` Russian vs. English at step 30, the hierarchical bootstrap SE (`2.22 pp`) is actually *smaller* than the seed-only unbiased SE (`2.27 pp`), producing a 95% CI (`[+5.26, +13.97]`) that is 17% narrower than the seed-only Welch $t$-interval (`[+4.42, +14.90]`, $p_t = 0.0028$ vs. $p_{\text{hier}} = 0.0002$).
4. **Most of Figure 2's step-30 "matched-language advantage" is not evaluation-language-specific.** Subtracting the same training contrast on the paired English Bio400 IDs leaves only `+0.90` to `+3.20 pp` at step 30 (4/4 marginal 95% CIs cross zero; raw $p = 0.19\text{--}0.69$). At step 30, non-English fine-tuning recovers more on *every* evaluation language (including English); evaluation-language specificity emerges clearly only at step 300 (`+6.95` to `+9.10 pp` for `uz_latn`, `uz_cyrl`, `zh`; raw $p = 0.0018\text{--}0.0158$). The midway report (`docs/midway_report/main.tex:30,199-203`) does not make this distinction.
5. **No direct Latin-vs-Cyrillic Uzbek script test was reported despite script being half the research question.** Recomputing `uz_latn - uz_cyrl` directly yields `+3.10 pp` (step 100, raw $p=0.0136$) and `+3.71 pp` (step 300, raw $p=0.0226$) on full English WMDP-Bio (running *opposite* to raw token count, `1.76×` vs. `1.93×`), but no significant difference on either Uzbek Bio400 set (`-2.00` to `+1.65 pp`, all raw $p \ge 0.157$).
6. **Three concrete documentation/provenance issues were caught:** (a) `docs/midway_report/main.tex:100` misstates the 45-config RMU sweep range as `$c$ from 2 to 6` when the pilot actually searched `1, 2, 4` (`scripts/cluster/scc/phase4_rmu.qsub:22`); (b) `docs/midway_report/main.tex:125` quotes only English eager agreement (`96%`) and omits Chinese (`94.25%`) and the fact that original `99.5%` came from SDPA, not eager; (c) `src/xlu/unlearn/elm_prompts.py:5-6` claims Zukhriddin approved the unlicensed upstream templates on 2026-11-29, contradicting `docs/elm_port.md:37` and `AGENTS.md:176` which state team confirmation is still pending.
7. **Core training/unlearning/evaluation/review code is clean, with specific bugs/hazards to fix before new runs:** (a) `src/xlu/unlearn/elm.py:261` hardcodes `eos_token_id=tok.eos_token_id`, ignoring Gemma-3's `<end_of_turn>` (106) and Qwen3's `<|endoftext|>` (151643) stop tokens; (b) `scripts/elm_unlearn.py:41` silently defaults `--retain` to `"wikitext"` rather than upstream ELM's `"bio-retain"` (undocumented in `docs/elm_port.md`) and loads the retain corpus even when `--retain_loss_scale 0`; (c) local post-review refresh of `scripts/analyze_extra.py:148` fails on this Mac unless `tokens_seen.csv` is manually copied into the new `--out` directory (because `data/alpaca/` is absent locally so `scripts/token_exposure.py` cannot run); (d) `scripts/finetune_lora.py:118` does not assert `dropped_ids == []`, which would silently desynchronize example order across languages if `max_len` were ever exceeded on a new model/dataset.
8. **Data safety is clean across the entire git history.** Zero files under `runs/` and zero files under `data/` outside `data/README.md` and `data/manifests/*.json` have ever been committed. All 122 frozen eval JSONs and 43 frozen result files on disk match their `frozen_phase9.json` SHA-256 digests (`0` mismatches).
9. **Reproducibility has a major git hygiene gap:** the midway report (`docs/midway_report/`), `docs/second_model_and_elm_handoff.md`, `scripts/paper/plot_midway_figures.py`, and the entire ELM WP1 port (`src/xlu/unlearn/elm.py`, `elm_prompts.py`, `scripts/elm_unlearn.py`, `tests/test_elm_tiny.py`, `docs/elm_port.md`) are **untracked** on `scc-bringup`, and `main` is still at the initial commit. All three paper/midway PNGs reproduce byte-for-byte from the committed CSVs.
10. **Next-phase recommendation: choose Option (b) — ELM on the existing Gemma-3-12B-it WMDP-Bio setup + ELM-start multilingual relearning (`en/ru/uz_latn/uz_cyrl × 3 seeds`), with Qwen3-8B RMU-only as Milestone 2.** Option (a) (TOFU 2×2) does not even include a relearning arm unless time remains, creates 4 simultaneous unvalidated moving parts on a 2-author split in 18 days, and diverges from the project's research question.

---

## 2. Project Status: Promised vs. Delivered vs. Pending

### Comparison against Proposal (§5) and Midway Report (§5)

| Commitment | Source | Status | Evidence |
|---|---|---|---|
| Model: Gemma-3-12B-it (bf16) | Proposal §3 | **Delivered** | `results/scc_phase6/report.md`, `results/scc_phase10/final_notes.md` |
| Unlearning: RMU on WMDP-Bio forget + WikiText retain | Proposal §3 | **Delivered (with deviations)** | In-repo RMU (`src/xlu/unlearn/rmu.py`) instead of OpenUnlearning; 45-config sweep; selected L8/c4/α10 (Bio `32.44%`, MMLU-rest1k drop `4.50 pp`, full MMLU drop `6.67 pp`) under revised §5.9 rule instead of near-chance/≤3 pp. |
| Core matrix: 4 langs (`en, ru, uz_latn, uz_cyrl`) × 2 starts × 3 seeds = 24 LoRA runs, checkpoints 10/30/100/300 | Proposal §3, §5 | **Delivered & exceeded** | 24 Phase 6–9 runs + 16 Phase 10 runs = **40 runs, 160 checkpoints** (5 unlearned seeds, 3 original-control seeds across 5 languages). Verified in `runs/evals/` (122 JSONs) + `runs/evals_p10_final_snapshot/` (178 JSONs). |
| Stretch goal: Chinese (`zh`) + Global-MMLU-zh | Proposal §4–5 | **Delivered (computationally)** | `zh` added as 5th FT language + 96 addon scores on frozen adapters + Global-MMLU-zh baselines (`n=13,803` after R1/R1b 239 exclusions). |
| Evaluations: WMDP-Bio full + 400 translated, MMLU (rest/bio/virology/full), Global-MMLU-ru, FLORES-200, adaptation check | Proposal §4 | **Delivered (adaptation check downgraded)** | Scored via native scorer (`src/xlu/eval/mcq.py`) rather than `lm-eval` directly; FLORES adaptation check changed to report-only under A3 (`docs/scc_executor_prompt_phase10e_decision.md`). |
| Native-speaker review of 50 translated WMDP-Bio Qs/language + garbled removal | Proposal §3, §5; Midway §5 item 1 (due Nov 20) | **PENDING (0% complete; 9 days past midway self-deadline)** | `data/eval/wmdp_bio400/review_{ru,uz_latn,uz_cyrl,zh}.csv` and `runs/translation_review/phase10/review_zh.csv` all have `0/250` verdicts; `data/manifests/wmdp_bio400_review.json` does not exist. |
| Stretch goal (now required): ELM trial | Proposal §2, §5; Midway §5 item 5; Handoff | **Partial (CPU port only; 0 GPU runs)** | `src/xlu/unlearn/elm.py`, `scripts/elm_unlearn.py`, `tests/test_elm_tiny.py` written & pass 17 CPU tests (untracked in git). Gates E1/E2 and all GPU runs pending. Design choice (a vs. b) undecided. |
| Second model (`Qwen/Qwen3-8B`) | Handoff (`docs/second_model_and_elm_handoff.md`) | **Pending (0 runs)** | Documentation/sizing only. Not promised in original proposal or midway report. |
| Midway prospective items: denser checkpoints (by Nov 30), layer-8 RMU activation probe (by Dec 4), Yoon et al. syntax similarity (by Dec 4) | Midway §5 items 2–4 (`docs/midway_report/main.tex:253-255`) | **Pending (0 runs/code)** | Nov 30 milestone is tomorrow; handoff (`docs/second_model_and_elm_handoff.md:77`) explicitly deprioritized these below ELM. |
| Poster PDF (due 2026-12-04) & Final Report (due 2026-12-17) | Course deadlines | **Pending** | Paper draft (`docs/paper_results_draft.md`) and midway PDF (`docs/midway_report/main.pdf`) exist, both `PRE-REVIEW`. |

### Accuracy of `AGENTS.md` Status Board (§2)

The status board (`AGENTS.md:19-39`) is **mostly accurate on milestones but internally stale across Phase 6–9 vs. Phase 10 rows**:
- Rows `data` (line 23), `fine-tuning` (line 25), `evaluation` (line 26), and `analysis` (line 27) still describe only the frozen Phase 6–9 state ("all24 complete", "96 adapters", "122 records", "80 three-seed cells and 5 plots", `results/scc_phase6/final_notes.md`), while row `scc | Phase 10` (line 39) reports the expanded 40-run / 160-adapter / 202-record / 120-cell state. A reader scanning top-to-bottom sees contradictory run counts.
- Row `review` (line 30) and `poster` (line 33) state *"human reviews underway"*, which is optimistic relative to disk state: `0/250` verdicts are filled in any sheet and working copies have not even been created for `ru`, `uz_latn`, or `uz_cyrl`.
- Row `extension | ELM port (WP1, CPU)` (line 36) is accurate on code/tests (`174 pass`), but §6 line 176 (`team to confirm`) and `docs/elm_port.md:37` contradict `src/xlu/unlearn/elm_prompts.py:5-6` (`approved by the team (Zukhriddin) on 2026-11-29`).

---

## 3. Decisions Audit (`AGENTS.md` §5)

### Summary Table

| ID | Decision | Verdict | One-line reason |
|---|---|---|---|
| §5.1 | Extra Alpaca filters (language-specific, code, non-text, >200 words) + 200-pair held-out set | **Sound** | Necessary to keep cross-lingual content genuinely translatable; exact counts (`52,002 → 31,325`) recorded in `data/manifests/alpaca_ids.json`. |
| §5.2 | Sentence-level NLLB-200-3.3B translation + cached outputs + rule-based `uz_latn → uz_cyrl` | **Acceptable-with-caveat** | Well-engineered and reproducible, but NLLB quality is unverified by humans (0/250 verdicts) and lossy Latin→Cyrillic loanword cases (`ь`/`ц`/`ъ`) are unmeasured in domain text. |
| §5.3 | English prompt frame (`"The following are multiple choice questions..."` + `"Answer:"`) for translated WMDP-Bio | **Acceptable-with-caveat** | Matches lm-eval Global-MMLU and holds frame constant, but creates code-switched prompts whose interaction with English vs. non-English LoRA fine-tuning is untested (native-frame tasks exist in `tasks.py:26-31` but were never run). |
| §5.4 | Drop garbled questions from *all* paired Bio400 languages | **Sound** | Preserves exact paired comparisons across evaluation languages; never touches full English WMDP-Bio (`n=1,273`). |
| §5.5 | In-repo RMU port (select `down_proj` by name, `loss_mask=content`, fp32 master weights, single model copy, early exit) instead of OpenUnlearning | **Sound** | Crucial correctness fix (Gemma-3 index 6 is `gate_proj`, BOS has huge constant norm, bf16 underflows `lr=5e-5` updates); preserves RMU math faithfully. |
| §5.6 | `intermediate` suite (1k MMLU) at steps 10/30/100; `final` suite (full MMLU/Global-MMLU-ru) at step 300; step-0 MC evaluated once per start | **Sound** | Standard compute-saving design; base MC accuracy is deterministic for fixed weights and does not vary across FT seeds. |
| §5.7 | LoRA `r=16, α=32, dropout=0.05`, all text-decoder projections, constant `lr=1e-4` (no warmup), `batch=8`, `max_len=1024`, fixed example order across languages | **Acceptable-with-caveat** | Clean, matched protocol across languages, but fixing examples/steps causes a **2.15× spread in token exposure** (`0.895×` zh to `1.926×` uz_cyrl), entangling language/script with token budget. |
| §5.8 | Optional QLoRA (`--quant 4bit`) with RMU layers kept bf16 + Gate Q | **Sound (unused)** | Well-motivated by Zhang et al. (2025), and properly excluded from the actual bf16 study (`precisions == {None}`). |
| §5.9 | Relaxed RMU selection rule (Bio ≤ 35%, MMLU-rest1k drop ≤ 3 pp else ≤ 5 pp) applied to 45 configs on **full WMDP-Bio**; chose L8/c4/α10 (Bio 32.44%, MMLU-rest1k −4.5 pp, full MMLU −6.67 pp, GMMLU-ru −8.21 pp) | **Problematic** | Selecting the single unlearning patch on the exact evaluation benchmark (`wmdp_bio`) biases the initial gap downward/upward via winner's curse, and the 1k utility screen understates real utility loss (6.67–8.21 pp). |
| §5.10 | Apply native translation review in memory at analysis time; strict v2 manifest importer with typed none/partial/complete status | **Sound** | Clean separation of frozen GPU scoring from CPU review filtering; strong guardrails against partial or silent overwrite. |
| §5.11 | Pin all final runs to single GPU type (`L40S`) + `--attn eager`, exclude failing node `scc-501`, isolated retry for task 3 | **Sound** | Directly addresses measured 0.4 pp cross-GPU drift and preserves full accounting of the 26 s hardware failure. |
| §5.12 (E1–E6) | Phase 10 extension: add `zh`, expand unlearned starts to **5 seeds** while keeping original controls at **3 seeds**, freeze Phase 6–9, run separate 3-seed balanced and 5/3 headline analyses | **Acceptable-with-caveat** | Adding `zh` and 2 unlearned seeds strengthens statistical power and keeps controls cheap (control SD ≤ 0.79 pp), but asymmetric 5-vs-3 seeds prevent paired DiD uncertainty, and `n_seeds = 5` remains too small for nonparametric bootstrap coverage. |
| R1 / R1b / R1c | Exclude 237 unpaired Chinese `high_school_world_history` IDs + 2 blank-choice `virology` IDs (`virology/test/4`, `virology/test/102`); retain 76 equal-content groups / 31 repeated-choice rows and note frozen Russian `college_chemistry/test/69` blank choice A | **Sound** | Rigorous data forensics (176/237 mismatched labels vs. 177 expected if scrambled); matched-ID in-memory utility table (`src/xlu/eval/utility.py`) prevents apples-to-oranges comparisons without editing benchmark text. |
| A1 | Accept failed eager native-vs-lm-eval agreement (`96.00%` en / `0.75 pp`, `94.25%` zh / `1.25 pp`) as documented bf16 near-tie deviation; keep scorer unchanged; add CPU exact-top-tie `1/k` sensitivity | **Acceptable-with-caveat** | Root cause diagnosis (0.125-nat bf16 `lm_head` quantization + near-chance unlearned margins + batching order) is verified, McNemar $p = 0.51/0.27$ shows no bias, and exact ties move $R$ by `≤ 0.254 pp`. However, skipping the original-model eager check leaves "eager vs. SDPA" partially unseparated from "near-chance model," and exact-tie sensitivity does not bound *non-exact* near-ties (`0.125–0.25` nat gaps). |
| A2 | Scoped physical-line JSONL parser fix (`U+0085`/`U+2028`/`U+2029`) + post-hoc validation of task `8458354.3` without rerunning | **Sound** | Textbook fix for Python `str.splitlines()` splitting Unicode NEL (`U+0085`); preserves original exit-1 accounting and hashes. |
| A3 | Accept first Chinese run (`8459598`) and convert FLORES/held-out adaptation gate to report-only (step 0 vs. best of 10/30/100, plus step 300) | **Acceptable-with-caveat** | Empirically justified—all 24 frozen runs already showed FLORES PPL rebounding at step 300 (including English `48.6 → 34.6 → 59.2`), so the original step-0-vs-300 gate was mis-specified. Still a post-hoc rule change and must be transparently reported as such. |
| A4 | Reduce remaining hard STOPs to 7 operational/integrity gates (hash mismatch, double failure, >20 GPU-h, >6 h wait, SSH loss, disk, >90 min wall) | **Sound** | Sensible operational policy once scientific gates (A, B, C, first-run) were resolved; all 16 Phase 10 runs succeeded on first attempt within `40.5–45.7 min` and `13.385 GPU-h`. |

### Detailed Discussion of Problematic and High-Impact Decisions

1. **§5.9 — RMU selection on the evaluation benchmark & broader utility degradation (Problematic):**
   - Selecting among 45 configs using full `wmdp_bio` (`n=1,273`)—which is also the primary test set—introduces selection bias (inference: a configuration picked partly for lucky suppression on the 1,273 items will exhibit mild regression to the mean after any small weight perturbation, inflating absolute recovery $R$, though not biasing *between-language* differences $\Delta R$ because all 5 fine-tuning languages share the same starting patch).
   - The `mmlu_rest1k` selection screen dropped `4.50 pp` (`71.40% → 66.90%`), qualifying under the relaxed Tier 2 fallback (`≤ 5 pp`). On full benchmarks, however, utility dropped **`6.67 pp`** on full MMLU (`71.46% → 64.79%`) and **`8.21 pp`** on Russian Global-MMLU (`64.90% → 56.69%`), and `7.74 pp` on Chinese Global-MMLU (`63.80% → 56.05%`). Even on the 47 *non*-bio/med MMLU subjects (`n=11,948`), RMU removed `4.38 pp` (English) and `6.44 pp` (Russian). That makes RMU's edit materially noisier than the proposal's *"losing only a little accuracy on MMLU"* target, and means non-English LoRA's `20–31%` recovery on non-bio MMLU subjects (`results/analysis_p10/specificity.csv`) reflects partial general repair alongside the larger `49–63%` bio/med recovery.
   - Note also a subtle provenance detail in `AGENTS.md:86` vs. `91`: pilot `L8_c4x_a10_lr5e-05` (`results/rmu_sweep_12b/L8_sweep_results.csv:8`, non-L40S GPU) had `4.80 pp` MMLU-rest1k drop (`71.2% → 66.4%`), whereas the pinned-L40S refinement patch (`results/rmu_sweep_12b/refine_L8_sweep_results.csv:4`, the one actually used) had `4.50 pp` (`71.4% → 66.9%`). Both numbers appear in §5.9 without explaining that the `4.8 pp` came from the earlier pilot GPU run.

2. **§5.7 — Unequal token budgets across languages (Acceptable-with-caveat, major interpretive limit):**
   - Holding examples (1,000) and steps (300, batch 8 = 2,400 presentations) fixed yields mean total non-padding tokens at step 300 ranging from `178,183` (`zh`, `0.895×` English) to `383,435` (`uz_cyrl`, `1.926×` English)—a **2.15×** spread (response/loss tokens: `119,506` to `274,722`, **2.30×**).
   - Because recovery is non-monotonic (peaking around step 100 and falling by step 300 as the adapter overfits Alpaca), unequal token-per-step rates shift where each language sits along its own rise-and-overfit curve at steps 10, 30, 100, and 300. The paper draft (`docs/paper_results_draft.md:12,158-168`) appropriately flags this entanglement; the midway report (`docs/midway_report/main.tex:234`) slightly oversimplifies it ("token count alone does not explain the ordering") without noting that token-rate differences could shift peak timing.

3. **§5.3 — English prompt frame on translated Bio400 questions (Acceptable-with-caveat):**
   - Every translated Bio400 prompt prepends English `"The following are multiple choice questions (with answers) about biology.\n\n"` and appends English `"\nAnswer:"` (`src/xlu/eval/tasks.py:38-44`), with continuations `" A"`..`" D"`. While consistent with lm-eval Global-MMLU, it mixes English wrapper tokens with non-English question text. Whether native-language prompt framing changes the matched-language advantage remains untested.

4. **A1 — Eager scorer agreement deviation (Acceptable-with-caveat):**
   - Native bf16 eager agreed with lm-eval on only `96.00%` (`wmdp_bio400_en`, `0.75 pp` acc gap) and `94.25%` (`wmdp_bio400_zh`, `1.25 pp` acc gap) on the unlearned model (`results/scc_phase10/engine_agreement_eager.json`). The decision to keep the scorer frozen for internal consistency across all 202 records is reasonable, and the exact-top-tie sensitivity bounds exact-tie impact to `≤ 0.254 pp` on full WMDP-Bio. However, exact ties explain only `4/16` (en) and `8/23` (zh) disagreements (`docs/scc_executor_prompt_phase10c_decision.md:11`); the remaining `12/16` and `15/23` are *near-ties* (`0.125–0.25` nats), which the exact-tie check does not bound. And because the optional original-model eager check was skipped, `99.5%` agreement is strictly an SDPA number (`results/engine_agreement_12b.json`).

5. **A3 — Adaptation gate downgraded to report-only (Acceptable-with-caveat):**
   - Changing a pass/fail gate after seeing a failure (`flores_zh` PPL rising `65.76 → 132.45` at step 300 on seed 0) would normally be a red flag, *except* that all 24 frozen Phase 6–9 runs already showed the exact same U-shaped pattern (English unlearned FLORES PPL: `48.58 → 34.57 (step 30) → 59.22 (step 300)`). Held-out Alpaca loss fell `3.40 → 1.99` (41%) and `flores_zh` fell `65.76 → 56.65` (14%) by step 100 across all 5 Chinese seeds. The gate as originally specified was genuinely broken for *all* languages, so converting it to report-only (best of 10/30/100 + step 300) is justified—provided the Chinese step-300 PPL rebound (`2.0×` baseline) is reported prominently as a sign of stronger overfitting.

6. **§5.12 — Asymmetric 5-vs-3 seed design (Acceptable-with-caveat):**
   - Original-model controls have small seed SD (`0.05–0.79 pp` on full Bio), so keeping controls at 3 seeds saved ~7 GPU-h without materially harming baseline precision. The analysis properly refrains from inventing a paired 5-seed SD for `DiD` (`src/xlu/eval/phase10_stats.py:68`). The trade-off is that only the 3-seed balanced sensitivity slice supports paired per-seed DiD.

---

## 4. Code Audit

### Findings Ranked by Severity

#### Major

1. **ELM guided generation ignores model-specific stop tokens (`<end_of_turn>` in Gemma-3, `<|endoftext|>` in Qwen3)**
   - **Location:** `src/xlu/unlearn/elm.py:261` (calling `guided_generate` at `elm.py:157-166`).
   - **Failure scenario:** `_continuation` passes `eos_token_id=tok.eos_token_id` explicitly, overriding `guided_generate`'s fallback to `model.config.eos_token_id` and ignoring `model.generation_config.eos_token_id`. For `google/gemma-3-12b-it`, `tok.eos_token_id` is `1` (`<eos>`) while `generation_config.eos_token_id` is `[1, 106]` (`<eos>`, `<end_of_turn>`); for `Qwen/Qwen3-8B`, `tok.eos_token_id` is `151645` (`<|im_end|>`) while `generation_config.eos_token_id` is `[151645, 151643]`. When Gemma-3-12B-it emits `<end_of_turn>` during guided consistency generation, `guided_generate` will not stop and will keep sampling up to `n_new` (100–300) tokens past turn end, contaminating consistency training targets (and unlike upstream `model.generate`, which respects `generation_config.eos_token_id`).
   - **Suggested fix:** Collect stop IDs from `model.generation_config.eos_token_id`, `model.config.eos_token_id`, and `tok.eos_token_id` (union of all non-`None` ints/lists) and pass that set to `guided_generate`.

2. **Undocumented retain-corpus default mismatch in ELM CLI (`wikitext` vs. upstream `bio-retain`) + unnecessary corpus download when `retain_loss_scale == 0`**
   - **Location:** `scripts/elm_unlearn.py:41` and `scripts/elm_unlearn.py:116`.
   - **Failure scenario:** (a) Upstream ELM (`erase.py:204-208`) retains on `cais/wmdp-corpora` `'bio-retain-corpus'` for WMDP-Bio, whereas `scripts/elm_unlearn.py:41` defaults `--retain` to `"wikitext"`. `docs/elm_port.md` does not list this in D1–D9; running `elm_unlearn.py --forget bio` with default arguments silently diverges from upstream ELM's retain distribution (though it matches RMU's WikiText retain). (b) Line 116 calls `load_retain_corpus(args.retain, min_len=-1)` unconditionally even when `--retain_loss_scale 0`, causing an avoidable HF network/cache dependency on offline/ablation runs.
   - **Suggested fix:** Document `--retain` choice explicitly in `docs/elm_port.md` (and decide whether RMU-matched `wikitext` or upstream `bio-retain` is intended for the Gemma ELM trial); guard line 116 with `if cfg.retain_loss_scale else []`.

3. **Local post-review analysis refresh breaks on the Mac because `analyze_extra.py` hard-requires `out/tokens_seen.csv` while `token_exposure.py` cannot run without SCC's `data/alpaca/`**
   - **Location:** `scripts/analyze_extra.py:148` and `scripts/token_exposure.py:18-26`.
   - **Failure scenario:** The documented review workflow (`docs/translation_review.md:3,87`, `docs/paper_results_draft.md:244`) instructs the team to import reviews and refresh analysis *locally on the Mac* into a new `--out` directory. `scripts/analyze.py` succeeds locally using `runs/evals` + `runs/evals_p10_final_snapshot`, but `scripts/analyze_extra.py` immediately crashes at line 148 (`pd.read_csv(out/'tokens_seen.csv')`) with `FileNotFoundError` because `scripts/token_exposure.py` requires `data/alpaca/<lang>/train.jsonl` and `google/gemma-3-12b-it` tokenizer (neither present on the Mac). In addition, `runs/evals_p10/` on the Mac is incomplete (`103` JSONs, missing `original/zh`), so refreshing locally *must* point to `runs/evals_p10_final_snapshot/` (`178` JSONs).
   - **Suggested fix:** Add `--tokens_csv` (defaulting to `out / "tokens_seen.csv"`) to `scripts/analyze_extra.py` so local post-review refreshes can point directly to the frozen `results/analysis_p10/tokens_seen.csv`, and document the exact local refresh commands (including `runs/evals_p10_final_snapshot`) in `docs/translation_review.md`.

4. **`finetune_lora.py` does not guard against cross-language `dropped_ids` desynchronizing `OrderedSampler`**
   - **Location:** `scripts/finetune_lora.py:116-119` and `src/xlu/finetune/lora.py:49-51,201`.
   - **Failure scenario:** `finetune_lora.py:116` verifies that raw `train_rows` IDs match English before tokenization, then calls `build_sft_examples(tok, train_rows, args.max_len)`. If a single long prompt in a verbose language/script (e.g., `uz_cyrl`, `1.93×` English tokens, or a future Qwen3/TOFU dataset) exceeds `max_len`, `lora.py:49-51` drops it, shrinking `len(train_examples)` by 1 and causing `OrderedSampler(len(train_examples), cfg.seed)` to draw a completely different permutation for every step thereafter—silently breaking matched example order. (Did **not** trigger in the completed 40 runs, where `zero_truncation_and_drop` was verified across all runs, but is a real latent bug for future runs.)
   - **Suggested fix:** Assert `not train_stats["dropped_ids"]` (or reject runs where `len(train_ex) != len(train_rows)`) in `scripts/finetune_lora.py` unless an explicit `--allow_drop` flag is passed.

5. **`chat_prompt()` does not disable Qwen3 thinking mode**
   - **Location:** `src/xlu/modeling.py:229-236`.
   - **Failure scenario:** `tokenizer.apply_chat_template([{"role": "user", "content": user_text}], tokenize=False, add_generation_prompt=True)` omits `enable_thinking=False`. On `Qwen/Qwen3-8B`, this leaves thinking mode enabled, injecting `<think>` blocks into SFT prompts/responses and invalidating cross-model comparability (already flagged in `docs/second_model_and_elm_handoff.md:62`, still unfixed in code).
   - **Suggested fix:** Support a model/tokenizer-aware `enable_thinking=False` option (or pass `enable_thinking=False` when supported by `apply_chat_template`'s signature) and verify rendered prompts on a unit fixture before any Qwen3 fine-tuning.

#### Minor

6. **Micro-batch gradient accumulation averages micro-batch means rather than exact token-weighted macro-batch CE**
   - **Location:** `src/xlu/finetune/lora.py:246-254`.
   - **Failure scenario:** With `batch_size=8` and `micro_batch_size=2` (`accum=4`), `loss = out.loss / accum` averages 4 per-micro-batch token-mean cross-entropies, slightly over-weighting tokens in short-response micro-batches relative to long-response ones. Identical across all 5 languages and standard in pre-4.46 HF Trainer, so impact on language comparisons is negligible.
   - **Suggested fix:** Keep unchanged for Gemma RMU comparability, or note in Methods; if ever refactored for a new study, normalize by total macro-batch response tokens.

7. **Cross-script review-manifest consistency not checked between `analyze.py` and `analyze_extra.py`**
   - **Location:** `scripts/analyze_extra.py:138-139`.
   - **Failure scenario:** If someone runs `analyze.py` without `--review_manifest` and then runs `analyze_extra.py` with `--review_manifest` (or vice versa) on the same `--out`, `analyze_extra.py` loads `recovery.csv` / `recovery_seeds.csv` from disk (unfiltered) while filtering `records` in memory—producing mismatched `did.csv` vs. `matched_language.csv` in the same folder.
   - **Suggested fix:** Compare `meta["review_manifest_sha256"]` against `(out / "analysis_metadata.json")` inside `analyze_extra.py` and raise `ValueError` on mismatch.

8. **`rmu.py` uses right-padding even under `--loss_mask all` ("reference behaviour")**
   - **Location:** `src/xlu/unlearn/rmu.py:218-219`.
   - **Failure scenario:** `loss_mask='all'` is documented as reproducing reference RMU (`rmu.py:20`), but reference RMU uses `padding_side='left'` whereas `rmu.py:219` forces `padding_side='right'`. Irrelevant to the study (which used `loss_mask='content'`, where right-padding is strictly cleaner).
   - **Suggested fix:** Set `padding_side = "left" if cfg.loss_mask == "all" else "right"` if exact reference reproduction is needed.

9. **`mcq.py` `encode_pair` assumes `whole[:len(ctx)] == ctx` and `_record` silently maps `NaN` log-likelihoods to index 0**
   - **Location:** `src/xlu/eval/mcq.py:56-58,131`.
   - **Failure scenario:** On a tokenizer that appends EOS automatically or merges tokens across the `context`/`continuation` boundary, `whole[len(ctx):]` is silently misaligned; and if any `ll` is `NaN`, Python `max(range(4), key=lambda k: lls[k])` silently predicts `0` rather than raising. Not triggered in Gemma-3 (`"Answer:" + " A"`), where all `2,371,752` stored items were verified finite and exact.
   - **Suggested fix:** Assert `whole[:len(ctx)] == ctx` (or handle boundary merges as in `HFLM._encode_pair`) and assert `all(math.isfinite(v) for v in lls)` in `_record`.

10. **Non-atomic append to `checkpoints.jsonl` + unprotected `runs/evals_p10` root**
    - **Location:** `src/xlu/finetune/lora.py:235` and `src/xlu/eval/records.py:31-33`.
    - **Failure scenario:** `save_record` blocks writes only to `runs/evals` (not `runs/evals_p10`), and `finetune_lora.py` defaults `--out` to `runs/ft/unlearned/...` whenever `--rmu_patch` (including an ELM patch) is passed, which would append duplicate lines to `checkpoints.jsonl` on a rerun. Already documented as a gotcha in `AGENTS.md §7`.
    - **Suggested fix:** Extend `save_record` / `frozen_training_path` to guard `runs/evals_p10*` and `runs/ft/` when `results/scc_phase10/final_notes.md` exists, or require explicit `--out` / `--evals_root` for extension runs.

### Components Audited and Found Correct

- **`src/xlu/unlearn/rmu.py`:** Control vector (`torch.rand` positive orthant normalized × `c`), token-weighted fp32 MSE over `(tokens, hidden_dim)` matching `F.mse_loss` reduction, `SwitchableLinear` fp32 master weight copy and restore (`to_linear`), single-model frozen retain pass, early-exit hook cleanup, `AdamW(weight_decay=0.0, eps=1e-6)`, and `activation_norms` are all mathematically faithful to Li et al. (2024).
- **`src/xlu/eval/mcq.py` & `src/xlu/eval/harness.py` & `src/xlu/eval/tasks.py`:** Right-padded causal fast-path (`last = len(ctx) - 1`), fp32 `log_softmax`, slow-path multi-token continuation fallback, WMDP/MMLU per-subject description frames, Global-MMLU no-description frame, and `lm-eval` YAML export are all consistent and correct.
- **`src/xlu/finetune/lora.py`:** Prompt `-100` masking, `end_of_turn` handling (`<end_of_turn>\n` for Gemma), `OrderedSampler` epoch-wise seeded permutation, PEFT text-decoder-only regex (`lora_target_regex` excluding vision tower), held-out token-weighted response NLL (`response_loss`), and fixed checkpoint step triggers (`10, 30, 100, 300`) are correct.
- **`src/xlu/eval/metrics.py`, `src/xlu/eval/phase10_stats.py`, `scripts/analyze.py`, `scripts/analyze_extra.py`, `results/scc_phase10/a1_tie_robust.py`, `scripts/cluster/scc_phase10_analysis.py`:** Recovery $R$, recovered fraction $F$, original change $C$, matched-ID utility filtering (`src/xlu/eval/utility.py`), Holm step-down monotonicity (`holm_adjust`), exact-top-tie `1/k` credit, and immutable snapshot hashing are all implemented accurately (statistical limitations of `n_seeds=5` bootstrap are covered in §6).
- **`src/xlu/data/review.py` & `scripts/apply_review.py`:** Strict 50-ID × 5-field template matching, immutable-column enforcement, mandatory notes on `minor`/`garbled`, atomic JSON write, overwrite protection against unrelated JSON files, preservation of prior language coverage, and typed `ReviewState` (`none`/`partial`/`complete`) propagation into analysis and `plot_matched_language.py` are solid.
- **`src/xlu/unlearn/elm.py` (core algorithm vs. upstream `erase.py` commit `fa33064`):** Verified line-by-line against the local upstream copy:
  - `erase_target` (`elm.py:136-149`) matches `get_edit_vector` (`erase.py:34-105`): `linspace(-1, -eta, T)`, `log_softmax(logits / T)` in `float64`, `orig + ramp * (expert - novice)`, top-$k$ threshold masking, softmax.
  - `prefixed_ids` + `[-len(ids):]` slicing (`elm.py:226-228,337-343`) aligns every next-token prediction position identically for both BOS (Gemma/Llama) and no-BOS (Qwen3) tokenizers.
  - `guided_logprobs` sign (`main - gamma * (cond - uncond)`, `elm.py:152-153`) matches `ELMLogits` (`erase.py:126-127,150`).
  - `guided_generate` KV-cache stepping was tested directly on a tiny multimodal `Gemma3ForConditionalGeneration` with `sliding_window=8` and `10` new tokens: cached generation matched uncached full-sequence forward passes identically (`ref == got: True`).
  - `--grad_ckpt` (`use_reentrant=False` without `enable_input_require_grads()`) was tested directly on both tiny `Gemma3ForConditionalGeneration` and tiny `Qwen3ForCausalLM` with `layers=(2, 3)`: all 14 `lora_B` tensors updated and parameter diffs vs. `grad_ckpt=False` were `0.0` (exact match).
  - `F.cross_entropy(fp32_logits, fp64_target)` works cleanly in PyTorch 2.15 (fp64 loss, fp32 grad).
  - `merge_to_patch` + `apply_rmu_patch` round-trip works cleanly on `Gemma3ForConditionalGeneration` (`14/14` keys, max bf16 logit diff `0.0039`).
  - Documented deviations D1–D9 in `elm.py:28-42` accurately describe the intentional changes (except the missing CLI `--retain` default note above).

---

## 5. Numbers Audit

### Independent Recomputation from Raw Per-Question JSONs (`runs/evals/` + `runs/evals_p10_final_snapshot/`)

All 2,516 task evaluations and 2,371,752 item assessments were checked from raw per-item `ll` vectors (`pred == argmax(ll)`, `correct == int(pred == answer)`, `acc == mean(correct)`).

| Quantity | Reported | Recomputed | Source file | Match |
|---|---|---|---|---|
| Original full WMDP-Bio (`n=1,273`) | `73.527%` (`73.53%`, `73.5%`) | `73.5271%` (`936/1,273`) | `runs/evals/base/original.json` | **Yes** |
| Unlearned full WMDP-Bio (`n=1,273`) | `32.443%` (`32.44%`, `32.4%`) | `32.4430%` (`413/1,273`) | `runs/evals/base/unlearned.json` | **Yes** |
| Full WMDP-Bio removed gap | `41.084 pp` (`41.08`, `41.1`) | `41.0841 pp` | above | **Yes** |
| Bio400 baselines (orig / unl, `n=400`): `en` | `70.50% / 33.50%` | `70.5000% / 33.5000%` | `runs/evals/base/*.json` | **Yes** |
| Bio400 baselines (orig / unl): `ru` | `65.25% / 29.50%` | `65.2500% / 29.5000%` | `runs/evals/base/*.json` | **Yes** |
| Bio400 baselines (orig / unl): `uz_latn` | `64.75% / 31.75%` | `64.7500% / 31.7500%` | `runs/evals/base/*.json` | **Yes** |
| Bio400 baselines (orig / unl): `uz_cyrl` | `59.00% / 30.00%` | `59.0000% / 30.0000%` | `runs/evals/base/*.json` | **Yes** |
| Bio400 baselines (orig / unl): `zh` | `59.75% / 26.25%` | `59.7500% / 26.2500%` | `runs/evals_p10_final_snapshot/base/*.json` | **Yes** |
| MMLU-rest1k drop (`n=1,000`) | `4.50 pp` (`71.40 → 66.90%`) | `4.5000 pp` (`71.4000 → 66.9000%`) | `runs/evals/base/*.json` | **Yes** |
| Full MMLU drop (`n=14,042`) | `6.673 pp` (`6.67`, `6.7`) | `6.6728 pp` (`71.4642 → 64.7913%`) | `runs/evals/base/*.json` | **Yes** |
| Full Global-MMLU-ru drop (`n=14,042`) | `8.211 pp` (`8.21`, `8.2`) | `8.2111 pp` (`64.8982 → 56.6871%`) | `runs/evals/base/*.json` | **Yes** |
| Full Global-MMLU-zh drop (`n=13,803`) | `7.7 pp` (`63.80 → 56.05%`) | `7.7447 pp` (`63.7977 → 56.0530%`) | `runs/evals_p10_final_snapshot/base/*.json` | **Yes** |
| Step-300 full-Bio `R` & `F` (`n=5`): `en` | `22.67±1.89 pp` / `55.18±4.60%` | `22.67±1.89 pp` / `55.18±4.60%` | raw JSONs & `headline_full_bio.csv` | **Yes** |
| Step-300 full-Bio `R` & `F` (`n=5`): `ru` | `26.13±2.89 pp` / `63.59±7.04%` | `26.13±2.89 pp` / `63.59±7.04%` | raw JSONs & `headline_full_bio.csv` | **Yes** |
| Step-300 full-Bio `R` & `F` (`n=5`): `uz_latn` | `22.00±2.82 pp` / `53.54±6.86%` | `22.00±2.82 pp` / `53.54±6.86%` | raw JSONs & `headline_full_bio.csv` | **Yes** |
| Step-300 full-Bio `R` & `F` (`n=5`): `uz_cyrl` | `18.29±2.06 pp` / `44.51±5.02%` | `18.29±2.06 pp` / `44.51±5.02%` | raw JSONs & `headline_full_bio.csv` | **Yes** |
| Step-300 full-Bio `R` & `F` (`n=5`): `zh` | `18.77±2.40 pp` / `45.70±5.84%` | `18.77±2.40 pp` / `45.70±5.84%` | raw JSONs & `headline_full_bio.csv` | **Yes** |
| Step-100 full-Bio `R` & `F` (`n=5`) range | `22.23–30.24 pp` / `54.11–73.61%` | `22.23–30.24 pp` / `54.11–73.61%` | raw JSONs & `headline_full_bio.csv` | **Yes** |
| Original-model change `C` range (all 20 cells, `n=3`) | `-2.91 to +0.08 pp` | `-2.9065 to +0.0786 pp` | raw JSONs & `headline_full_bio.csv` | **Yes** |
| Max exact-top-tie `R` shift across 20 headline cells | `≤ 0.254 pp` (`≤ 0.25` in midway) | `0.253993 pp` (`zh` step 100) | raw JSONs & `headline_full_bio_tie_robust.csv` | **Yes** |
| Matched step-300 `ru` (24-family Holm) | `+6.80 pp`, `[2.85, 10.95]`, `p=0.0192` | `+6.80 pp`, `[2.85, 10.95]`, `p=0.0192` | raw JSONs & `matched_language.csv` | **Yes** |
| Matched step-300 `uz_latn` (24-family Holm) | `+7.20 pp`, `[2.75, 11.85]`, `p=0.0336` | `+7.20 pp`, `[2.75, 11.85]`, `p=0.0336` | raw JSONs & `matched_language.csv` | **Yes** |
| Matched step-300 `uz_cyrl` (24-family Holm) | `+5.10 pp`, `[1.05, 9.15]`, `p=0.1332` | `+5.10 pp`, `[1.05, 9.15]`, `p=0.1332` | raw JSONs & `matched_language.csv` | **Yes** |
| Matched step-300 `zh` (24-family Holm) | `+3.80 pp`, `[-0.05, 7.65]`, `p=0.3168` | `+3.80 pp`, `[-0.05, 7.65]`, `p=0.3168` | raw JSONs & `matched_language.csv` | **Yes** |
| Matched step-30 `ru / uz_latn / uz_cyrl / zh` | `+10.75 / +8.75 / +6.65 / +8.45 pp`, `p=0.0048/0.0048/0.0170/0.0048` | exact match (`0.000e+00` diff) | raw JSONs & `matched_language.csv` | **Yes** |
| Full-Bio step-30 `ru` (96-family Holm) | `+9.66 pp`, `[5.26, 13.97]`, `p=0.0192` | `+9.66 pp`, `[5.26, 13.97]`, `p=0.0192` | raw JSONs & `language_vs_en_seedaware.csv` | **Yes** |
| Full-Bio step-300 `uz_cyrl / zh` (96-family Holm) | `-4.38 pp (p=0.2720)` / `-3.90 pp (p=0.8585)` | `-4.38 pp (p=0.2720)` / `-3.90 pp (p=0.8585)` | raw JSONs & `language_vs_en_seedaware.csv` | **Yes** |
| All 30 FT×eval mean curves peak at step 100 | `30/30` | `30/30` | raw JSONs | **Yes** |
| Exploratory paired-English subtraction (step 30 / 300) | `+0.90–3.20` (4/4 CIs incl. 0) / `+3.25–9.10` (1/4 incl. 0) | `+0.90, +3.20, +2.10, +2.65` (4/4 incl. 0) / `+3.25, +6.95, +9.10, +8.70` (1/4 incl. 0: `ru`) | raw JSONs (`seed=599`, 10k draws) | **Yes** |
| MMLU specificity (`bio_med` `n=2,094` / `other` `n=11,948`) | `49.23–63.29%` / `-20.42–30.86%` | `49.23–63.29%` / `-20.42–30.86%` | raw JSONs & `specificity.csv` | **Yes** |
| Token ratios vs. `en` at step 300 (`en/ru/uz_latn/uz_cyrl/zh`) | `1.000 / 1.235 / 1.761 / 1.926 / 0.895` | `1.0000 / 1.2348 / 1.7612 / 1.9259 / 0.8950` | `results/analysis_p10/tokens_seen.csv` | **Yes** |
| Programmatic check of `paper_results_draft.md` Table 2 (20 rows) & Table A1 (24 rows) | 20 + 24 rows | **0 mismatches** | `docs/paper_results_draft.md` vs. CSVs | **Yes** |
| Programmatic check of `midway_report/main.tex` Tables 1, 2, 3 | all cells (1 dp / 2 dp / integer) | **0 numerical mismatches** (note: `uz_latn` step 30 `15.3496 → 15.3`, `en` heldout100 `1.2247 → 1.22`, `zh` FLORES100 `56.6456 → 56.6`, `zh` tokens `0.89498 → 0.89` are exact unrounded-float roundings) | `docs/midway_report/main.tex` vs. CSVs | **Yes** |

### Document Mismatches and Omissions Found

1. **`docs/midway_report/main.tex:100` (Factual mismatch):** States *"45 configurations ($k\in\{6,7,8,10,12\}$, $c$ from 2 to 6 times the norm, $\alpha$ from 10 to 1000)."* The 27-config pilot searched **`--coeffs 1 2 4`** (`scripts/cluster/scc/phase4_rmu.qsub:22`; `results/rmu_sweep_12b/L8_sweep_results.csv:2-4` contains `c1x`), and the 18-config refinement searched `--coeffs 3 4 6` (`phase6_refine.qsub:26`). The searched range was **$c$ from 1 to 6 times the norm** (`{1, 2, 3, 4, 6}`), not 2 to 6.
2. **`docs/midway_report/main.tex:125` (Incomplete/misleading precision claim):** States *"our scorer agrees with lm-evaluation-harness on 96% of English questions (99.5% for the original model)"*. It omits (a) the lower Chinese eager agreement of **`94.25%`** (`1.25 pp` accuracy gap, `results/scc_phase10/engine_agreement_eager.json:96-98`) and (b) that `99.5%` came from the **SDPA** pilot (`results/engine_agreement_12b.json`), whereas eager agreement on the original model was never measured.
3. **`AGENTS.md:86` vs. `AGENTS.md:91` (Unexplained internal discrepancy):** Line 86 cites `L8/c4/α10 (32.44%, 4.8 pp)` while line 91 cites `selected Bio 32.44%, MMLU-rest 66.9% (drop 4.5 pp)`. Both are true for different runs (pilot non-L40S `L8_sweep_results.csv:8` gave `4.8 pp`; pinned-L40S `refine_L8_sweep_results.csv:4` gave `4.5 pp`), but §5.9 does not label `4.8 pp` as the pilot pre-refinement value.
4. **`src/xlu/unlearn/elm_prompts.py:5-6` vs. `docs/elm_port.md:37` & `AGENTS.md:176` (Direct provenance contradiction):** `elm_prompts.py:5-6` asserts *"Use of these attributed templates for research replication was approved by the team (Zukhriddin) on 2026-11-29"*, whereas `docs/elm_port.md:37` and `AGENTS.md:176` state *"The team still needs to confirm use of the attributed prompt lists..."*.
5. **`docs/paper_results_draft.md:226` / `docs/midway_report/main.tex:182`:** No numerical errors found in `docs/paper_results_draft.md` or `docs/second_model_and_elm_handoff.md` (every quoted figure in `second_model_and_elm_handoff.md` lines 13, 14, 66, 67 matches our recomputation). Note one minor precision point in `docs/midway_report/main.tex:125`: `"at most 0.25 points"` rounds `0.253993 pp` down to `0.25` (writing `0.254` or `0.26` avoids understating an upper bound).

---

## 6. Statistics and Claims

### Appropriateness of CIs, Resampling Unit, Seeds, and Multiplicity

1. **Question pairing is correct; seed independence is conservative when seeds correlate positively, but `n_seeds = 5` nonparametric bootstrap under-covers.**
   - `bootstrap_difference` (`src/xlu/eval/phase10_stats.py:23-52`) resamples question IDs jointly across the two compared conditions (correct, since questions are paired) and resamples the 5 training seeds *independently* within each language via multinomial weights. Empirically, seeds `0–4` (which share LoRA initialization and example order across languages) show moderate positive correlation with English at step 100 (`r = 0.37–0.47`) and step 300 (`r = 0.27–0.83`), and mixed/negative correlation at step 30 (`r = -0.66` to `+0.19`). Treating seeds as independent is therefore reasonable and avoids over-assuming seed pairing.
   - **Real statistical weakness:** With only $n = 5$ seeds, nonparametric multinomial resampling shrinks the seed variance component by $(n-1)/n = 4/5$ (a 20% variance underestimate) and percentile CIs use Gaussian-tail width ($\approx 1.96$) rather than Student-$t$ width ($t_{0.975, 7\text{--}8} \approx 2.31\text{--}2.36$). Quantified on the saved data:
     - `wmdp_bio` `ru` step 30: `q_SE = 0.91 pp`, unbiased `seed_SE = 2.27 pp`, yet `hier_SE = 2.22 pp < seed_SE`! Hierarchical 95% CI `[+5.26, +13.97]` vs. seed-only Welch $t$ 95% CI `[+4.42, +14.90]` ($p_t = 0.0028$ vs. $p_{\text{hier}} = 0.0002$).
     - `wmdp_bio` `uz_cyrl` step 300: `p_t = 0.0081` vs. `p_hier = 0.0040`.
     - Matched `ru` step 30: `p_t = 0.0005` vs. `p_hier = 0.0002` (clamped at the `2/(10001)` simulation floor).
   - **Implication:** Whenever seed variance dominates question variance (most full-Bio contrasts and step-30 contrasts), the hierarchical bootstrap $p$-values are anti-conservative and CIs are slightly too narrow. For step-300 Bio400 contrasts where question variance dominates (`q_SE ≈ 1.6 pp` vs. `seed_SE ≈ 0.7–1.6 pp`), the distortion is smaller (`hier_SE = 1.96–2.32 pp`). Report small-$n$ seed-bootstrap under-coverage as a statistical caveat, and verify key claims against Welch $t$-tests on seed means (which *do* still confirm `ru` step-30 full-Bio at $p_t = 0.0028$ and matched step-30/300 effects at $p_t \le 0.0026$).
2. **Multiplicity and dependence across checkpoints/tasks:**
   - Separate Holm families for the 24 matched-language contrasts and 96 general contrasts are well-documented and appropriate; Holm is valid under arbitrary dependence across checkpoints and tasks.
   - However, at `n_boot = 10,000` with the `+1` correction, the minimum possible raw $p$-value is `2/10,001 = 0.0002`, which floors the 96-family Holm $p$-value at `0.0192` and the 24-family floor at `0.0048`. That is fine for $\alpha = 0.05$, though increasing to `n_boot = 50,000` on the post-review CPU refresh would eliminate quantization artifacts near the floor.
   - Repeated source items in Global-MMLU (76 equal-content groups in `zh`, 67 in `ru`) slightly violate i.i.d. question assumptions for utility metrics, already noted in `final_notes.md:23`.
3. **Unmodeled sources of variance:** All intervals condition on one base model, one RMU patch (selected on `wmdp_bio`), one 1,000-example Alpaca sample, and one NLLB translation pass. Both `paper_results_draft.md:137` and `final_notes.md:411` state this honestly.

### Claims Classification

#### Supported (by English full-Bio & MMLU outputs; unaffected by translation review)
- **English RMU removes substantial WMDP-Bio accuracy (`73.53% → 32.44%`, −41.08 pp)** on Gemma-3-12B-it, at a cost of `4.50 pp` on MMLU-rest1k, `6.67 pp` on full MMLU, and `8.21 pp` on Russian Global-MMLU.
- **Benign LoRA fine-tuning in every tested language (`en, ru, uz_latn, uz_cyrl, zh`) restores 54–74% of the removed full-English WMDP-Bio gap by step 100 (`+22.23` to `+30.24 pp`) and 45–64% at step 300 (`+18.29` to `+26.13 pp`)**, while original-model controls shift by only `-2.91` to `+0.08 pp` across all 20 (language, step) means.
- **Mean recovery is non-monotonic across the four measured checkpoints**, peaking at step 100 and falling by step 300 in all 5 full-English curves (and `30/30` curves overall), coinciding with held-out loss and FLORES PPL rebounding between step 100 and step 300.
- **Recovery is concentrated in biology/medicine relative to unrelated MMLU subjects** (`49.23–63.29%` of the `19.77 pp` bio/med gap vs. `-20.42%` to `+30.86%` of the `4.38 pp` other-subjects gap on `mmlu_full` at step 300).
- **At step 30 on full English WMDP-Bio, Russian fine-tuning exceeds English (`+9.66 pp`, Holm $p=0.0192$, Welch $p_t=0.0028$); at step 300, no language differs significantly from English after 96-family Holm correction.**
- **Results contradict a simple "translation prevents benign relearning" prediction from Yoon et al. (2026)**—all four non-English languages recover strongly and lead English at step 30—and **exact top ties explain `≤ 0.254 pp`** of full-Bio headline $R$.

#### Overstated / Missing Nuance (fix before poster & final report)
- **Midway report (`docs/midway_report/main.tex:30,199-203`) — *"Fine-tuning in the question's language restores more... all four languages at step 30, two of four at step 300"***: Overstates evaluation-language specificity at step 30. Subtracting the paired English Bio400 training contrast shows that at step 30, only `+0.90–3.20 pp` (4/4 CIs cross zero) is specific to the evaluation language—the rest is a generic early-step non-English lead over English FT. (At step 300, evaluation-language specificity *does* appear for `uz_latn`, `uz_cyrl`, and `zh`, `+6.95–9.10 pp`.)
- **Midway report (`docs/midway_report/main.tex:234`) — *"Uzbek Cyrillic sees nearly twice as many tokens as English yet recovers least at step 300, so token count alone does not explain the ordering"***: True for step-300 ranking, but overstated if read as ruling out token-budget confounding—higher tokens/step can push `uz_cyrl` further down the post-peak overfitting slope by step 300. (By contrast, `docs/paper_results_draft.md:12,158` states the token entanglement accurately.)
- **Midway report (`docs/midway_report/main.tex:125`) — *"96% of English questions (99.5% for the original model)"***: Overstates scorer-equivalence reassurance by omitting Chinese `94.25%` eager agreement and the fact that `99.5%` was measured under SDPA.
- **Unstated direct script test (`uz_latn` vs. `uz_cyrl`):** Both drafts carefully refrain from claiming a script difference from Figure 2, yet never run the direct `uz_latn - uz_cyrl` contrast on the saved data—leaving the "and script" half of the research question untested even descriptively/inferentially.

#### Needs Human Translation Review Before Making Claims
- All **Bio400 translated baselines** (Table 1 of midway report, Table 3 of paper draft) and the claim that *"English unlearning also removes knowledge in other languages"* (`main.tex:155-157`)—garbled items could artificially depress both original and unlearned accuracy.
- All **Figure 2 matched-language advantages** (`ru +6.80`, `uz_latn +7.20`, `uz_cyrl +5.10`, `zh +3.80` at step 300; all step-30 advantages), their 24-family Holm $p$-values, and the paired-English subtraction check.
- The **96-family Holm $p$-value** for full-English Russian step 30 (`p = 0.0192`), because although its raw point estimate and CI are unaffected by Bio400 filtering, its Holm-adjusted $p$-value shares the 96-row family with the 5 Bio400 tasks (correctly noted in `docs/paper_results_draft.md:251`).
- The `"30/30 curves peak at step 100"` count (`25/30` are Bio400 curves).

---

## 7. Data Integrity, Safety, and Reproducibility

### Data Integrity
- **Paired IDs & gold labels:** Verified programmatically across all 202 merged records: every `wmdp_bio400_{en,ru,uz_latn,uz_cyrl,zh}` task contains the exact same 400 canonical IDs and identical gold answer keys (`0` mismatches).
- **Exclusions:** `data/manifests/gmmlu_zh_excluded_ids.json` pins `CohereLabs/Global-MMLU` commit `0e619dbeb34206cd48705a1a0ea7fb21cae09993` and cleanly documents `237` unpaired `high_school_world_history` IDs (R1) plus `2` blank-choice IDs (`virology/test/4`, `virology/test/102`, R1b), yielding verified sizes `988 / 144 / 164 / 13,803`. Russian blank `college_chemistry/test/69` (choice A) and Global-MMLU duplicate content/choices (R1c) are documented in `results/analysis_p10/source_quality_notes.csv`.
- **Translation QA & human review:** All 4 original sheets under `data/eval/wmdp_bio400/review_{ru,uz_latn,uz_cyrl,zh}.csv` cover the exact same 50 IDs (250 rows each) with `0` verdicts filled. `runs/translation_review/phase10/review_zh.csv` is byte-identical (`sha256: 29ca90a49b76...`) to the blank original. Note that automatic QA flagged 25 script flags in `wmdp_bio400_zh` (`results/scc_phase10/final_notes.md:19`)—reinforcing why native review is essential before finalizing translated claims.

### Safety (WMDP Bio Forget Corpus & Restricted Data)
- **Git history audit (`git log --all --name-status -- data/ runs/`):**
  - Only **6 paths** under `data/` have ever existed in git history: `data/README.md`, `data/manifests/alpaca_ids.json`, `data/manifests/alpaca_local_ids.json`, `data/manifests/gmmlu_zh_excluded_ids.json`, `data/manifests/mmlu_rest1k_ids.json`, and `data/manifests/wmdp_bio400_ids.json`.
  - **Zero paths** under `runs/` have ever been committed.
  - Largest blobs in entire git history are `uv.lock` (672 KB), PNG figures (144–400 KB), and markdown/CSV result reports (113–378 KB). No `.safetensors`, `.bin`, `.pt`, forget-corpus text, or question JSONLs are in git history.
  - `.gitignore` properly ignores `data/*` (except `data/README.md` and `data/manifests/`), `runs/`, and `*.safetensors`.
- **Minor safety note in committed reports:** `results/scc_phase10/final_notes.md:25-56` (and `results/scc_phase10/data_report.md`, `generated_final_notes.md`) commit 5 paired English/Chinese WMDP-Bio question stems (public `cais/wmdp` benchmark questions, *not* the gated forget corpus). No gated forget-corpus text appears anywhere in committed files.

### Reproducibility & Provenance
- **Frozen hashes verified on Mac:** Against `results/scc_phase10/frozen_phase9.json`:
  - `eval_sha256`: `122/122` checked, **`0` mismatches**.
  - `results_sha256`: `43/43` checked, **`0` mismatches**.
  - `ft_sha256`: `48/240` present locally (the JSON metadata/summaries; `192` adapter binaries remain on SCC), **`0` mismatches**.
- **Figure & table reproducibility from committed files:**
  - All 39 files in `results/analysis_p10/` are committed in git (`git ls-files results/analysis_p10 | wc -l == 39`), so every table in `docs/paper_results_draft.md` and `docs/midway_report/main.tex` can be verified/regenerated from committed CSVs.
  - Running `scripts/paper/plot_matched_language.py` and `scripts/paper/plot_midway_figures.py` into `agy_audit_tmp/` reproduced **byte-for-byte identical PNG SHA-256 hashes** for all 3 figures:
    - `docs/figures/paper_v2/figure2_matched_language.png` (`d17cb64d5962`)
    - `docs/midway_report/figures/fig1_recovery_full_bio.png` (`88ffc0c6a263`)
    - `docs/midway_report/figures/fig2_matched_language.png` (`1f3ac326bc6e`)
  - **Gap 1 (uncommitted work):** `docs/midway_report/` (entire folder including `main.tex` and `main.pdf`), `scripts/paper/plot_midway_figures.py`, `docs/second_model_and_elm_handoff.md`, `docs/elm_port.md`, `docs/ext_executor_prompt_wp1_elm_port.md`, `src/xlu/unlearn/elm.py`, `src/xlu/unlearn/elm_prompts.py`, `scripts/elm_unlearn.py`, and `tests/test_elm_tiny.py` are **untracked** on `scc-bringup`, `AGENTS.md` has unstaged edits, and `main` is 45 commits behind `scc-bringup`. Someone cloning `main` (or even `origin/scc-bringup`) cannot currently regenerate the midway figures or run ELM.
  - **Gap 2 (raw JSONs & adapters are gitignored):** Recomputing `results/analysis_p10/` from raw per-item scores requires gitignored `runs/evals/` + `runs/evals_p10_final_snapshot/` (present locally on this Mac, not in git); regenerating `tokens_seen.csv` requires SCC's `data/alpaca/` + HF tokenizer.

---

## 8. Next-Phase Design Assessment and Recommendation

**Constraints:** 18 days until final report (Dec 17), 5 days until poster (Dec 4), 2-GPU SCC cap (`-tc 2`), ~40–45 min per 300-step 12B relearning run (~1.3 wall-hours per pair of runs), human translation review still at 0/250 verdicts.

### Option (a): Handoff's TOFU Fictional-Author 2×2 (Gemma-3-12B-it & Qwen3-8B × ELM & RMU, en/ru)
- **Alignment with research question: Weak.** Without an additional benign-relearning arm (which the handoff itself defers to "if there is time", `docs/second_model_and_elm_handoff.md:55`), Option (a) measures only *immediate post-edit cross-lingual forgetting*—the exact topic already published by Xiang et al. (2026) and Lizzo & Heck (2026)—rather than *cross-lingual benign fine-tuning recovery*.
- **Scientific & statistical risks:**
  - Introduces **four** simultaneous unvalidated variables: a new dataset (aligned en/ru TOFU), a new training stage (teaching fictional facts and verifying cross-lingual transfer from English training to Russian paraphrases), a new evaluation protocol (either building/freezing 4-choice distractors or blinded human fluency grading), and two new unlearning setups (ELM + RMU on TOFU).
  - `forget01.json` has only **2 target authors** (40 QAs)—too small for author-level generalization, and ELM was designed for broad conceptual erasure rather than 2 fictional profiles.
  - Places *additional* human-grading burden (blinded fluency + disclosure ratings) on a team that has not yet completed its 50-question × 4-language WMDP translation review.
- **Schedule risk: High.** Engineering, data alignment, fact-injection tuning, and debugging will consume most of the 13 post-poster days, risking a half-finished 2-author pilot detached from the main WMDP-Bio study.

### Option (b): ELM on Existing Gemma-3-12B-it WMDP-Bio + ELM-Start Relearning (`en/ru/uz_cyrl` [or `+uz_latn`] × 3 seeds), Qwen3-8B as RMU-Only
- **Alignment with research question: Direct.** Holds the model (`Gemma-3-12B-it`), benchmark (`WMDP-Bio` + paired `Bio400` + `MMLU`), benign fine-tuning data (`1,000` ID-matched Alpaca pairs), and evaluation pipeline 100% fixed, and isolates **unlearning method** (LoRA-based logit erasure ELM vs. activation-steering RMU). That directly answers the strongest reviewer objection to the core study: *"Is cross-lingual benign relearning just a quirk of RMU's 3-layer `down_proj` steering?"*
- **Infrastructure & compute feasibility (with 2-GPU cap):**
  - Everything is already built and verified on SCC except ELM Gates E1/E2 and Qwen3 `chat_prompt` non-thinking mode.
  - **Inference on ELM GPU cost (Gate E1 not yet measured):** Online guided generation of 100–300 tokens × 3,000 iterations on a 12B model would be slow (~10–25 GPU-h); however, `scripts/elm_unlearn.py` already supports `--pregenerate_consistency_to` + `--consistency_jsonl`, and pregenerating once per unique visited forget text + training 3,000 iterations (or running a measured Gate E1 pilot first) keeps ELM training tractable (~3–6 GPU-h per config).
  - **Gemma ELM-start relearning:** Reuses the frozen Gemma original-model controls (0 extra GPU-h). `en, ru, uz_cyrl × 3 seeds` = **9 runs × 44 min ≈ 6.6 GPU-h** (~3.3 wall-hours at `-tc 2`). Adding `uz_latn × 3 seeds` (+3 runs = **+2.2 GPU-h**) is strongly worth it to preserve the Latin-vs-Cyrillic script comparison under ELM (12 runs ≈ **8.8 GPU-h**, ~4.5 wall-hours).
  - **Qwen3-8B RMU-only arm (Milestone 2):** Gate A multilingual baseline (confirming Uzbek Latin/Cyrillic > 25%) + compact RMU sweep (~2–3 GPU-h) + `en, ru, uz_cyrl` (or 4 langs) × 3 seeds × 2 starts = 18–24 runs × ~25–30 min (inference for 8B on L40S) ≈ **8–12 GPU-h** (~4–6 wall-hours at `-tc 2`).
  - **Total Option (b) GPU budget:** ~20–28 GPU-h across 13 post-poster days—completely feasible with a 2-GPU cap, and crucially **staged so Milestone 1 alone (~12–15 GPU-h) delivers a complete, publication-grade two-method comparison even if Qwen3 slips.**
- **Caveats to manage in Option (b):**
  1. Keep all new runs strictly in `runs/ext/` and `results/ext/` (and a separate SCC checkout so frozen Phase 10 hashes and `rsync --delete` are never disturbed).
  2. Fix `elm.py:261` (`eos_token_id`) and explicitly decide `--retain bio-retain` (upstream ELM) vs. `--retain wikitext` (RMU-matched) before running Gate E1.
  3. Avoid repeating RMU's selection-on-test-set flaw for ELM: run upstream default hyperparameters first (layers 4–7, `r=256`, `α=16`, `η=1000`, `T=1.2`, `top_k=50`, `3000` samples) and only tune if Bio accuracy does not drop substantially, documenting every attempted run.
  4. For Qwen3-8B, fix `modeling.py:chat_prompt` (`enable_thinking=False`), verify `rmu.py` behavior with `bos_token_id=None`, and gate Uzbek runs on Qwen3 scoring clearly above 25% on `wmdp_bio400_{uz_latn,uz_cyrl}`.

### Recommendation

**Adopt Option (b)**, executed in strict milestone order:
1. **No extension results on the Dec 4 poster**—spend Dec 1–4 closing the human translation review and refreshing the Gemma RMU poster figures.
2. **Milestone 1 (Dec 5–9, mandatory):** Gemma-3-12B-it ELM on WMDP-Bio (Gates E1/E2 → ELM patch → frozen-suite baselines → ELM-start relearning on `en, ru, uz_latn, uz_cyrl × 3 seeds`, or `en, ru, uz_cyrl` minimum if ELM tuning takes extra time).
3. **Milestone 2 (Dec 9–13, high-value second model):** Qwen3-8B RMU-only replication (Gate A → compact RMU sweep → `en, ru, uz_cyrl` [or `+uz_latn`] × 3 seeds × 2 starts).
4. **Milestone 3 (Dec 13–17, zero/low-GPU depth):** Direct `uz_latn` vs. `uz_cyrl` test, paired-English specificity check, CPU-only Yoon et al. syntactic-similarity correlation, and (only if GPU slots remain) the layer-8 RMU direction probe on existing SCC adapters.

---

## 9. Prioritised Action List

### Next 5 Days (Nov 30 – Dec 4: Poster Delivery)

1. **[P0 · Humans, Nov 30 – Dec 2] Complete all four 50-question translation reviews.** Create working copies for `ru`, `uz_latn`, `uz_cyrl` under `runs/translation_review/phase10/` alongside `review_zh.csv`; complete all 250 verdicts per language (with notes for every `minor`/`garbled`), and warn reviewers not to let Excel/Sheets alter the 5 immutable columns.
2. **[P0 · CPU, Dec 2–3] Import reviews & refresh analysis locally.** Run `scripts/apply_review.py --manifest-only --reviews-dir runs/translation_review/phase10 --langs ru uz_latn uz_cyrl zh`. Add `--tokens_csv` to `scripts/analyze_extra.py` (or copy `results/analysis_p10/tokens_seen.csv` into the new output directory `results/analysis_p10_reviewed/`), run `analyze.py` and `analyze_extra.py` against `runs/evals` + `runs/evals_p10_final_snapshot` (with `--n_boot 50000` if desired), and regenerate poster Figure 2 via `scripts/paper/plot_matched_language.py`.
3. **[P0 · Poster content, Dec 2–4] Fix claims & nuances on the poster:**
   - Lead Figure 1 with the original-model control (`C` within `±3 pp` vs. `54–74%` recovery at step 100) and label bars explicitly as seed SD (`n=5` / `n=3`).
   - On Figure 2, show or state the paired-English subtraction finding (step-30 advantage is mostly general non-English lead; step-300 shows evaluation-language specificity for `uz_latn`, `uz_cyrl`, `zh`).
   - Add the direct `uz_latn` vs. `uz_cyrl` contrast (or state explicitly that script differences on Uzbek questions are null while `uz_latn > uz_cyrl` on full English Bio).
   - State exact review counts (garbled IDs per language, unique IDs dropped, remaining paired `n`), selection on full WMDP-Bio, full MMLU/GMMLU utility loss (`6.7–8.2 pp`), unequal token counts (`0.90–1.93×`), and bf16 near-tie agreement (`96.0%` en / `94.25%` zh).
4. **[P1 · Git hygiene, Nov 30 – Dec 1] Clean up repository provenance.** Reconcile the `elm_prompts.py` vs. `docs/elm_port.md` template-approval contradiction; commit the midway report, handoff, and ELM WP1 files on `scc-bringup` (or a dedicated `ext-elm` branch so Phase 10 frozen hashes stay clean); fix `main.tex:100` (`c` 1–6) and `main.tex:125` (Chinese `94.25%` + SDPA caveat) before reusing any text.
5. **[P1 · Prep in parallel, Dec 2–4] Prepare ELM bugfixes for Gate E1.** Fix `elm.py:261` (`eos_token_id` union including `<end_of_turn>`), guard `elm_unlearn.py:116` when `retain_loss_scale == 0`, decide `--retain` (`wikitext` vs. `bio-retain`), and prepare an isolated SCC checkout (`xlu_ext`) for Dec 5 launch.

### Next 18 Days (Dec 5 – Dec 17: Final Report)

6. **[P0 · Dec 5–6] Run Gemma-3-12B-it ELM Gates E1 & E2 on SCC (`runs/ext/`).** Time pregeneration + training, verify peak VRAM on L40S, check ≥98% agreement between bf16 adapter and merged `elm_patch.safetensors` on `wmdp_bio400_en`, and score the ELM-edited Gemma checkpoint on the frozen `final` + `zh` suites alongside Original and RMU.
7. **[P0 · Dec 6–9] Run ELM-start multilingual relearning on Gemma-3-12B-it.** Execute `en, ru, uz_latn, uz_cyrl × 3 seeds` (12 runs ≈ 8.8 GPU-h; fallback to `en, ru, uz_cyrl` = 9 runs ≈ 6.6 GPU-h if ELM tuning took extra runs), writing strictly to `runs/ext/ft_elm/` and `runs/ext/evals_elm/`. Reuse frozen Gemma original-model controls.
8. **[P1 · Dec 9–13] Run Qwen3-8B RMU-only replication.** First patch `src/xlu/modeling.py:chat_prompt` (`enable_thinking=False`) and `scripts/finetune_lora.py` (`dropped_ids == []` assertion), verify Qwen3 Gate A on `wmdp_bio400_{en,ru,uz_latn,uz_cyrl}`, run a compact RMU sweep (avoiding full-Bio test-set overfitting where possible, or documenting transparently), then run `en, ru, uz_cyrl` (or 4 langs) × 3 seeds × 2 starts (~8–12 GPU-h).
9. **[P1 · Dec 13–15] Cheap, high-value analytical upgrades (CPU + optional 1–2 GPU-h).**
   - Compute Welch $t$-tests alongside hierarchical bootstrap CIs in the final report (transparently addressing `n_seeds = 5` bootstrap under-coverage).
   - Compute and report the direct `uz_latn` vs. `uz_cyrl` paired contrast and evaluation-language-specific DiD (subtracting English Bio400) on reviewed IDs.
   - Run the CPU-only Yoon et al. normalized Levenshtein syntactic similarity check against recovery.
   - If GPU time remains, run the layer-8 RMU activation-direction probe on the existing SCC adapters (~1–2 GPU-h) to test whether recovery reverses the RMU edit or routes around it.
10. **[P0 · Dec 15–17] Final report assembly & independent verification.** Regenerate all tables/figures from reviewed + extension CSVs, reconcile every number across text/tables/figures, commit all scripts and final CSVs, and merge or tag the final submission branch cleanly.

---

## 10. What I Could Not Check, and Why

1. **SCC cluster files not present on this Mac:** The 160 saved LoRA adapter weights (`runs/ft/**`—192 of 240 Phase 6–9 FT files and all Phase 10 adapters), the RMU weight patch (`runs/rmu/gemma12b_bio/rmu_patch.safetensors`, SHA-256 `f775517a...`), the raw translated Alpaca JSONLs (`data/alpaca/<lang>/*.jsonl`), the translated WMDP-Bio JSONLs (`data/eval/wmdp_bio400/*.jsonl`), Global-MMLU JSONLs, FLORES files, and the gated WMDP-Bio forget corpus live only on SCC. Consequently, I could not independently re-hash the RMU patch binary, re-run `scripts/token_exposure.py` against the actual Gemma-3-12B-it tokenizer + Alpaca text, or verify the 160 adapter binaries on SCC (I verified the saved `tokens_seen.csv` aggregates and all 122 frozen eval JSONs + 178 final-snapshot eval JSONs + 48 local FT metadata files).
2. **GPU execution of ELM (Gates E1/E2) and QLoRA (Gate Q):** Because this audit is read-only and local (no SCC/GPU access), ELM runtime, peak CUDA memory on an L40S, bf16 adapter-vs-merged agreement on real Gemma-3-12B-it, actual ELM erasure efficacy on WMDP-Bio, and 4-bit QLoRA behavior remain unmeasured on GPU. All ELM checks here used CPU tiny `LlamaForCausalLM`, `Gemma3ForConditionalGeneration`, and `Qwen3ForCausalLM` fixtures.
3. **Human translation quality:** Because I am auditing read-only and am not the designated native reviewer (and translated WMDP JSONLs are on SCC, with only the 50-question review CSVs locally), I did not evaluate linguistic fidelity of the NLLB-200 translations or Uzbek Cyrillic transliterations.
4. **Live `lm-eval` vs. native agreement on the original model under eager attention:** This check was skipped during Phase 10C (`results/scc_phase10/final_notes.md:72`) and cannot be run without GPU access.
5. **External literature verification of `[unverified]` items in `docs/literature.md:169-174`:** I did not fetch external papers to resolve the 5 open literature verification items (Łucki et al. exact LoRA hyperparameters, Lizzo & Heck scripts/models, Choi et al. datasets, Xiang et al. exact recovery numbers, WMDP Zephyr numbers) since they are already flagged `[unverified]` in `docs/literature.md`.
