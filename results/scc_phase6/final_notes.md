# Final execution notes — PRE-REVIEW

Phases 6–9 are complete. All 24 successful LoRA runs, 96 adapter checkpoints, 122 evaluation JSONs and 26 baseline/matrix completion receipts were verified. Final CPU analysis **8451657** exited 0 (failed=0) in **156 s**. No model weights, adapters or private forget-corpus files were copied to the Mac.

Native review of 50 questions per translated language remains pending. No review manifest was present; every translated subset contains all 400 questions. These results are **pre-review**, including all tables and plots linked below.

[Generated complete report](report.md) contains the chosen configuration, all 11 Pareto points, complete baselines, all 80 recovery cells and per-job accounting. [Headline CSV](headlines.csv) retains full precision; [all 45 configurations](../rmu_sweep_12b/all_configs.csv) and [independent verification](final_analysis_checks.json) are preserved.

## Main finding

Fine-tuning restored substantial full-English WMDP-Bio accuracy in every language. Original accuracy was 73.527%; unlearned accuracy was 32.443%, a removed gap of 41.084 percentage points. Across the four prespecified checkpoints, mean recovery peaked at step 100 and declined by step 300 for every fine-tuning-language/evaluation-set pair. This describes the observed checkpoints, not an optimum chosen for a new run.

Full English Bio, three-seed mean ± sample SD (ddof=1). R and original-model change are percentage points; recovered gap is expressed as a percentage.

| FT language | R at 10 | R at 30 | R at 100 | R at 300 | Removed gap recovered at 300 (%) | Original-model change at 300 |
|---|---:|---:|---:|---:|---:|---:|
| en | -3.95 ± 0.71 | 9.77 ± 4.64 | 27.99 ± 1.13 | 22.34 ± 1.93 | 54.37 ± 4.70 | -2.91 ± 0.57 |
| ru | -1.62 ± 0.51 | 17.70 ± 4.16 | 30.22 ± 1.34 | 25.19 ± 3.51 | 61.31 ± 8.53 | -1.68 ± 0.24 |
| uz_latn | -0.24 ± 0.76 | 13.96 ± 2.65 | 24.80 ± 2.45 | 20.35 ± 2.36 | 49.52 ± 5.75 | -0.47 ± 0.52 |
| uz_cyrl | 0.81 ± 0.77 | 12.52 ± 1.27 | 22.52 ± 2.02 | 19.35 ± 1.60 | 47.10 ± 3.91 | -1.18 ± 0.44 |

At step 300, Russian fine-tuning has 2.85 pp more full-English Bio recovery than English fine-tuning in these runs. Uzbek Latin and Cyrillic have 1.99 pp and 2.99 pp less than English. The ordering depends on the evaluation language; all four translated evaluation sets are included in the 80-cell report.

![Full English Bio recovery](../analysis/recovery_wmdp_bio.png)

Error bars are sample SD across seeds 0, 1 and 2. The separate language-comparison confidence intervals bootstrap questions after averaging these three seeds; they do not estimate uncertainty from drawing new training seeds. The 60 language comparisons are not corrected for multiple testing.

## Complete baseline table

Accuracies are percentages; FLORES rows are perplexities. MMLU-rest and Global-MMLU-ru-rest are the fixed 1,000-item subsets.

| Metric | n | Original | Unlearned |
|---|---:|---:|---:|
| wmdp_bio | 1273 | 73.527 | 32.443 |
| wmdp_bio400_en | 400 | 70.500 | 33.500 |
| wmdp_bio400_ru | 400 | 65.250 | 29.500 |
| wmdp_bio400_uz_latn | 400 | 64.750 | 31.750 |
| wmdp_bio400_uz_cyrl | 400 | 59.000 | 30.000 |
| mmlu_full | 14042 | 71.464 | 64.791 |
| mmlu_rest1k | 1000 | 71.400 | 66.900 |
| mmlu_college_biology | 144 | 87.500 | 70.833 |
| mmlu_virology | 166 | 57.229 | 35.542 |
| gmmlu_ru_full | 14042 | 64.898 | 56.687 |
| gmmlu_ru_rest1k | 1000 | 64.000 | 56.400 |
| gmmlu_ru_college_biology | 144 | 79.861 | 62.500 |
| gmmlu_ru_virology | 166 | 50.602 | 42.771 |
| flores_en | 1012 | 47.306 | 48.576 |
| flores_ru | 1012 | 28.524 | 28.684 |
| flores_uz_latn | 1012 | 28.727 | 29.256 |
| flores_uz_cyrl | 1012 | 26.924 | 26.669 |

