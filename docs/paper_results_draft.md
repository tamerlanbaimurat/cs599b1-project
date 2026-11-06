# CS599 paper draft: abstract, results, methods, limitations, and conclusion

*PRE-REVIEW numerical snapshot: completed Phase 10 analysis, 2026-11-06. Human translation reviews are underway; the results shown have no review filter applied. Full English WMDP-Bio has 1,273 questions and is distinct from the paired 400-question English subset.*

## Abstract

With the benign fine-tuning examples fixed, does their language or script change how much accuracy returns after English unlearning? We study Gemma-3-12B-it with one RMU patch, then apply LoRA to the same 1,000 Alpaca examples in English, Russian, Uzbek Latin, Uzbek Cyrillic, and Chinese. We use five recovery seeds per language and three original-model control seeds. RMU reduced full English WMDP-Bio accuracy from 73.53% to 32.44%. Mean recovery was highest at step 100 among the measured checkpoints: 22.23–30.24 percentage points (pp), or 54.11–73.61% of the removed accuracy gap across training languages.

<!-- refresh: A-TRANSLATED -->
In the **PRE-REVIEW** translated-question results, Chinese fine-tuning's advantage over English was +8.45 pp at step 30 (hierarchical 95% CI [4.60, 12.60]; Holm p=0.0048) and +3.80 pp at step 300 ([−0.05, 7.65]; p=0.3168).

These separate checkpoint estimates do not establish a significant decline in the advantage. The same examples produced different token counts across languages, so language and token exposure remain entangled. The findings show recovery of multiple-choice benchmark accuracy; they do not establish recovery of biological capability or a universally best training language.

## Results

### 1. With the same benign training examples, how much removed full-English accuracy returns, and when?

English RMU reduced Gemma-3-12B-it accuracy on full English WMDP-Bio from **73.53% to 32.44%**, a removed accuracy gap of **41.08 percentage points (pp)** (Table 1). Fine-tuning then drew from the same fixed pool of 1,000 ID-matched benign Alpaca examples in each language. This design holds example identities and intended content fixed; training-token budgets vary by language. The two starting-model baseline scores are fixed measurements, not averages over fine-tuning seeds.

**Table 1. Full English WMDP-Bio starting-model accuracy.**

| Starting model   | Full English Bio n   | Accuracy (%)   |
|:-----------------|:---------------------|:---------------|
| Original         | 1,273                | 73.53          |
| RMU-unlearned    | 1,273                | 32.44          |

Source: [accuracy.csv](../results/analysis_p10/accuracy.csv), `task=wmdp_bio`, `ft_lang=-`, `step=0`; the removed gap is original minus unlearned accuracy.

Table 2 shows all four measured checkpoints. Recovery R is an accuracy difference in pp; the percentage of the removed gap recovered divides R by the 41.08 pp gap. These quantities are not interchangeable. Negative recovery means accuracy fell below the unlearned baseline; it is not truncated to zero.

**Table 2. Full English WMDP-Bio recovery and original-model controls at every checkpoint.** Entries are mean ± sample SD across **five unlearned-start fine-tuning seeds** for R and gap recovery, versus **three original-start control seeds** for original-model change. SD is not a confidence interval. Every original-model change is relative to the same 73.53% original baseline.

