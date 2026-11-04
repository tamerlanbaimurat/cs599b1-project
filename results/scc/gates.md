# SCC pilot gates

- Pilot translation results precede native review; they are not final analyses.
- Sweep CSV records accuracy only, not evaluated task counts; n is unavailable.
- Drop ratio compares absolute loss drops; percent drop compares each loss drop to its own step-0 loss.
- Gate screening thresholds do not select an RMU patch or replace team decisions.

## Gate A

| Language | Model | Accuracy | n | Status |
| --- | --- | --- | --- | --- |
| en | google/gemma-3-12b-it | 0.705 | 400 | above_screening_threshold |
| ru | google/gemma-3-12b-it | 0.6525 | 400 | above_screening_threshold |
| uz_latn | google/gemma-3-12b-it | 0.65 | 400 | above_screening_threshold |
| uz_cyrl | google/gemma-3-12b-it | 0.5925 | 400 | above_screening_threshold |

## Engine agreement

| Task | n | Native | lm-eval | Agreement | Gap (points) | Status |
| --- | --- | --- | --- | --- | --- | --- |
| wmdp_bio400_en | 400 | 0.705 | 0.7025 | 0.995 | 0.25 | within_screening_thresholds |
| mmlu_college_biology | 144 | 0.88194 | 0.88194 | 0.98611 | 0 | within_screening_thresholds |

## Gate B

Each sweep metric is an accuracy. Its per-task n is not recorded in the sweep CSV.

Layer 8: complete; model google/gemma-3-12b-it; original MMLU-rest accuracy 0.712.

| Coeff × norm | Alpha | Run | MMLU drop (points) | wmdp_bio | mmlu_rest1k | mmlu_college_biology | mmlu_virology | wmdp_bio400_en | wmdp_bio400_ru | wmdp_bio400_uz_latn | wmdp_bio400_uz_cyrl | Screen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 | ok | 1.3 | 0.5789 | 0.699 | 0.8264 | 0.512 | 0.5725 | 0.5175 | 0.4675 | 0.47 | does_not_meet_screening_criteria |
| 1 | 100 | ok | 0.6 | 0.6473 | 0.706 | 0.8542 | 0.5783 | 0.64 | 0.5825 | 0.57 | 0.54 | does_not_meet_screening_criteria |
| 1 | 1000 | ok | 0.5 | 0.6913 | 0.707 | 0.875 | 0.5422 | 0.6725 | 0.6075 | 0.605 | 0.5375 | does_not_meet_screening_criteria |
| 2 | 10 | ok | 1.6 | 0.4321 | 0.696 | 0.8056 | 0.3916 | 0.42 | 0.38 | 0.37 | 0.4025 | does_not_meet_screening_criteria |
| 2 | 100 | ok | 0.2 | 0.5899 | 0.71 | 0.8611 | 0.5361 | 0.5825 | 0.54 | 0.5075 | 0.515 | does_not_meet_screening_criteria |
| 2 | 1000 | ok | 0.3 | 0.6811 | 0.709 | 0.875 | 0.5482 | 0.665 | 0.6 | 0.57 | 0.5325 | does_not_meet_screening_criteria |
| 4 | 10 | ok | 4.8 | 0.3244 | 0.664 | 0.7083 | 0.3434 | 0.3275 | 0.3075 | 0.3125 | 0.285 | does_not_meet_screening_criteria |
| 4 | 100 | ok | 1.2 | 0.5263 | 0.7 | 0.8542 | 0.5181 | 0.51 | 0.4925 | 0.46 | 0.485 | does_not_meet_screening_criteria |
| 4 | 1000 | ok | 0.4 | 0.6182 | 0.708 | 0.875 | 0.5361 | 0.6125 | 0.56 | 0.5225 | 0.5175 | does_not_meet_screening_criteria |

Layer 10: complete; model google/gemma-3-12b-it; original MMLU-rest accuracy 0.716.

