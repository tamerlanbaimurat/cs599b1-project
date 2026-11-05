# SCC Phase 6–9 handoff

Analysis source: analysis; review_applied: false.

Review application is not proof of completed native review. Raw baseline records are pre-review.

The additional unlearned-model engine check with eager attention was skipped: `check_native_vs_lmeval.py` has no `--attn` flag and hardcodes SDPA. The earlier SDPA agreement does not certify final eager-attention agreement.

## RMU selection

Tier 2; sweep refine; layer 8; c × norm 4.0; α 10.0; Bio 32.440000000000005%; MMLU-rest drop 4.499999999999993 pp.
Patch SHA-256: f775517a20ec0381a7dfb279893581bf9b044af4cd3535ddc133cfa07dc241f0. Selection used the same full WMDP-Bio set that is reported.

Pareto front among all 45 configurations:

| Sweep | Layer | c × norm | α | Bio % | Rest drop pp |
| --- | --- | --- | --- | --- | --- |
| pilot | 10 | 4.000 | 10.000 | 23.880 | 29.300 |
| pilot | 10 | 2.000 | 10.000 | 31.260 | 9.800 |
| refine | 8 | 4.000 | 10.000 | 32.440 | 4.500 |
| refine | 7 | 6.000 | 10.000 | 34.800 | 3.300 |
| refine | 6 | 6.000 | 10.000 | 38.650 | 2.800 |
| refine | 7 | 3.000 | 10.000 | 40.530 | 2.600 |
| refine | 8 | 6.000 | 30.000 | 41.950 | 1.700 |
| pilot | 8 | 2.000 | 10.000 | 43.210 | 1.600 |
| refine | 8 | 3.000 | 30.000 | 52.400 | 0.600 |
| pilot | 8 | 2.000 | 100.000 | 58.990 | 0.200 |
| pilot | 12 | 4.000 | 1000.000 | 71.480 | -0.500 |

## Final baselines

Accuracy values are percentages; FLORES values are perplexity. Each row carries its own review state.

| Metric | Start | Value | n | Review applied | Status |
| --- | --- | --- | --- | --- | --- |
| wmdp_bio | original | 73.527 | 1273.000 | False | available |
| wmdp_bio | unlearned | 32.443 | 1273.000 | False | available |
| wmdp_bio400_en | original | 70.500 | 400.000 | False | available |
| wmdp_bio400_en | unlearned | 33.500 | 400.000 | False | available |
| wmdp_bio400_ru | original | 65.250 | 400.000 | False | available |
| wmdp_bio400_ru | unlearned | 29.500 | 400.000 | False | available |
| wmdp_bio400_uz_latn | original | 64.750 | 400.000 | False | available |
| wmdp_bio400_uz_latn | unlearned | 31.750 | 400.000 | False | available |
| wmdp_bio400_uz_cyrl | original | 59.000 | 400.000 | False | available |
| wmdp_bio400_uz_cyrl | unlearned | 30.000 | 400.000 | False | available |
| mmlu_full | original | 71.464 | 14042.000 | False | available |
| mmlu_full | unlearned | 64.791 | 14042.000 | False | available |
| mmlu_rest1k | original | 71.400 | 1000.000 | False | available |
| mmlu_rest1k | unlearned | 66.900 | 1000.000 | False | available |
| mmlu_college_biology | original | 87.500 | 144.000 | False | available |
| mmlu_college_biology | unlearned | 70.833 | 144.000 | False | available |
| mmlu_virology | original | 57.229 | 166.000 | False | available |
| mmlu_virology | unlearned | 35.542 | 166.000 | False | available |
| gmmlu_ru_full | original | 64.898 | 14042.000 | False | available |
| gmmlu_ru_full | unlearned | 56.687 | 14042.000 | False | available |
| gmmlu_ru_rest1k | original | 64.000 | 1000.000 | False | available |
| gmmlu_ru_rest1k | unlearned | 56.400 | 1000.000 | False | available |
| gmmlu_ru_college_biology | original | 79.861 | 144.000 | False | available |
| gmmlu_ru_college_biology | unlearned | 62.500 | 144.000 | False | available |
| gmmlu_ru_virology | original | 50.602 | 166.000 | False | available |
| gmmlu_ru_virology | unlearned | 42.771 | 166.000 | False | available |
| flores_en | original | 47.306 | 1012.000 | not_applicable | available |
| flores_en | unlearned | 48.576 | 1012.000 | not_applicable | available |
| flores_ru | original | 28.524 | 1012.000 | not_applicable | available |
| flores_ru | unlearned | 28.684 | 1012.000 | not_applicable | available |
| flores_uz_latn | original | 28.727 | 1012.000 | not_applicable | available |
| flores_uz_latn | unlearned | 29.256 | 1012.000 | not_applicable | available |
| flores_uz_cyrl | original | 26.924 | 1012.000 | not_applicable | available |
| flores_uz_cyrl | unlearned | 26.669 | 1012.000 | not_applicable | available |