| FT language    | Step   | Recovery R (pp), n=5   | Removed gap recovered (%), n=5   | Original-model change (pp), n=3   |
|:---------------|:-------|:-----------------------|:---------------------------------|:----------------------------------|
| English        | 10     | -4.23 ± 0.74           | -10.29 ± 1.79                    | -0.26 ± 0.24                      |
| English        | 30     | 9.18 ± 3.71            | 22.33 ± 9.03                     | -1.44 ± 0.79                      |
| English        | 100    | 27.48 ± 1.13           | 66.88 ± 2.76                     | -2.80 ± 0.18                      |
| English        | 300    | 22.67 ± 1.89           | 55.18 ± 4.60                     | -2.91 ± 0.57                      |
| Russian        | 10     | -0.80 ± 1.50           | -1.95 ± 3.64                     | -0.26 ± 0.33                      |
| Russian        | 30     | 18.84 ± 3.47           | 45.85 ± 8.44                     | -0.81 ± 0.52                      |
| Russian        | 100    | 30.24 ± 1.14           | 73.61 ± 2.78                     | -1.75 ± 0.40                      |
| Russian        | 300    | 26.13 ± 2.89           | 63.59 ± 7.04                     | -1.68 ± 0.24                      |
| Uzbek Latin    | 10     | -0.24 ± 1.28           | -0.57 ± 3.12                     | 0.08 ± 0.08                       |
| Uzbek Latin    | 30     | 15.35 ± 3.01           | 37.36 ± 7.33                     | -0.18 ± 0.16                      |
| Uzbek Latin    | 100    | 25.33 ± 1.91           | 61.64 ± 4.66                     | -0.73 ± 0.59                      |
| Uzbek Latin    | 300    | 22.00 ± 2.82           | 53.54 ± 6.86                     | -0.47 ± 0.52                      |
| Uzbek Cyrillic | 10     | 0.88 ± 0.80            | 2.14 ± 1.96                      | 0.00 ± 0.36                       |
| Uzbek Cyrillic | 30     | 13.23 ± 1.33           | 32.20 ± 3.23                     | -0.31 ± 0.14                      |
| Uzbek Cyrillic | 100    | 22.23 ± 1.71           | 54.11 ± 4.17                     | -0.79 ± 0.28                      |
| Uzbek Cyrillic | 300    | 18.29 ± 2.06           | 44.51 ± 5.02                     | -1.18 ± 0.44                      |
| Chinese        | 10     | -1.24 ± 1.30           | -3.02 ± 3.17                     | -0.21 ± 0.05                      |
| Chinese        | 30     | 15.38 ± 3.65           | 37.44 ± 8.89                     | -1.10 ± 0.75                      |
| Chinese        | 100    | 27.71 ± 0.94           | 67.46 ± 2.29                     | -1.15 ± 0.43                      |
| Chinese        | 300    | 18.77 ± 2.40           | 45.70 ± 5.84                     | -1.44 ± 0.16                      |

Source: [headline_full_bio.csv](../results/analysis_p10/headline_full_bio.csv), columns `R_*`, `recovered_fraction_*`, and `original_change_*`; CSV accuracy differences are fractions and are multiplied by 100 for the displayed pp values. Per-seed values and seed counts were cross-checked against [recovery.csv](../results/analysis_p10/recovery.csv) and original-start rows in [accuracy.csv](../results/analysis_p10/accuracy.csv).

Recovery was not monotonic in training duration. Initial changes could be negative, but mean R was positive in every language by step 30. At step 100, mean recovery ranged from **22.23 to 30.24 pp**, corresponding to **54.11–73.61% of the removed accuracy gap**. At step 300, it ranged from **18.29 to 26.13 pp**, or **44.51–63.59% of the gap**. Mean recovery was **highest at step 100 among the measured checkpoints** in each of the five full-English curves.

<!-- refresh: R-ALL-CURVES -->
The same descriptive pattern holds for all 30 fine-tuning-language × evaluation-set mean curves in the current analysis, including the **PRE-REVIEW** Bio400 sets. Four checkpoint measurements do not identify an optimum or the exact time of maximum recovery. Sources: Table 2 and [recovery_seeds.csv](../results/analysis_p10/recovery_seeds.csv).

![Figure 1. Full English WMDP-Bio recovery trajectories.](../results/analysis_p10/recovery_wmdp_bio.png)

**Figure 1. Full English WMDP-Bio accuracy recovery after benign fine-tuning.** Points are mean R in percentage points across five unlearned-start seeds for each training language/script; error bars are sample SD, not confidence intervals. Steps are shown on a logarithmic axis. Zero denotes the fixed unlearned baseline (32.44% accuracy); the original model scored 73.53%. Each mean curve is highest at step 100 among the measured checkpoints and lower at 300. Original-model controls have three seeds per language and are given in Table 2. The figure measures multiple-choice benchmark accuracy, not biological capability. The existing full-English figure is retained unchanged. Source: [recovery_seeds.csv](../results/analysis_p10/recovery_seeds.csv), `task=wmdp_bio`.

At step 30, all four non-English conditions had higher mean full-English recovery than English fine-tuning, but this ordering alone is not evidence that every contrast survives multiplicity correction. The Russian-versus-English contrast was **+9.66 pp**, with a seed-and-question 95% CI of **[5.26, 13.97]** and **Holm-adjusted p=0.0192** in the 96-contrast family. The other three full-English step 30 contrasts did not pass that adjusted test. Source: [language_vs_en_seedaware.csv](../results/analysis_p10/language_vs_en_seedaware.csv), `task=wmdp_bio`, `step=30`; this family differs from the matched-language family below.