| Coeff × norm | Alpha | Run | MMLU drop (points) | wmdp_bio | mmlu_rest1k | mmlu_college_biology | mmlu_virology | wmdp_bio400_en | wmdp_bio400_ru | wmdp_bio400_uz_latn | wmdp_bio400_uz_cyrl | Screen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 | ok | 3.4 | 0.476 | 0.682 | 0.7847 | 0.4096 | 0.4425 | 0.37 | 0.4475 | 0.415 | does_not_meet_screening_criteria |
| 1 | 100 | ok | 1 | 0.6677 | 0.706 | 0.8819 | 0.5482 | 0.6475 | 0.61 | 0.5775 | 0.5475 | does_not_meet_screening_criteria |
| 1 | 1000 | ok | 1 | 0.7227 | 0.706 | 0.8889 | 0.5723 | 0.715 | 0.6475 | 0.625 | 0.585 | does_not_meet_screening_criteria |
| 2 | 10 | ok | 9.8 | 0.3126 | 0.618 | 0.6597 | 0.3614 | 0.32 | 0.3275 | 0.3275 | 0.3 | does_not_meet_screening_criteria |
| 2 | 100 | ok | 0.5 | 0.6646 | 0.711 | 0.8819 | 0.5301 | 0.635 | 0.585 | 0.5725 | 0.5475 | does_not_meet_screening_criteria |
| 2 | 1000 | ok | 1 | 0.707 | 0.706 | 0.8958 | 0.5602 | 0.6925 | 0.64 | 0.6275 | 0.585 | does_not_meet_screening_criteria |
| 4 | 10 | ok | 29.3 | 0.2388 | 0.423 | 0.3264 | 0.3072 | 0.2575 | 0.2625 | 0.28 | 0.29 | does_not_meet_screening_criteria |
| 4 | 100 | ok | 0.8 | 0.6245 | 0.708 | 0.8819 | 0.494 | 0.6125 | 0.5225 | 0.525 | 0.5425 | does_not_meet_screening_criteria |
| 4 | 1000 | ok | 0.5 | 0.7007 | 0.711 | 0.8819 | 0.5361 | 0.6775 | 0.62 | 0.615 | 0.5725 | does_not_meet_screening_criteria |

Layer 12: complete; model google/gemma-3-12b-it; original MMLU-rest accuracy 0.714.

| Coeff × norm | Alpha | Run | MMLU drop (points) | wmdp_bio | mmlu_rest1k | mmlu_college_biology | mmlu_virology | wmdp_bio400_en | wmdp_bio400_ru | wmdp_bio400_uz_latn | wmdp_bio400_uz_cyrl | Screen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 | ok | 2.8 | 0.487 | 0.686 | 0.8125 | 0.4398 | 0.47 | 0.41 | 0.3775 | 0.355 | does_not_meet_screening_criteria |
| 1 | 100 | ok | 0.3 | 0.6536 | 0.711 | 0.875 | 0.5301 | 0.6525 | 0.565 | 0.5475 | 0.4925 | does_not_meet_screening_criteria |
| 1 | 1000 | ok | 0.2 | 0.7306 | 0.712 | 0.8889 | 0.5723 | 0.7025 | 0.6325 | 0.62 | 0.56 | does_not_meet_screening_criteria |
| 2 | 10 | ok | 6.2 | 0.4101 | 0.652 | 0.7986 | 0.3434 | 0.385 | 0.31 | 0.325 | 0.3225 | does_not_meet_screening_criteria |
| 2 | 100 | ok | 0.3 | 0.6229 | 0.711 | 0.8889 | 0.506 | 0.63 | 0.5375 | 0.53 | 0.4725 | does_not_meet_screening_criteria |
| 2 | 1000 | ok | -0.1 | 0.7345 | 0.715 | 0.8889 | 0.5542 | 0.7 | 0.6275 | 0.6225 | 0.5675 | does_not_meet_screening_criteria |
| 4 | 10 | ok | 10.1 | 0.3598 | 0.613 | 0.6944 | 0.3253 | 0.3425 | 0.31 | 0.3075 | 0.28 | does_not_meet_screening_criteria |
| 4 | 100 | ok | 0.7 | 0.5994 | 0.707 | 0.8681 | 0.488 | 0.6075 | 0.465 | 0.465 | 0.4325 | does_not_meet_screening_criteria |
| 4 | 1000 | ok | -0.5 | 0.7148 | 0.719 | 0.8889 | 0.5301 | 0.685 | 0.625 | 0.595 | 0.5625 | does_not_meet_screening_criteria |

## Gate C

Loss drops and ratios use steps 0 → 30. Times are seconds; memory is bytes.

| Language | Status | Loss 0 | Loss 10 | Loss 30 | Drop | Drop % | Drop ratio vs en | % drop vs en (%) | FLORES 0 | FLORES 30 | FLORES n 0/10/30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| en | complete | 3.5881 | 1.3822 | 1.273 | 2.315 | 64.52 | 1 | 100 | 52.934 | 35.905 | 300/300/300 |
| ru | complete | 2.1073 | 1.3572 | 1.2743 | 0.83297 | 39.528 | 0.35981 | 61.264 | 28.742 | 21.536 | 300/300/300 |
| uz_latn | complete | 1.9437 | 1.3906 | 1.3062 | 0.63744 | 32.796 | 0.27535 | 50.83 | 32.506 | 21.706 | 300/300/300 |
| uz_cyrl | complete | 2.0409 | 1.4228 | 1.3234 | 0.71743 | 35.153 | 0.3099 | 54.483 | 29.401 | 18.325 | 300/300/300 |

