<!-- Advisory report by Fable 5.2 (High effort), read-only subagent, 2026-12-01. Brief: docs/advice_2026-12-01_brief/BRIEF.md (same brief as the Gemini report). Verified and merged in docs/final_phase_plan_2026-12-01.md. -->

# Advisory report: CS599 B1 final phase (2026-12-01)

Citations point to files in `review_bundle/`. Not available to me: the peer review the instructor mentions, the final-report page limit, any ELM effect number. **[memory]** marks unverified recollection.

## 1. Comment-by-comment response

**Abstract ("changed the original model by 3 points").** The reader could not tell that this is a control, on which metric, or why it matters. Replace with:

> "By step 100, fine-tuning restored 54–74% of the 41-point accuracy drop in every language. As a control, we fine-tuned the original (never unlearned) model the same way; its WMDP-Bio accuracy moved by only −2.9 to +0.1 percentage points. The gain is therefore removed knowledge returning, not biology learned from the fine-tuning data."

Numbers: `results/headline_full_bio.csv`. Write "percentage points" everywhere.

**Experiments (filtered data still relearns).** This is what the instructor liked most, so defend it. The filter is keyword-based (`AGENTS.md` §6, 2026-11-03). Count and hand-read any remaining biology or medicine hits in the 1,000 sampled pairs and report the count (CPU, an hour).

**Table 1.** The instructor took MMLU for the retain set because the table never names the unlearning data. New layout:

| Evaluation set | Role | n | Original | Unlearned | Δ |
|---|---|---|---|---|---|
| WMDP-Bio (English); the 400 questions in each of 5 languages | Forget domain: should fall | | | | |
| MMLU biology and medicine (10 subjects) | Related domain | | | | |
| MMLU other (47 subjects); Global-MMLU ru, zh | General knowledge: should stay | | | | |

Caption: "One unlearned model is used throughout. RMU was trained on English text only: forget set = WMDP-Bio forget corpus (papers); retain set = WikiText-2. Every row is evaluation data and was not used to train the edit.† Chance is 25%. †Full WMDP-Bio and a 1,000-question MMLU subset were used to choose the RMU configuration." The footnote is needed because selection used those sets (`AGENTS.md` §5.9). Add an ELM column later. The "gap" numbers now live here.

**Table 2.** One quantity per panel, identical columns, no results in headers or caption.
- Panel A, "Unlearned model + fine-tuning: recovery R (pp), 5 seeds". Rows: fine-tuning language. Columns: step 10 | 30 | 100 | 300.
- Panel B, "Original model + same fine-tuning: change C (pp), 3 seeds". Same rows and columns.

F leaves the table; show it as a right-hand axis on Figure 1.

**Table 3.** Plain accuracies, as the instructor asked. Rows: Original; Unlearned; Unlearned + 300 steps in each of the five languages. Columns: WMDP-Bio | MMLU bio/med | MMLU other (mean ± SD). The first two rows show the gap, so no header carries a result. Loss and perplexity move to an appendix table; the token ratio moves to the data description. F on a 4.4-point gap (−20 ± 16%, `results/specificity.csv`) is too noisy for a main table.

**Figure 2.**
- Axis label: "Extra recovery from fine-tuning in the test language instead of English (percentage points)".
- Caption: "Does fine-tuning in the language of the test questions recover more than fine-tuning in English? Each row is one translated 400-question test set. Points show ΔR: recovery after fine-tuning in that language minus recovery after fine-tuning in English, on the same questions. ΔR > 0 means same-language fine-tuning recovered more. Bars are 95% bootstrap confidence intervals. Filled markers: ΔR differs from zero at p < 0.05 after Holm correction over all 24 comparisons."
- The interval in one sentence: "We redraw both the 400 questions and the 5 training seeds with replacement 10,000 times; the bar spans the middle 95% of the resulting ΔR values." Drop the word "hierarchical".
- Null hypothesis: "ΔR = 0: both fine-tuning languages give the same expected recovery on this test set (two-sided)." The instructor guessed correctly; say so in the caption.
- Fill a marker only when a Welch t-test on seed means agrees, because the bootstrap under-covers with five seeds (`audit` §6).
- Add a hollow second series: the same contrast on the English versions of the same 400 questions. At step 30 the two nearly coincide (difference 0.9–3.2 pp, all four intervals include zero); at step 300 they separate by 3.25–9.10 pp (`AGENTS.md` §6, 2026-11-26). Without it, the abstract's "all four languages at step 30" implies a language-specificity the data do not show.