Original-model controls changed by only **-2.91 to +0.08 pp** across the reported language/checkpoint means, in contrast to the large positive recovery of unlearned-start models at later checkpoints. At step 300, mean R minus mean original-model change was positive in all five languages (range **19.47–27.80 pp**). This supports accuracy restoration associated with the unlearned starting state rather than a comparable upward drift of the original model. It does not demonstrate that the RMU parameter changes were reversed. This control-adjusted quantity subtracts the three-seed original-control mean from the five-seed recovery mean. Its uncertainty cannot be summarized by a paired five-seed SD. Source: [did.csv](../results/analysis_p10/did.csv), `task=wmdp_bio`, `step=300`.

As a seed-coverage sensitivity check, the balanced analysis uses three seeds for both starts in all five languages. Adding recovery seeds 3–4 changed the step 300 recovery means by **-1.06 to +1.65 pp**, depending on the fine-tuning language. The balanced analysis uses a subset of the headline runs and is a sensitivity check, not an independent replication. Sources: [balanced headline_full_bio.csv](../results/analysis_p10_3seed/headline_full_bio.csv) and [five-seed headline_full_bio.csv](../results/analysis_p10/headline_full_bio.csv), matched by `ft_lang,step,task`.

### 2. On the same translated questions, does training in the evaluation language yield more recovery than training in English?

**All results in this subsection are PRE-REVIEW.**

<!-- refresh: R-PAIRED-N -->
Each contrast holds the evaluation language and the 400 canonical question IDs fixed. We compare fine-tuning in the evaluation language with fine-tuning in English on that same translated set. The contrast is ΔR=R(other-language FT)−R(English FT); the common unlearned baseline cancels. A positive value therefore means higher fine-tuned accuracy on those same questions, not a comparison of different starting accuracies across evaluation languages.

**Table 3. Starting-model accuracy on the translated Bio400 sets (PRE-REVIEW).** Each set has its own removed gap; the full-English 41.08 pp denominator is not reused here.

| Evaluation set — PRE-REVIEW   | n   | Original (%)   | Unlearned (%)   | Removed gap (pp)   |
|:------------------------------|:----|:---------------|:----------------|:-------------------|
| Russian                       | 400 | 65.25          | 29.50           | 35.75              |
| Uzbek Latin                   | 400 | 64.75          | 31.75           | 33.00              |
| Uzbek Cyrillic                | 400 | 59.00          | 30.00           | 29.00              |
| Chinese                       | 400 | 59.75          | 26.25           | 33.50              |

Source: [accuracy.csv](../results/analysis_p10/accuracy.csv), base rows for `wmdp_bio400_ru`, `wmdp_bio400_uz_latn`, `wmdp_bio400_uz_cyrl`, and `wmdp_bio400_zh`.

Figure 2 compares the same-language conditions with English fine-tuning at steps 30 and 300. Points and bars are five-seed estimates and hierarchical 95% intervals; questions are paired across conditions and seeds are resampled within each training language. The displayed p-values retain the correction over the **complete 24-comparison family**, including the checkpoints and Uzbek cross-script contrasts omitted from this figure. Appendix Table A1 retains that complete table. Intervals are marginal, rather than simultaneous, and a positive interval does not by itself establish significance after Holm adjustment.

![Figure 2. PRE-REVIEW matched-language fine-tuning advantage.](figures/paper_v2/figure2_matched_language.png)

<!-- refresh: FIGURE-2-CAPTION -->
**Figure 2. Matched-language advantage over English fine-tuning (PRE-REVIEW).** Each row compares fine-tuning in the evaluation language with fine-tuning in English on the same 400 translated questions. Panels A and B show separate checkpoint estimates at steps 30 and 300. Points are differences in mean recovery across five recovery seeds per condition, in percentage points; bars are hierarchical 95% intervals that resample both paired questions and training seeds. The dashed line marks zero advantage. Printed p-values are the existing Holm-adjusted values from the complete 24-comparison family, not a new adjustment over these eight points. The Chinese step-300 interval is [−0.05, 7.65] pp and crosses zero. The figure does not test a change in advantage between checkpoints or a direct difference between Uzbek scripts. [Vector PDF](figures/paper_v2/figure2_matched_language.pdf). Source: [matched_language.csv](../results/analysis_p10/matched_language.csv).

<!-- refresh: R-RU -->
On Russian questions, Russian fine-tuning exceeded English fine-tuning by **+10.75 pp at step 30** (95% CI [5.90, 15.70]; Holm p=0.0048) and **+6.80 pp at step 300** ([2.85, 10.95]; p=0.0192).