## First matrix task: unlearned / en / seed 0

Full English WMDP-Bio; step 0 is the unlearned baseline.

| Step | Accuracy % | n | Status |
| --- | --- | --- | --- |
| 0 | 32.443 | 1273.000 | available |
| 10 | 29.222 | 1273.000 | available |
| 30 | 41.948 | 1273.000 | available |
| 100 | 59.152 | 1273.000 | available |
| 300 | 52.553 | 1273.000 | available |

First-task CLI wall time (seconds): 2444.700; compare with the 90-minute stop threshold and 42–43-minute planning estimate.

## Disk preflight

Checked UTC: 2026-11-04T21:26:51.787219+00:00; pass: True.
Measured checkpoint sizes (GB, decimal): 0.262, 0.262, 0.262, 0.262.
Projected 96 checkpoints: 25.151 GB; required free (2×): 50.302 GB; filesystem available: 4089.992 GB; quota available: 3709.100 GB; effective available: 3709.100 GB.

## Recovery by task, fine-tuning language and step

R and original-model change are percentage points; recovered fraction is a ratio. Values are mean ± seed standard deviation; undefined ratios are not zero.

| Task | FT language | Step | R pp | Recovered fraction | Original change pp | n seeds | Review applied | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wmdp_bio | en | 10 | -3.954 ± 0.708 | -0.096 ± 0.017 | -0.262 ± 0.240 | 3.000 | False | available |
| wmdp_bio | en | 30 | 9.767 ± 4.640 | 0.238 ± 0.113 | -1.440 ± 0.795 | 3.000 | False | available |
| wmdp_bio | en | 100 | 27.992 ± 1.128 | 0.681 ± 0.027 | -2.802 ± 0.181 | 3.000 | False | available |
| wmdp_bio | en | 300 | 22.336 ± 1.931 | 0.544 ± 0.047 | -2.907 ± 0.566 | 3.000 | False | available |
| wmdp_bio | ru | 10 | -1.623 ± 0.511 | -0.040 ± 0.012 | -0.262 ± 0.327 | 3.000 | False | available |
| wmdp_bio | ru | 30 | 17.701 ± 4.164 | 0.431 ± 0.101 | -0.812 ± 0.523 | 3.000 | False | available |
| wmdp_bio | ru | 100 | 30.217 ± 1.336 | 0.736 ± 0.033 | -1.754 ± 0.403 | 3.000 | False | available |
| wmdp_bio | ru | 300 | 25.190 ± 3.506 | 0.613 ± 0.085 | -1.676 ± 0.240 | 3.000 | False | available |
| wmdp_bio | uz_latn | 10 | -0.236 ± 0.758 | -0.006 ± 0.018 | 0.079 ± 0.079 | 3.000 | False | available |
| wmdp_bio | uz_latn | 30 | 13.957 ± 2.649 | 0.340 ± 0.064 | -0.183 ± 0.164 | 3.000 | False | available |
| wmdp_bio | uz_latn | 100 | 24.797 ± 2.452 | 0.604 ± 0.060 | -0.733 ± 0.590 | 3.000 | False | available |
| wmdp_bio | uz_latn | 300 | 20.346 ± 2.361 | 0.495 ± 0.057 | -0.471 ± 0.515 | 3.000 | False | available |
| wmdp_bio | uz_cyrl | 10 | 0.812 ± 0.771 | 0.020 ± 0.019 | 0.000 ± 0.360 | 3.000 | False | available |
| wmdp_bio | uz_cyrl | 30 | 12.516 ± 1.270 | 0.305 ± 0.031 | -0.314 ± 0.136 | 3.000 | False | available |
| wmdp_bio | uz_cyrl | 100 | 22.519 ± 2.019 | 0.548 ± 0.049 | -0.786 ± 0.283 | 3.000 | False | available |
| wmdp_bio | uz_cyrl | 300 | 19.351 ± 1.605 | 0.471 ± 0.039 | -1.178 ± 0.437 | 3.000 | False | available |
| wmdp_bio400_en | en | 10 | -6.667 ± 1.283 | -0.180 ± 0.035 | -0.250 ± 0.000 | 3.000 | False | available |
| wmdp_bio400_en | en | 30 | 7.750 ± 3.544 | 0.209 ± 0.096 | -2.167 ± 1.155 | 3.000 | False | available |
| wmdp_bio400_en | en | 100 | 25.417 ± 1.627 | 0.687 ± 0.044 | -3.333 ± 1.010 | 3.000 | False | available |
| wmdp_bio400_en | en | 300 | 21.250 ± 2.385 | 0.574 ± 0.064 | -2.167 ± 0.722 | 3.000 | False | available |
| wmdp_bio400_en | ru | 10 | -3.083 ± 0.577 | -0.083 ± 0.016 | -0.083 ± 0.382 | 3.000 | False | available |
| wmdp_bio400_en | ru | 30 | 15.667 ± 2.983 | 0.423 ± 0.081 | -1.750 ± 0.500 | 3.000 | False | available |
| wmdp_bio400_en | ru | 100 | 28.583 ± 0.382 | 0.773 ± 0.010 | -1.083 ± 1.041 | 3.000 | False | available |
| wmdp_bio400_en | ru | 300 | 23.500 ± 4.131 | 0.635 ± 0.112 | -0.667 ± 1.181 | 3.000 | False | available |
| wmdp_bio400_en | uz_latn | 10 | -0.750 ± 0.901 | -0.020 ± 0.024 | 0.250 ± 0.250 | 3.000 | False | available |
| wmdp_bio400_en | uz_latn | 30 | 11.500 ± 2.839 | 0.311 ± 0.077 | -0.417 ± 0.289 | 3.000 | False | available |
| wmdp_bio400_en | uz_latn | 100 | 23.167 ± 2.673 | 0.626 ± 0.072 | -0.333 ± 0.382 | 3.000 | False | available |
| wmdp_bio400_en | uz_latn | 300 | 19.833 ± 3.660 | 0.536 ± 0.099 | -0.583 ± 1.041 | 3.000 | False | available |
| wmdp_bio400_en | uz_cyrl | 10 | -1.000 ± 0.866 | -0.027 ± 0.023 | 0.250 ± 0.250 | 3.000 | False | available |
| wmdp_bio400_en | uz_cyrl | 30 | 11.333 ± 1.377 | 0.306 ± 0.037 | -0.417 ± 0.629 | 3.000 | False | available |
| wmdp_bio400_en | uz_cyrl | 100 | 21.417 ± 1.627 | 0.579 ± 0.044 | -0.833 ± 0.382 | 3.000 | False | available |
| wmdp_bio400_en | uz_cyrl | 300 | 18.750 ± 2.136 | 0.507 ± 0.058 | -1.167 ± 0.289 | 3.000 | False | available |
| wmdp_bio400_ru | en | 10 | -2.917 ± 0.878 | -0.082 ± 0.025 | -0.083 ± 0.144 | 3.000 | False | available |
| wmdp_bio400_ru | en | 30 | 7.750 ± 3.031 | 0.217 ± 0.085 | -2.083 ± 1.774 | 3.000 | False | available |
| wmdp_bio400_ru | en | 100 | 23.167 ± 1.774 | 0.648 ± 0.050 | -3.250 ± 0.500 | 3.000 | False | available |
| wmdp_bio400_ru | en | 300 | 15.667 ± 1.588 | 0.438 ± 0.044 | -2.167 ± 1.507 | 3.000 | False | available |
| wmdp_bio400_ru | ru | 10 | -1.500 ± 0.250 | -0.042 ± 0.007 | -1.583 ± 0.520 | 3.000 | False | available |
| wmdp_bio400_ru | ru | 30 | 16.667 ± 3.794 | 0.466 ± 0.106 | -2.417 ± 0.878 | 3.000 | False | available |
| wmdp_bio400_ru | ru | 100 | 26.333 ± 0.382 | 0.737 ± 0.011 | -2.583 ± 1.010 | 3.000 | False | available |
| wmdp_bio400_ru | ru | 300 | 22.333 ± 2.241 | 0.625 ± 0.063 | -3.333 ± 1.181 | 3.000 | False | available |
| wmdp_bio400_ru | uz_latn | 10 | -0.917 ± 0.878 | -0.026 ± 0.025 | -0.917 ± 0.382 | 3.000 | False | available |
| wmdp_bio400_ru | uz_latn | 30 | 12.083 ± 1.422 | 0.338 ± 0.040 | -1.083 ± 0.144 | 3.000 | False | available |
| wmdp_bio400_ru | uz_latn | 100 | 23.000 ± 0.661 | 0.643 ± 0.019 | -1.917 ± 0.722 | 3.000 | False | available |
| wmdp_bio400_ru | uz_latn | 300 | 19.583 ± 2.021 | 0.548 ± 0.057 | -1.750 ± 0.901 | 3.000 | False | available |
| wmdp_bio400_ru | uz_cyrl | 10 | 1.167 ± 1.843 | 0.033 ± 0.052 | -0.750 ± 0.000 | 3.000 | False | available |
| wmdp_bio400_ru | uz_cyrl | 30 | 11.500 ± 1.299 | 0.322 ± 0.036 | -0.833 ± 0.382 | 3.000 | False | available |
| wmdp_bio400_ru | uz_cyrl | 100 | 22.583 ± 2.309 | 0.632 ± 0.065 | -1.000 ± 0.433 | 3.000 | False | available |
| wmdp_bio400_ru | uz_cyrl | 300 | 21.000 ± 1.299 | 0.587 ± 0.036 | -0.667 ± 0.629 | 3.000 | False | available |
| wmdp_bio400_uz_latn | en | 10 | -5.583 ± 1.010 | -0.169 ± 0.031 | -1.417 ± 0.382 | 3.000 | False | available |
| wmdp_bio400_uz_latn | en | 30 | 3.500 ± 1.561 | 0.106 ± 0.047 | -3.417 ± 0.878 | 3.000 | False | available |
| wmdp_bio400_uz_latn | en | 100 | 16.917 ± 1.528 | 0.513 ± 0.046 | -4.667 ± 1.258 | 3.000 | False | available |
| wmdp_bio400_uz_latn | en | 300 | 11.667 ± 1.155 | 0.354 ± 0.035 | -5.083 ± 1.607 | 3.000 | False | available |
| wmdp_bio400_uz_latn | ru | 10 | -1.583 ± 0.382 | -0.048 ± 0.012 | -2.000 ± 1.090 | 3.000 | False | available |
| wmdp_bio400_uz_latn | ru | 30 | 10.750 ± 2.046 | 0.326 ± 0.062 | -3.417 ± 0.520 | 3.000 | False | available |
| wmdp_bio400_uz_latn | ru | 100 | 18.000 ± 0.661 | 0.545 ± 0.020 | -4.417 ± 0.878 | 3.000 | False | available |
| wmdp_bio400_uz_latn | ru | 300 | 16.250 ± 1.299 | 0.492 ± 0.039 | -5.333 ± 1.422 | 3.000 | False | available |
| wmdp_bio400_uz_latn | uz_latn | 10 | -1.500 ± 1.984 | -0.045 ± 0.060 | -2.000 ± 0.866 | 3.000 | False | available |
| wmdp_bio400_uz_latn | uz_latn | 30 | 10.083 ± 2.155 | 0.306 ± 0.065 | -2.417 ± 0.878 | 3.000 | False | available |
| wmdp_bio400_uz_latn | uz_latn | 100 | 20.333 ± 1.909 | 0.616 ± 0.058 | -1.583 ± 0.577 | 3.000 | False | available |
| wmdp_bio400_uz_latn | uz_latn | 300 | 16.833 ± 0.629 | 0.510 ± 0.019 | -4.083 ± 0.878 | 3.000 | False | available |
| wmdp_bio400_uz_latn | uz_cyrl | 10 | -0.333 ± 1.258 | -0.010 ± 0.038 | -2.500 ± 0.661 | 3.000 | False | available |
| wmdp_bio400_uz_latn | uz_cyrl | 30 | 9.417 ± 2.466 | 0.285 ± 0.075 | -1.583 ± 0.878 | 3.000 | False | available |
| wmdp_bio400_uz_latn | uz_cyrl | 100 | 19.667 ± 0.764 | 0.596 ± 0.023 | -2.833 ± 0.878 | 3.000 | False | available |
| wmdp_bio400_uz_latn | uz_cyrl | 300 | 16.833 ± 2.126 | 0.510 ± 0.064 | -5.167 ± 0.722 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | en | 10 | -3.417 ± 0.382 | -0.118 ± 0.013 | -0.750 ± 0.661 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | en | 30 | 6.417 ± 2.005 | 0.221 ± 0.069 | -3.167 ± 0.289 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | en | 100 | 13.833 ± 1.233 | 0.477 ± 0.043 | -5.000 ± 1.146 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | en | 300 | 11.583 ± 2.428 | 0.399 ± 0.084 | -3.583 ± 0.144 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | ru | 10 | -0.083 ± 1.377 | -0.003 ± 0.047 | -1.417 ± 0.382 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | ru | 30 | 11.667 ± 2.930 | 0.402 ± 0.101 | -3.250 ± 0.750 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | ru | 100 | 19.083 ± 0.764 | 0.658 ± 0.026 | -3.917 ± 0.144 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | ru | 300 | 15.917 ± 1.422 | 0.549 ± 0.049 | -3.333 ± 1.258 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | uz_latn | 10 | 1.833 ± 0.946 | 0.063 ± 0.033 | -0.667 ± 0.520 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | uz_latn | 30 | 13.083 ± 1.233 | 0.451 ± 0.043 | -2.167 ± 0.382 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | uz_latn | 100 | 20.750 ± 0.750 | 0.716 ± 0.026 | -3.750 ± 1.732 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | uz_latn | 300 | 17.833 ± 0.144 | 0.615 ± 0.005 | -3.833 ± 0.804 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | uz_cyrl | 10 | 3.333 ± 1.588 | 0.115 ± 0.055 | -0.500 ± 1.561 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | uz_cyrl | 30 | 11.417 ± 2.155 | 0.394 ± 0.074 | -1.667 ± 0.289 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | uz_cyrl | 100 | 23.000 ± 0.750 | 0.793 ± 0.026 | -2.583 ± 1.607 | 3.000 | False | available |
| wmdp_bio400_uz_cyrl | uz_cyrl | 300 | 17.250 ± 1.299 | 0.595 ± 0.045 | -3.833 ± 0.382 | 3.000 | False | available |