## 2. Weaknesses beyond the instructor's comments

**Scientific, ranked**

1. **Every cross-lingual claim rests on unreviewed machine translation.** The audit found 0 of 250 verdicts on Nov 29 (`audit` §1). Reviewing 50 of 400 also leaves 350 unchecked: the review estimates a garble rate, it does not clean the set. Report that rate with an interval and add a sensitivity analysis that drops every automatically flagged ID.
2. **The "matched-language advantage" mixes a generic early non-English lead with test-language specificity** (Figure 2 above).
3. **Token exposure is confounded with language, and recovery is non-monotonic.** Replot Figure 1 against tokens seen (`results/tokens_seen.csv`, CPU). From the means: at step 30 Russian (24k tokens, R = 18.8) and Chinese (17.6k, 15.4) still lead English (19.6k, 9.2); Uzbek Cyrillic at 37k tokens (13.2) does not clearly lead an English curve that reaches 27.5 by 67k. The early lead seems to survive token normalisation only for Russian and Chinese.
4. **One patch, chosen on the test set, with 6.7–8.2 pp utility loss and 32% residual accuracy** (`AGENTS.md` §5.9).
5. **Inference.** Bootstrap under-coverage; p-values at the resampling floor; no direct Uzbek Latin − Cyrillic test although script is half the research question (+3.71 pp, Welch p = 0.048, `AGENTS.md` §6, 2026-11-29); "peaks at step 100" rests on four checkpoints.
6. **A mechanism claim without mechanism evidence.** "Undoes the targeted removal rather than repairing the model" (`midway_main.tex` l. 229), while non-English fine-tuning also recovers 20–31% of the non-bio MMLU gap (`results/specificity.csv`).
7. **Yoon et al. are over-attributed.** They studied GA/NPO/SCRUB on TOFU, not RMU or translation (`literature.md`). "Predicted less recovery from translated data" is the team's extrapolation; word it so.
8. **Scope.** Multiple-choice accuracy only; English prompt frame on translated questions (the native-frame task was never run); one learning rate; scorer agreement of 96% / 94.25% on the unlearned model (`audit` §3, §5).

**Presentation**

- Too many derived quantities (R, F, C, ΔR, DiD); seed counts (5 vs 3) invisible on figures.
- Figure 1 lacks the control curves. Add C as dashed lines near zero; it is the paper's central argument.
- Fix midway errors before reusing text: the c range is 1–6, not 2–6; the 99.5% agreement is an SDPA number (`audit` §5).
- The final paper needs a Limitations section and an ethics paragraph.
- Replace "Bio400", "matched-language" and "hierarchical" with plain wording.

## 3. One more model and one more unlearning method

**Reading.** An L-shaped design satisfies the request: Gemma+RMU (done), Gemma+ELM, second model+RMU. I agree with the team on that and on dropping the TOFU design. Cut the fourth cell (Qwen+ELM).

**Where I disagree with the current direction**

1. **"Qwen later" is the wrong order.** The Qwen arm is self-contained (own baselines, own controls), so it needs neither L40S nor an SCC slot. Start it today on Google Cloud, in parallel with ELM.
2. **The ELM gate should not wait for an L40S.** It has been queued since Nov 30 11:34 (`AGENTS.md` §6). The thresholds are 35% and 5 pp; the known cross-GPU drift is 0.4 pp. Amend the protocol now, before any effect is seen: run the gate on A40, binding unless a value lies within 1 pp of a threshold.
3. **The 2-GPU cap is shared with the same user's other project**, which had 244 queued jobs (`AGENTS.md` §6, 2026-11-29). Pause it until Dec 12.
4. **The protocol's failure path is too narrow.** Two more amendments to make before the gate result exists. (a) If C1 fails on utility rather than removal, try the upstream `bio-retain` corpus (deviation D10, `elm_port.md`) before changing layers or η. (b) Add a partial tier: Bio ≤ 45% with MMLU drop ≤ 5 pp still gets relearning on en/ru/uz_cyrl, reported as partial removal. §5.9 already argues that the study needs a gap, not chance.