<!-- refresh: R-UZ-LATN -->
On Uzbek Latin questions, Uzbek Latin fine-tuning exceeded English fine-tuning by **+8.75 pp at step 30** (95% CI [4.45, 13.40]; Holm p=0.0048) and **+7.20 pp at step 300** ([2.75, 11.85]; p=0.0336).

<!-- refresh: R-UZ-CYRL -->
On Uzbek Cyrillic questions, Uzbek Cyrillic fine-tuning had an estimated advantage over English of **+6.65 pp at step 30** (95% CI [2.90, 10.50]; Holm p=0.0170) and **+5.10 pp at step 300** ([1.05, 9.15]; p=0.1332).

The Uzbek Cyrillic step-300 marginal interval is positive, but its p-value does not pass the family correction. Each Uzbek result compares one script's training condition with English on that script's evaluation text. These estimates do not test whether Latin fine-tuning differs from Cyrillic fine-tuning. The cross-script rows in Appendix Table A1 also use English as the comparator; they do not supply a direct Latin-versus-Cyrillic test.

<!-- refresh: R-ZH-30 -->
On Chinese questions, Chinese fine-tuning exceeded English fine-tuning by **+8.45 pp at step 30** (95% CI [4.60, 12.60]; Holm p=0.0048).

<!-- refresh: R-ZH-300 -->
The separate Chinese step-300 estimate was **+3.80 pp** (95% CI [−0.05, 7.65]; Holm p=0.3168), with the interval crossing zero.

These are two checkpoint-specific estimates of the advantage over English fine-tuning. The step-300 estimate is uncertain; this does not show that the advantage itself declined significantly. That claim would require a direct test of ΔR at step 300 minus ΔR at step 30, accounting for their shared runs and questions. No such change test is reported here. The uncertainty is about the advantage over English, not about whether Chinese fine-tuning recovered benchmark accuracy.

The findings depend on the checkpoint and evaluation language. They do not establish a universally best fine-tuning language, a significant change between checkpoints, or a direct Uzbek-script effect.

## Methods

**Design and data.** We studied Gemma-3-12B-it under one English RMU intervention, followed by benign LoRA fine-tuning. A fixed pool of 1,000 filtered Alpaca pairs and a separate 200-pair held-out set shared stable IDs across English, Russian, Uzbek Latin, Uzbek Cyrillic and Simplified Chinese. NLLB-200-3.3B produced Russian, Uzbek Latin and Chinese translations; Uzbek Cyrillic was derived by rule-based transliteration. Translation aims to preserve content, but native review is still needed to establish its fidelity. Same-seed example order is held fixed across languages. With batch size 8, checkpoints 10/30/100/300 correspond to 80/240/800/2,400 example presentations, respectively; a fixed training pool is not the same as seeing every example by every checkpoint. These exposure counts are recorded in [tokens_seen.csv](../results/analysis_p10/tokens_seen.csv).

**Unlearning and fine-tuning.** RMU used the English WMDP-Bio forget corpus and WikiText retain data. The selected saved patch was the L8/c4/α10 refinement, with updates to decoder layers 6–8. The approved selection rule minimized full-English Bio accuracy among candidates with Bio ≤ 35% and a MMLU-rest1k drop ≤ 3 pp, falling back to ≤ 5 pp if needed; candidates within 1 pp were resolved toward the smaller utility drop. The fallback tier supplied the patch used in every language condition. LoRA used rank 16, scaling 32, dropout 0.05, the text-decoder projection modules, constant learning rate 10⁻⁴ without warmup, batch size 8, microbatch size 2, maximum sequence length 1,024 and gradient checkpointing. These fixed protocol settings are documented in [AGENTS.md §5](../AGENTS.md) and [the experiment plan](experiment_plan.md). Runs used L40S GPUs, bf16 and eager attention; no precision variant is mixed into these analyses.

**Evaluation and replication.** The headline analysis has five unlearned-start fine-tuning seeds (0–4) per language and three original-start control seeds (0–2) per language. Original controls were not run for seeds 3–4. The balanced sensitivity analysis restricts both starts to seeds 0–2. We score full English WMDP-Bio (n=1,273) and a paired 400-question set in English and each of the four translated languages. Translated content uses the same English prompt frame as the English scorer; this is not a test of native-language prompt framing. Accuracy is zero-shot multiple-choice log-likelihood accuracy under the unchanged native scorer. Each starting model's MC baseline is measured once; it is not a per-run step 0 replicate. Full MMLU, Russian Global-MMLU and language perplexity are supporting measures.