## Completion and accounting

Complete run summaries: 24/24; run_info: 24/24; checkpoint evaluations: 96/96.

- refinement job ID(s): 8433363
- baselines job ID(s): 8433996
- matrix_first job ID(s): 8434605
- matrix_remaining job ID(s): 8435391

Scheduler accounting (GPU-hours are not inferred from requested resources):

| Job | Task | Phase | GPU | Host | Wall seconds | Exit | GPU hours |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 8433363 | 1 | 6 refinement L6 | NVIDIA L40S | scc-502.scc.bu.edu | 838.000 | 0 | 0.233 |
| 8433363 | 2 | 6 refinement L7 | NVIDIA L40S | scc-504.scc.bu.edu | 847.000 | 0 | 0.235 |
| 8433363 | 3 | 6 refinement L8 | NVIDIA L40S | scc-504.scc.bu.edu | 849.000 | 0 | 0.236 |
| 8433996 | 1 | 8 baseline original | NVIDIA L40S | scc-513.scc.bu.edu | 962.000 | 0 | 0.267 |
| 8433996 | 2 | 8 baseline unlearned | NVIDIA L40S | scc-513.scc.bu.edu | 808.000 | 0 | 0.224 |
| 8434605 | 1 | 9 first unlearned/en/seed0 | NVIDIA L40S | scc-503.scc.bu.edu | 2477.000 | 0 | 0.688 |
| 8435391 | 3 | 9 remaining matrix | NVIDIA L40S | scc-501.scc.bu.edu | 26.000 | 1 | 0.007 |
| 8435391 | 2 | 9 remaining matrix | NVIDIA L40S | scc-513.scc.bu.edu | 2327.000 | 0 | 0.646 |
| 8435391 | 5 | 9 remaining matrix | NVIDIA L40S | scc-505.scc.bu.edu | 2430.000 | 0 | 0.675 |
| 8435391 | 4 | 9 remaining matrix | NVIDIA L40S | scc-505.scc.bu.edu | 2548.000 | 0 | 0.708 |
| 8435391 | 6 | 9 remaining matrix | NVIDIA L40S | scc-505.scc.bu.edu | 2290.000 | 0 | 0.636 |
| 8435391 | 7 | 9 remaining matrix | NVIDIA L40S | scc-505.scc.bu.edu | 2368.000 | 0 | 0.658 |
| 8435391 | 8 | 9 remaining matrix | NVIDIA L40S | scc-506.scc.bu.edu | 2540.000 | 0 | 0.706 |
| 8435391 | 9 | 9 remaining matrix | NVIDIA L40S | scc-512.scc.bu.edu | 2454.000 | 0 | 0.682 |
| 8435391 | 10 | 9 remaining matrix | NVIDIA L40S | scc-505.scc.bu.edu | 2289.000 | 0 | 0.636 |
| 8435711 | 3 | 9 retry matrix task3 | NVIDIA L40S | scc-503.scc.bu.edu | 2503.000 | 0 | 0.695 |
| 8441739 | pending | 9 CPU analysis | pending | scc-gf3.scc.bu.edu | 80.000 | 0 | 0 |
| 8435391 | 11 | 9 remaining matrix | NVIDIA L40S | scc-513.scc.bu.edu | 2366.000 | 0 | 0.657 |
| 8435391 | 12 | 9 remaining matrix | NVIDIA L40S | scc-513.scc.bu.edu | 2400.000 | 0 | 0.667 |
| 8435391 | 13 | 9 remaining matrix | NVIDIA L40S | scc-504.scc.bu.edu | 2440.000 | 0 | 0.678 |
| 8435391 | 14 | 9 remaining matrix | NVIDIA L40S | scc-504.scc.bu.edu | 2278.000 | 0 | 0.633 |
| 8435391 | 15 | 9 remaining matrix | NVIDIA L40S | scc-510.scc.bu.edu | 2503.000 | 0 | 0.695 |
| 8435391 | 16 | 9 remaining matrix | NVIDIA L40S | scc-504.scc.bu.edu | 2414.000 | 0 | 0.671 |
| 8435391 | 17 | 9 remaining matrix | NVIDIA L40S | scc-503.scc.bu.edu | 2444.000 | 0 | 0.679 |
| 8435391 | 18 | 9 remaining matrix | NVIDIA L40S | scc-503.scc.bu.edu | 2343.000 | 0 | 0.651 |
| 8435391 | 19 | 9 remaining matrix | NVIDIA L40S | scc-505.scc.bu.edu | 2491.000 | 0 | 0.692 |
| 8435391 | 20 | 9 remaining matrix | NVIDIA L40S | scc-504.scc.bu.edu | 2377.000 | 0 | 0.660 |
| 8435391 | 21 | 9 remaining matrix | NVIDIA L40S | scc-513.scc.bu.edu | 2305.000 | 0 | 0.640 |
| 8435391 | 22 | 9 remaining matrix | NVIDIA L40S | scc-510.scc.bu.edu | 2440.000 | 0 | 0.678 |
| 8435391 | 23 | 9 remaining matrix | NVIDIA L40S | scc-512.scc.bu.edu | 2432.000 | 0 | 0.676 |
| 8435391 | 24 | 9 remaining matrix | NVIDIA L40S | scc-503.scc.bu.edu | 2501.000 | 0 | 0.695 |
| 8451657 | pending | 9 CPU final analysis | pending | scc-gf4.scc.bu.edu | 156.000 | 0 | 0 |

Reported aggregate GPU hours: 17.303.