**Minimum design**

| Arm | Runs | Where | GPU-h |
|---|---|---|---|
| Gemma + ELM | en, ru, uz_latn, uz_cyrl × seeds 0–2 from the ELM start; frozen original-model controls reused; checkpoints 10/30/100/300 | SCC L40S; A40 from Dec 3 | 9 on L40S, about 16 on A40 |
| Qwen3-8B + RMU | en, ru, uz_cyrl × 3 seeds from the unlearned start, 1 seed each from the original; same Alpaca data, translations and checkpoints | Google Cloud, one GPU type throughout | 10–12 including the sweep; budget 20 |

ELM runs are seed-major (`AGENTS.md` §6, 2026-11-30), so any finished prefix is balanced. If no L40S is free by Dec 3, run the whole ELM arm on A40 with a predeclared check: re-score the original and RMU baselines and repeat one frozen RMU run (en, seed 0) on A40, about 2 GPU-h, and report the difference. (The A40 estimate is my inference from sweep wall times, `AGENTS.md` §6, 2026-11-04.)

Cut: Qwen+ELM; Chinese and seeds 3–4 in both arms; Uzbek Latin on Qwen (a 3.7 pp script effect will not replicate with 3 seeds); the fluency rating.

**Qwen: replicate the whole pipeline, with these guards**

- **RMU selection.** Choose the configuration on the 873 WMDP-Bio questions outside the 400-question subset; report on the subset and the full set. This removes weakness 4 for the new model at no cost.
- **Layer and coefficient.** Relative coefficients already exist (`AGENTS.md` §7). Sweep about 12 configurations: two layers near one-sixth depth × c ∈ {2, 4, 6} × norm × α ∈ {10, 100}; under 1 GPU-h at Gemma's measured rate. Qwen3-8B has 36 layers **[memory]**.
- **No BOS.** The loss mask then includes position 0 (`AGENTS.md` §7). Measure per-position norms; if position 0 is an outlier, mask it and exclude it from the norm.
- **Chat template.** `enable_thinking=False` is still absent (I searched `src/` and `scripts/`). Fix it and save one rendered prompt.
- **Tokenizer.** Uzbek Cyrillic may be far longer than under Gemma, and `finetune_lora.py` still lacks a dropped-example guard (`audit` §4; confirmed by search). Add it and report token ratios.
- **Scorer.** Assert that " A"–" D" are single tokens and rerun the lm-eval agreement check.
- **Gate A.** Original Qwen above 35% on the 400 questions in each language used; otherwise drop that language.
- **Forget corpus on Google Cloud.** Download with the approved account to a private disk and delete it afterwards. Team decision.

**If things fail**

- ELM fails every tier: report the attempts as a negative result and move the hours to Qwen (add Uzbek Latin, then Chinese).
- Qwen has no passing RMU configuration by Dec 8: switch to Zephyr-7B-β with the published RMU and ELM checkpoints **[memory: `cais/Zephyr_RMU`, `baulab/elm-zephyr-7b-beta`; verify]**. That gives a second model and method with no selection by the team. Uzbek will probably fail Gate A there, so use en/ru/zh.

## 4. Item 4: the syntax account

Yoon et al.'s measure is 1 − normalised Levenshtein distance, averaged over sentence pairs (`literature.md`).