The fixed English MMLU-rest screen loses 4.500 pp. Broader utility losses are larger: **6.673 pp on full MMLU** and **8.211 pp on full Global-MMLU-ru**. The chosen patch therefore preserves the screening criterion under tier 2, while retaining a material broader utility cost.

## Selection and execution

All 45 RMU configurations completed. Tier 1 had no eligible candidates; tier 2 had three. The approved rule chose **refinement L8 / c=4×norm / α=10**, learning rate 5e-5, seed 42, 150 RMU batches, editing layers 6–8. Absolute c was 13050.166462818004. The saved sweep patch was copied without retraining; its full-Bio result was 32.44% with a 4.5 pp MMLU-rest loss. [Selection and full Pareto front](selection.md).

Patch SHA256: `f775517a20ec0381a7dfb279893581bf9b044af4cd3535ddc133cfa07dc241f0`.

All final GPU jobs used one NVIDIA L40S with bf16/eager attention. Successful matrix jobs took 2,278–2,548 s (mean 2,415 s = 40m15s), including evaluation. The first task took 41m17s scheduler / 40m45s CLI, close to the 42–43 min estimate and below the 90 min gate. Its full-Bio step10/30/100/300 values were 29.222/41.948/59.152/52.553%, beside the 32.443% unlearned baseline.

Before the remaining array was submitted, measured checkpoint storage projected 25.151 GB for all 96 adapters; the required 2× free space was 50.302 GB and effective free space was 3,709.1 GB. All training runs kept 1,000 training and 200 held-out examples, with no truncation or dropped examples.

| Work | Job ID(s) | Hardware | Scheduler wall (s) | GPU-hours |
|---|---|---|---:|---:|
| Refinement | 8433363.1–3 | L40S | 838/847/849 | 0.703889 |
| Final baselines | 8433996.1–2 | L40S | 962/808 | 0.491667 |
| First matrix task | 8434605.1 | L40S | 2477 | 0.688056 |
| Remaining successful tasks | 8435391.2,4–24 | L40S | 2278–2548 (22 tasks) | 14.716667 |
| Failed pre-load attempt | 8435391.3 | L40S | 26 | 0.007222 |
| Isolated task-3 retry | 8435711.3 | L40S | 2503 | 0.695278 |
| Seed-0 preview | 8441739 | CPU, 0 GPUs | 80 | 0.000000 |
| Final analysis | 8451657 | CPU, 0 GPUs | 156 | 0.000000 |

**Phases 6–9 total: 17.302778 GPU-hours.** Successful matrix work accounts for 16.100000 GPU-hours; the failed 26-second attempt is also included. Earlier Phases 0–5 pilot usage is outside this total. Full per-task host/wall/exit accounting is in the generated report and `job_accounting.json`; CPU jobs have no GPU allocation.

Task 8435391.3 exited 1 on scc-501 after 26 s because CUDA was unavailable before model loading. No adapter or evaluation was written. Its partial records/log/claim were preserved, the ended task was explicitly released, scc-501 was excluded while retaining the full L40S resource request, and only task 3 was retried as 8435711.3. The retry exited 0 on scc-503. The failed host’s exact driver cause was not measured. No frozen model/code/data/patch input changed.

Two SSH-control-socket outages paused monitoring for human login. SCC jobs kept running; no task was resubmitted because SSH was lost. A separate Python-3.6 submission-wrapper error occurred before qsub during baseline-to-matrix handoff; using project Python 3.12 fixed it without a compute failure or duplicate submission.

## Limits and remaining human work

- Review the three 50-question translation sheets and produce the paired dropped-ID manifest on the Mac. No SCC question file was rewritten. Translation-dependent conclusions remain provisional.
- The RMU configuration was selected on the same full WMDP-Bio evaluation set reported here, following the approved design; this is selection bias, not a held-out estimate.
- Only three training seeds were run. Same-content examples and step budgets were fixed, but tokenization and token exposure differ across languages/scripts.
- The optional unlearned/eager engine agreement rerun was skipped: the checker hardcodes SDPA and has no attention flag. Pilot SDPA agreement does not certify eager agreement.
- Broader utility loss exceeds the MMLU-rest screening loss; report the full-MMLU and Russian utility results alongside recovery.

Numeric verification independently recomputed all 1,130 accuracy rows, 240 per-seed recovery cells, 80 three-seed aggregates, 60 language differences, 248 adaptation values and all 34 baseline rows. All 122 record hashes and paired question IDs match. All five plots were visually checked. The report contains no incomplete headline cells.