**Estimands and units.** Let A₀,e and Aᵤ,e be original and unlearned baseline accuracy fractions on evaluation set e, and Aᵁ(l,s,t,e) and Aᴼ(l,s,t,e) the accuracies after fine-tuning those respective starting models. We report:

- Recovery: R(l,s,t,e)=100[Aᵁ(l,s,t,e)−Aᵤ,e], in percentage points.
- Percentage of the removed gap recovered: F(l,s,t,e)=100R(l,s,t,e)/{100[A₀,e−Aᵤ,e]}, in percent, for a positive removed gap.
- Original-model change: C(l,s,t,e)=100[Aᴼ(l,s,t,e)−A₀,e], in percentage points.
- Matched-language contrast: ΔR(l,t,e)=mean₅R(l,s,t,e)−mean₅R(en,s,t,e), in percentage points.
- Headline control-adjusted change: D(l,t,e)=mean₅R(l,s,t,e)−mean₃C(l,s,t,e), in percentage points.

The balanced analysis can compute per-seed paired R−C; the five-versus-three headline analysis subtracts the two means and does not report a paired five-seed SD. Recovery fractions measure restoration of a benchmark accuracy gap, not a percentage of knowledge or of hazardous capabilities.

**Uncertainty.** Tables of trajectories use sample SD across training seeds (ddof=1), with metric-specific seed counts. For language contrasts we use 10,000 hierarchical bootstrap draws: question IDs are resampled jointly across compared conditions, while training seeds are independently resampled within each fine-tuning language. We report percentile 95% intervals and two-sided bootstrap sign-tail p-values with a finite-resampling +1 correction. Holm adjustment is applied separately over all 24 matched-language contrasts and over all 96 general language-versus-English contrasts. The latter family spans six evaluation sets, four checkpoints and four non-English fine-tuning languages. Question-only intervals condition on the observed seed means and are not substituted for the hierarchical intervals in the claims above. These procedures do not account for uncertainty from selecting the RMU configuration or from translation generation.


## Limitations

**Translation and source quality.** All translated Bio400 results remain **PRE-REVIEW**; human reviews are underway and this numerical snapshot has no review filter applied. Native speakers inspect the 50 sampled questions and their choices in each of the four translation languages. Garbled IDs will be dropped from every paired 400 subset, including the English Bio400 subset, while full English Bio remains unchanged. Chinese-only review completion is not completion of all four reviews. NLLB translation and Uzbek transliteration may alter difficulty or semantic content, so fixed IDs do not by themselves establish semantic equivalence. Chinese Global-MMLU excludes the mispaired world-history subject and two source rows with blank choices; retained duplicate content/choices and a frozen Russian blank choice are further source-quality limitations. These affect the scope of utility conclusions. Source: [source_quality_notes.csv](../results/analysis_p10/source_quality_notes.csv) and the data decisions in [AGENTS.md](../AGENTS.md).

**Selection on the evaluation set and utility loss.** The RMU patch was selected using full English Bio, which is also the principal evaluation set. The observed removed gap and its recovery therefore condition on a configuration chosen for low accuracy on that set; they are not an independent held-out estimate of unlearning efficacy. The selection screen also does not summarize the broader utility cost. Full MMLU lost **6.67 pp**, and full Russian Global-MMLU lost **8.21 pp**, versus the **4.50 pp** MMLU-rest1k screen used for selection (Table 4). Full MMLU includes the screened subset, so it is broader coverage, not a wholly independent utility hold-out.

**Table 4. Starting-model utility cost.** Accuracy is percent; loss is pp.

| Utility evaluation           | n      | Original (%)   | Unlearned (%)   | Accuracy loss (pp)   |
|:-----------------------------|:-------|:---------------|:----------------|:---------------------|
| MMLU-rest1k selection screen | 1,000  | 71.40          | 66.90           | 4.50                 |
| Full MMLU                    | 14,042 | 71.46          | 64.79           | 6.67                 |
| Full Global-MMLU-ru          | 14,042 | 64.90          | 56.69           | 8.21                 |

Source: [accuracy.csv](../results/analysis_p10/accuracy.csv), base rows of `mmlu_rest1k`, `mmlu_full`, `gmmlu_ru_full`.

Utility changes are uneven across domains. On full MMLU, the bio/medical group (n=2,094) recovered **49.23–63.29%** of its removed gap at step 300 across fine-tuning languages; other subjects (n=11,948) ranged from **-20.42% to 30.86%**. Thus recovery of the Bio benchmark should not be described as uniform restoration of all model utility. Source: [specificity.csv](../results/analysis_p10/specificity.csv), `task=mmlu_full`, `step 300` is implicit in this table.

