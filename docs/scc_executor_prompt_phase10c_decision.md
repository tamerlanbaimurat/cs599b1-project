# Phase 10C decision: eager scorer agreement and the validator bug (planner, 2026-11-05)

This answers the Phase 10C STOP (`results/scc_phase10/phase10c_stop.md`). Everything else in `docs/scc_executor_prompt_phase10.md` and the repair addendum (R1, R1b, R1c) still applies.

## What the disagreement is

I checked the 39 disagreements against the native per-choice log-likelihoods (`ll`) in the baseline records. These are `runs/evals/base/unlearned.json` for en and `runs/evals_p10/base/unlearned.json` for zh. Their predictions match the checker's native predictions 16/16 and 23/23.

- **The native answer scores are rounded to steps of exactly 0.125 nats.** Each choice is a single letter token, so the differences between `ll` values are differences between letter logits. Those logits come out of the bf16 `lm_head`, and at their size bf16 has a resolution of 0.125. The scorer already casts to fp32 before `log_softmax` (`mcq.py:103`), but that happens after this rounding.
- **The disagreements are near-ties.** The native gap between its own pick and lm-eval's pick has a median of 0.25 nats (en) and 0.125 nats (zh). The median margin across all items is 2.06 / 2.00. In 12/16 (en) and 16/23 (zh) disagreements, lm-eval picked native's second choice.
- **Exact ties explain many of them.** The unlearned model has 6 (en) and 13 (zh) questions where the top two choices tie exactly; the original model has 1. Exact ties account for 4 of the en disagreements and 8 of the zh ones. Native `argmax` breaks a tie by taking the first index; lm-eval's different batching and padding change the bf16 logits slightly and break the tie differently.
- **Why the unlearned model and not the pilot.** The unlearned model is near chance on these questions, so its choices are close together. Its RMU-edited layers also put very large activations on bio text, which magnifies bf16 noise. The original model's median margin is 5.9 nats, which is why the pilot agreed at 99.5%.
- **The accuracy differences are not significant.** Exact McNemar test on discordant correct/incorrect pairs: en 6 vs 3, p = 0.51; zh 9 vs 4, p = 0.27. The binomial SE of a 400-item accuracy near 30% is about 2.3 pp.

The 98% per-item threshold was set from the pilot on a confident model. It doesn't suit a near-chance unlearned model scored at bf16 resolution.

## Decision A1: accept the agreement result as a documented deviation

- Record the gate as **"fails the fixed per-item thresholds; accepted by planner decision A1"**, with the numbers above. Don't rewrite the original thresholds or results.
- Every study number comes from the same native scorer at the same bf16/eager settings, so the comparisons inside the study are consistent. Baseline numerical noise in A(m_u) of about 1 pp is shared by all fine-tuning languages and cancels in language differences.
- **Don't change the scorer** (no fp32 `lm_head`, no new tie rule). That would make new numbers incomparable with the 122 frozen records.
- **Paper limitation:** native and lm-eval agree on 96.0% (en) and 94.25% (zh) of the unlearned model's items. Disagreements sit at near-ties, given the 0.125-nat bf16 logit resolution. Accuracy differs by 0.75 / 1.25 pp (McNemar p = 0.51 / 0.27). On the original model, agreement is 99.5% (SDPA pilot).
- **Add to Phase 10F (CPU only, frozen records untouched): tie-robust accuracy.** For every record, also compute accuracy where an item whose gold choice is among k exactly tied top choices counts 1/k. Report exact-tie counts per record, and give the headline R / recovered fraction under this definition beside the standard one.
- **Optional, report-only, not a gate:** if a GPU is free during Phase 10D/E, run `check_native_vs_lmeval.py --attn eager` on the **original** model for `wmdp_bio400_en wmdp_bio400_zh`. This separates "eager attention" from "near-chance unlearned model". About 5 min; skip it if it would delay anything.

## Decision A2: fix the validator through a reviewed migration; don't rerun task 3

1. Fix the JSONL reader in `scc_phase10_guard.py` to iterate the open file by physical lines. Add a regression test for a JSON string containing U+0085, U+2028 and U+2029. Change nothing else in guarded code.
2. **Admission migration receipt.** It records:
   - old and new SHA256 of the changed file(s) only;
   - a diff limited to the parser and its test;
   - re-verification of the 122 frozen records, 360 FT-folder files, 43 result files, 12 data inputs and the patch SHA.

   Don't reinitialize admission or change any other admitted input.
3. **Validate task 3 after the fact; don't rerun it.** Run the fixed validator over task 3's preserved outputs (4 reload scratch records, `engine_agreement_eager.json`) and write a completion receipt clearly labelled `post-hoc validation under A2`. Keep task 3's exit 1 and its 668 s in the accounting.
4. Write `gate_c.json` recording:
   - Gate A-zh: pass;
   - reload: pass, 16/16 exact;
   - eager agreement: fixed thresholds failed, accepted under A1;
   - a reference to this file.

## Resume

Run pytest, commit, sync (don't push). Then continue with **Phase 10D and 10E as briefed**. The first-task STOP rules (90 min, adaptation check, disk preflight) and the 20 GPU-h / 6 h-queue STOPs still apply. Record A1 and A2 in AGENTS.md §5 item 12 and §7.