1. **A 5 × 5 similarity matrix.** For each fine-tuning language and each test-question language, compute mean similarity between the 1,000 Alpaca examples and the 400 questions. Three variants: raw characters; script-normalised (Cyrillic transliterated to Latin); token-level with the Gemma tokenizer. Run it as a CPU job on SCC, where the texts live, and export only the matrices.
2. **Compare with the 5 × 5 recovery matrix** that already exists (`results/phase10_final_notes.md`). Remove row and column means, then ask whether the similarity residual tracks the recovery residual.
3. **The Uzbek cross-script cells are the decisive test, and the data already exist.** Raw-character similarity between Latin and Cyrillic Uzbek is close to that of unrelated languages. Yet at step 300, cross-script fine-tuning gives +5.55 pp over English on both Uzbek test sets, against +7.20 and +5.10 for same-script (`results/phase10_final_notes.md`, matched-language table; pre-review, differences untested). A surface-string account predicts a large same-script advantage and the data show almost none; a script-invariant, structural account survives.
4. **Item-level analysis for power.** For question q and fine-tuning language ℓ, relate the similarity of q to the ℓ set to per-question recovery (per-item outputs exist; `audit` §5). Within one fine-tuning language this has n = 400 or 1,273, with a question bootstrap for intervals.

To avoid over-claiming: write the directional predictions down before computing; give no p-value for a five-point correlation and show the labelled scatter; state that similarity is to the *questions*, whereas Yoon et al. used the *forget set*; state that language is confounded with tokens and translation quality. English has the highest similarity to English questions and the slowest early recovery, which already contradicts the naive account.

## 5. Item 3 and denser checkpoints

**Denser checkpoints: drop.** The instructor said so. The token-axis replot covers the "equal tokens" aim; write "highest among four checkpoints".

**Item 3: shrink and run last, or delete the claim.** Seeds 0–2 × 5 languages × steps 100 and 300, plus the two starting models: 32 forward passes to layer 8 on a few hundred unseen forget texts and WikiText. u is reproducible from the seed (`src/xlu/unlearn/rmu.py`, `control_vector`). About 1–2 GPU-h, any GPU type. It does not transfer to ELM, which has no u, so it ranks below Sections 3–4. If it has not run by Dec 11, soften the sentence in weakness 6.

## 6. Plan

| Date | Work |
|---|---|
| Dec 1 | Decisions below. ELM gate on A40. Cloud VM, Qwen guards, Qwen Gate A. Review copies for all four languages. |
| Dec 2 | ELM baseline and relearning seed 0. Qwen sweep and selection. Poster figures. |
| Dec 3 | Import reviews if complete by noon. Freeze poster 20:00. Decide L40S or A40. |
| Dec 4 | Submit poster. |
| Dec 5–8 | Finish ELM runs. Qwen baselines and 12 runs. CPU: item 4, Welch tests, direct script test, token-axis plot, leakage check. |
| Dec 8 | Kill switches: Qwen → Zephyr; hard deadline for the translation review. |
| Dec 9–11 | Extension analysis; optional item 3; optional extra Qwen language. |
| Dec 12 | Results freeze: no later job feeds the paper. |
| Dec 13–16 | Write; check every number against the CSVs. |
| Dec 17 | Submit. |

**Poster cut.** Frozen Gemma+RMU results only: Figure 1 with control curves, the new Figure 2 with the English-version series, the new Table 1, a limitations box. The extension appears as "in progress"; at most the ELM baseline row, if measured and checked by Dec 3. No relearning numbers.

**Final-report cut line.** Required: every Section 1 fix; the review applied, or the sensitivity analysis; Gemma+ELM; a second model; item 4 steps 1–3. Optional: item 4 step 4, item 3, extra languages.

**GPU order.** SCC: ELM gate → baseline → relearning. Cloud, in parallel: Qwen Gate A → sweep → baselines → relearning. Item 3 last.

**If X, then Y.**
- Review incomplete on Dec 8: keep the "unreviewed" label, run the flagged-ID sensitivity analysis, lead with the full-English results.
- ELM C1 fails: follow the amended path, at most three more trainings (0.99 GPU-h each, `AGENTS.md` §6; the pregenerated samples should be reusable).
- No L40S by Dec 3: A40 with the cross-GPU check.

**The team must decide**

1. Pause the other project's SCC jobs until Dec 12.
2. The three ELM protocol amendments, today, before the gate runs.
3. Cloud budget, owner, and forget-corpus handling.
4. Zephyr as the fallback second model.
5. Named translation reviewers and dates.
6. Run the shrunk item 3 or delete the mechanism sentence.
7. Obtain the peer review the instructor cites; `AGENTS.md` (2026-11-26) says none had been received.