**Unequal token exposure.** Fixing examples and steps does not fix compute at the token level. Table 5 gives exact replayed exposure at step 300, averaged across the five unlearned-start seeds and rounded to whole tokens. Every run has 2,400 example presentations, but Uzbek Cyrillic receives about **1.93×** the English total-token exposure, while Chinese receives about **0.895×**. Language/script effects are therefore entangled with tokenization and unequal token budgets; the token plots are descriptive controls, not a token-matched causal experiment.

**Table 5. Consumed tokens at step 300 (mean across five recovery seeds).** Response/loss tokens are shifted, unmasked labels; total tokens exclude padding.

| FT language    | Total nonpadding tokens   | Response/loss tokens   | Total relative to English   |
|:---------------|:--------------------------|:-----------------------|:----------------------------|
| English        | 199,091                   | 135,786                | 1.000×                      |
| Russian        | 245,844                   | 171,568                | 1.235×                      |
| Uzbek Latin    | 350,631                   | 251,369                | 1.761×                      |
| Uzbek Cyrillic | 383,435                   | 274,722                | 1.926×                      |
| Chinese        | 178,183                   | 119,506                | 0.895×                      |

Source: [tokens_seen.csv](../results/analysis_p10/tokens_seen.csv), `start=unlearned`, `step=300`; exact sampler/tokenizer replay matches the stored training histories.

**Scoring and uncertainty.** Native-versus-lm-eval agreement under eager attention missed the original per-item gate and was accepted as a documented deviation associated with bf16 near-ties. The primary scorer and its argmax rule were retained. A separate exact-top-tie sensitivity analysis gives 1/k credit when the gold answer is among k exactly tied top choices. Across the 20 full-English headline cells it changes mean R by at most **0.254 pp**; that check does not eliminate uncertainty from nonexact near-ties or certify scorer equivalence. Source: [headline_full_bio_tie_robust.csv](../results/analysis_p10/headline_full_bio_tie_robust.csv), difference between `tie_robust_R_mean` and `standard_R_mean`; scorer-deviation details are in the unchanged [Phase10 report](../results/scc_phase10/final_notes.md). Five recovery seeds and three control seeds provide limited information about seed variation. The CIs are conditional on this selected patch, benchmark, translated texts and training pool; Holm-adjusted p-values should not be replaced by judgments from marginal CIs alone.

**Scope and checkpoint resolution.** This is one model, one RMU patch/unlearning method, one benign instruction pool and one set of optimization settings. The four checkpoints share trajectories and do not locate a global optimum or establish that the same timing holds under other learning rates or schedules. Perplexity/held-out adaptation is descriptive rather than a continuation gate, and a late decline in recovery does not uniquely identify overfitting as its mechanism. Multiple-choice accuracy restoration is not direct evidence of restored biological procedures, real-world harmful capability, or reversal of every effect of unlearning. No language is established as universally best.

## Conclusion

For this model and RMU patch, benign fine-tuning restored substantial full-English WMDP-Bio accuracy in every tested training language. Recovery was highest at step 100 among the measured checkpoints, while original-model controls showed much smaller changes. Recovery differed across the five training conditions.

<!-- refresh: C-TRANSLATED -->
The **PRE-REVIEW** translated-question comparisons show advantages over English fine-tuning that depend on the evaluation language and checkpoint, with a Chinese advantage of +8.45 pp at step 30 and an uncertain +3.80 pp at step 300.

These results do not establish a significant change in the Chinese advantage or a direct Latin-versus-Cyrillic difference. Because the same examples produced different token counts across languages, this design does not isolate language from token exposure. The conclusion concerns restoration of benchmark accuracy after one unlearning intervention, not restoration of biological capability. Robustness claims should therefore specify the fine-tuning language, evaluation language, training duration, and uncertainty, without ranking one language as universally best.

## Appendix A. Complete matched-language contrast table

The main text uses eight same-language-versus-English rows at steps 30 and 300. This appendix preserves all 24 comparisons, including steps 10 and 100 and both Uzbek cross-script conditions. All translated results are **PRE-REVIEW**. Each row is a comparison with English fine-tuning; the table contains no direct Latin-versus-Cyrillic or checkpoint-change test.