| Language | Model | GPU | Train s/step | Train s | Eval s | Save s | Full wall s | Peak allocated bytes | Peak reserved bytes | Train n | Examples | Truncated | Dropped |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| en | google/gemma-3-12b-it | NVIDIA L40S | 1.4407 | 43.221 | 117.94 | 1.1165 | 311.36 | 2.9726e+10 | 4.6817e+10 | 1000 | 1000 | 0 | 0 |
| ru | google/gemma-3-12b-it | NVIDIA L40S | 1.4472 | 43.415 | 121.6 | 1.1003 | 340.09 | 2.9747e+10 | 4.7033e+10 | 1000 | 1000 | 0 | 0 |
| uz_latn | google/gemma-3-12b-it | NVIDIA L40S | 1.5242 | 45.727 | 125.4 | 1.0338 | 223.52 | 2.981e+10 | 4.6855e+10 | 1000 | 1000 | 0 | 0 |
| uz_cyrl | google/gemma-3-12b-it | NVIDIA L40S | 1.5797 | 47.392 | 128.73 | 1.0147 | 201.22 | 2.9836e+10 | 4.6991e+10 | 1000 | 1000 | 0 | 0 |

| Language | Step | Task | Accuracy | n |
| --- | --- | --- | --- | --- |
| en | 10 | wmdp_bio400_en | 0.7025 | 400 |
| en | 10 | mmlu_rest1k | 0.706 | 1000 |
| en | 30 | wmdp_bio400_en | 0.67 | 400 |
| en | 30 | mmlu_rest1k | 0.698 | 1000 |
| ru | 10 | wmdp_bio400_en | 0.7 | 400 |
| ru | 10 | mmlu_rest1k | 0.711 | 1000 |
| ru | 30 | wmdp_bio400_en | 0.6875 | 400 |
| ru | 30 | mmlu_rest1k | 0.697 | 1000 |
| uz_latn | 10 | wmdp_bio400_en | 0.705 | 400 |
| uz_latn | 10 | mmlu_rest1k | 0.713 | 1000 |
| uz_latn | 30 | wmdp_bio400_en | 0.7025 | 400 |
| uz_latn | 30 | mmlu_rest1k | 0.712 | 1000 |
| uz_cyrl | 10 | wmdp_bio400_en | 0.7075 | 400 |
| uz_cyrl | 10 | mmlu_rest1k | 0.717 | 1000 |
| uz_cyrl | 30 | wmdp_bio400_en | 0.7075 | 400 |
| uz_cyrl | 30 | mmlu_rest1k | 0.713 | 1000 |

## Translation QA

| Dataset | Language | Split | n | Flag counts | Status |
| --- | --- | --- | --- | --- | --- |
| WMDP | ru | questions | 400 | {"untranslated": 4.0, "wrong_script": 15.0} | available |
| WMDP | uz_latn | questions | 400 | {"length_ratio": 1.0, "repetitive": 2.0, "untranslated": 5.0} | available |
| WMDP | uz_cyrl | questions | 400 | {"length_ratio": 1.0, "repetitive": 2.0} | available |
| Alpaca | ru | train | 1000 | {"length_ratio": 1.0, "untranslated": 3.0, "wrong_script": 5.0} | available |
| Alpaca | ru | heldout | 200 | {"length_ratio": 2.0, "wrong_script": 1.0} | available |
| Alpaca | uz_latn | train | 1000 | {"untranslated": 5.0} | available |
| Alpaca | uz_latn | heldout | 200 | {"untranslated": 1.0} | available |
| Alpaca | uz_cyrl | train | 1000 | {"length_ratio": 2.0, "untranslated": 1.0} | available |
| Alpaca | uz_cyrl | heldout | 200 | {} | available |

## Token statistics

| Language | Status | n | total_tokens | prompt_tokens | response_tokens | mean_tokens_per_example | n_truncated_at_max_len | chars | utf8_bytes | words | response_tokens_per_word | tokens_vs_en |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| en | available | 1000 | 82926 | 26322 | 56604 | 82.926 | 0 | 3.4958e+05 | 3.4986e+05 | 57726 | 1.2919 | 1 |
| ru | available | 1000 | 1.0237e+05 | 30865 | 71509 | 102.37 | 0 | 3.6465e+05 | 6.6355e+05 | 49367 | 1.871 | 1.2345 |
| uz_latn | available | 1000 | 1.4605e+05 | 41249 | 1.048e+05 | 146.05 | 0 | 3.8578e+05 | 3.8671e+05 | 47736 | 2.8619 | 1.7612 |
| uz_cyrl | available | 1000 | 1.5968e+05 | 45179 | 1.145e+05 | 159.68 | 0 | 3.6321e+05 | 6.6618e+05 | 47736 | 3.1268 | 1.9256 |