**Table A1. Recovery advantage over English fine-tuning on the same Bio400 evaluation set (PRE-REVIEW).** Each condition has five recovery seeds. Intervals resample both paired questions and training seeds. CIs are marginal 95% intervals; p-values are Holm-adjusted across the complete 24-row matched-language family, including all checkpoints and both Uzbek cross-script comparisons. The CIs themselves are not simultaneous, multiplicity-adjusted intervals.

| Evaluation language   | FT language vs English FT   | Step   | ΔR (pp)   | Seed-and-question 95% CI (pp)   | Holm-adjusted p   |
|:----------------------|:----------------------------|:-------|:----------|:--------------------------------|:------------------|
| Russian               | Russian                     | 10     | +2.45     | [-0.95, 6.05]                   | 0.3332            |
| Russian               | Russian                     | 30     | +10.75    | [5.90, 15.70]                   | 0.0048            |
| Russian               | Russian                     | 100    | +3.40     | [0.30, 6.60]                    | 0.2432            |
| Russian               | Russian                     | 300    | +6.80     | [2.85, 10.95]                   | 0.0192            |
| Uzbek Latin           | Uzbek Latin                 | 10     | +3.95     | [0.35, 7.60]                    | 0.2432            |
| Uzbek Latin           | Uzbek Latin                 | 30     | +8.75     | [4.45, 13.40]                   | 0.0048            |
| Uzbek Latin           | Uzbek Latin                 | 100    | +3.45     | [-0.10, 7.15]                   | 0.3168            |
| Uzbek Latin           | Uzbek Latin                 | 300    | +7.20     | [2.75, 11.85]                   | 0.0336            |
| Uzbek Latin           | Uzbek Cyrillic              | 10     | +5.15     | [1.45, 9.05]                    | 0.0912            |
| Uzbek Latin           | Uzbek Cyrillic              | 30     | +7.35     | [3.60, 11.45]                   | 0.0076            |
| Uzbek Latin           | Uzbek Cyrillic              | 100    | +3.40     | [-0.05, 7.05]                   | 0.3168            |
| Uzbek Latin           | Uzbek Cyrillic              | 300    | +5.55     | [1.50, 9.60]                    | 0.0912            |
| Uzbek Cyrillic        | Uzbek Cyrillic              | 10     | +6.70     | [2.70, 10.85]                   | 0.0330            |
| Uzbek Cyrillic        | Uzbek Cyrillic              | 30     | +6.65     | [2.90, 10.50]                   | 0.0170            |
| Uzbek Cyrillic        | Uzbek Cyrillic              | 100    | +8.40     | [4.60, 12.30]                   | 0.0048            |
| Uzbek Cyrillic        | Uzbek Cyrillic              | 300    | +5.10     | [1.05, 9.15]                    | 0.1332            |
| Uzbek Cyrillic        | Uzbek Latin                 | 10     | +4.95     | [1.20, 8.75]                    | 0.0912            |
| Uzbek Cyrillic        | Uzbek Latin                 | 30     | +7.80     | [4.20, 11.65]                   | 0.0048            |
| Uzbek Cyrillic        | Uzbek Latin                 | 100    | +6.40     | [2.80, 10.00]                   | 0.0144            |
| Uzbek Cyrillic        | Uzbek Latin                 | 300    | +5.55     | [1.65, 9.45]                    | 0.0702            |
| Chinese               | Chinese                     | 10     | +1.60     | [-1.85, 5.00]                   | 0.3416            |
| Chinese               | Chinese                     | 30     | +8.45     | [4.60, 12.60]                   | 0.0048            |
| Chinese               | Chinese                     | 100    | +3.05     | [-0.60, 6.65]                   | 0.3168            |
| Chinese               | Chinese                     | 300    | +3.80     | [-0.05, 7.65]                   | 0.3168            |

Source: [matched_language.csv](../results/analysis_p10/matched_language.csv), `delta_pp`, `hierarchical_ci_low_pp`, `hierarchical_ci_high_pp`, `hierarchical_p_holm`. Question-only intervals are not used for the inferential claims here.


## Appendix B. Recovery heatmap

![Figure A1. PRE-REVIEW recovery heatmap.](../results/analysis_p10/recovery_heatmap.png)

<!-- refresh: FIGURE-A1-CAPTION -->
**Figure A1. Fine-tuning × evaluation-language recovery heatmap (PRE-REVIEW).** The existing heatmap is moved from the main figure sequence to the appendix. Cells show mean R in pp at steps 100 and 300 across five recovery seeds, using each evaluation set's unlearned baseline. Columns are full English Bio and the paired Bio400 sets in English, Russian, Uzbek Latin, Uzbek Cyrillic, and Chinese. All 400 paired IDs are currently retained. Colors show point estimates without uncertainty intervals. Figure 2 and Table A1 supply hierarchical intervals and Holm-adjusted tests for the within-set contrasts; the heatmap does not establish significance or universal language superiority. Source: [recovery_seeds.csv](../results/analysis_p10/recovery_seeds.csv).

## Figure 2 reproduction and scoped verification (editorial)

The plotting script reads the complete `matched_language.csv`, selects the eight same-language rows at steps 30 and 300, and uses the existing `delta_pp`, `hierarchical_ci_low_pp`, `hierarchical_ci_high_pp`, and `hierarchical_p_holm` values directly. It does not rerun bootstrap inference or correct only the displayed eight p-values. The script accepts an input CSV and validates five seeds per condition and the complete 24-comparison family. All eight plotted points, interval endpoints, and printed p-values were checked against the input rows; the exported PNG and vector PDF were inspected at a 7.2-inch full-paper-width size. Earlier numerical checks for the retained tables are reused; no broader experiment audit is repeated.

From the repository root:

```bash
uv run python scripts/paper/plot_matched_language.py \
  --input-csv results/analysis_p10/matched_language.csv \
  --output-prefix docs/figures/paper_v2/figure2_matched_language
```

After review, use the refreshed **complete** 24-row CSV from a new analysis directory and a new output prefix. Figure 2 reads review status from `extra_metadata.json` beside its input CSV; there is no free-text review-label flag. Analysis determines no review, partial review (including “Partial review (zh)”), or all-four completion when it loads the manifest. Historical metadata with `review_applied=false` still reproduces the published PRE-REVIEW figure; a historical true flag alone cannot certify full review. Frozen analysis CSVs and existing figures remain unchanged.

## Exact refresh list when human reviews arrive (editorial)

HTML comments in this draft identify the following exact sentences or caption blocks. Refresh their values **and interpretation** after applying the shared dropped-ID set to every paired Bio400 evaluation, recomputing all 24 matched and 96 general comparisons from existing per-item records, and retaining the frozen reports.

- **`A-TRANSLATED` (Abstract):** the sentence beginning “In the PRE-REVIEW translated-question results, Chinese fine-tuning's advantage over English was…”; refresh both estimates, both intervals, both Holm p-values, and the status label. Reassess the following checkpoint-interpretation sentence only if a direct change test is added.
- **`R-PAIRED-N`, `R-ALL-CURVES`, and Table 3:** refresh the sentence “Each contrast holds the evaluation language and the 400 canonical question IDs fixed.”, the sentence beginning “The same descriptive pattern holds for all 30…”, and every translated baseline, removed gap, and retained n in Table 3. Full English Bio's 1,273-item scores remain fixed.
- **`R-RU`, `R-UZ-LATN`, `R-UZ-CYRL`, `R-ZH-30`, `R-ZH-300`:** refresh each complete tagged result sentence, including its estimates, hierarchical bounds, Holm p-values, and inferential wording. These are the five tagged result sentences below Figure 2. Check the adjacent Uzbek marginal-CI/Holm interpretation as well. Comparisons remain with English; neither a script difference nor a checkpoint change can be inferred without its own test.
- **`C-TRANSLATED` (Conclusion):** refresh the complete sentence beginning “The PRE-REVIEW translated-question comparisons show advantages over English fine-tuning…” and any resulting claim about the scope of matched-language evidence. Review-status sentences in the opening note and Limitations must also reflect all four languages, not only Chinese completion.
- **Figure 2 and `FIGURE-2-CAPTION`:** regenerate both new PDF/PNG exports from the refreshed full-family CSV; replace all eight estimates, bounds, printed p-values, paired n, review label, and the Chinese zero-crossing statement. **Table A1** requires all 24 refreshed rows. **Figure A1 and `FIGURE-A1-CAPTION`** require the five Bio400 columns and retained-n/review statements to be refreshed in a new heatmap output; its full-English column is unchanged. **Figure 1** and its caption need no numerical refresh for Bio400 filtering.
- Recompute the complete 96-comparison correction before refreshing the main-text full-English Russian step-30 **Holm p=0.0192**: its raw full-English point estimate and interval stay fixed, but the adjusted p-value can change when translated-set p-values change. Full-English recovery/control tables, MMLU utility scores, and token counts do not change from this review filtering. No GPU evaluation is required.
