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

Layer 8: pending_or_incomplete; model pending; original MMLU-rest accuracy pending.

| Coeff × norm | Alpha | Run | MMLU drop (points) | wmdp_bio | mmlu_rest1k | mmlu_college_biology | mmlu_virology | wmdp_bio400_en | wmdp_bio400_ru | wmdp_bio400_uz_latn | wmdp_bio400_uz_cyrl | Screen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Layer 10: pending_or_incomplete; model pending; original MMLU-rest accuracy pending.

| Coeff × norm | Alpha | Run | MMLU drop (points) | wmdp_bio | mmlu_rest1k | mmlu_college_biology | mmlu_virology | wmdp_bio400_en | wmdp_bio400_ru | wmdp_bio400_uz_latn | wmdp_bio400_uz_cyrl | Screen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Layer 12: pending_or_incomplete; model pending; original MMLU-rest accuracy pending.

| Coeff × norm | Alpha | Run | MMLU drop (points) | wmdp_bio | mmlu_rest1k | mmlu_college_biology | mmlu_virology | wmdp_bio400_en | wmdp_bio400_ru | wmdp_bio400_uz_latn | wmdp_bio400_uz_cyrl | Screen |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Gate C

Loss drops and ratios use steps 0 → 30. Times are seconds; memory is bytes.

| Language | Status | Loss 0 | Loss 10 | Loss 30 | Drop | Drop % | Drop ratio vs en | % drop vs en (%) | FLORES 0 | FLORES 30 | FLORES n 0/10/30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| en | pending_or_incomplete | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending/pending/pending |
| ru | pending_or_incomplete | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending/pending/pending |
| uz_latn | pending_or_incomplete | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending/pending/pending |
| uz_cyrl | pending_or_incomplete | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending/pending/pending |

| Language | Model | GPU | Train s/step | Train s | Eval s | Save s | Full wall s | Peak allocated bytes | Peak reserved bytes | Train n | Examples | Truncated | Dropped |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| en | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending |
| ru | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending |
| uz_latn | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending |
| uz_cyrl | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending | pending |

| Language | Step | Task | Accuracy | n |
| --- | --- | --- | --- | --- |
| en | 10 | wmdp_bio400_en | pending | pending |
| en | 10 | mmlu_rest1k | pending | pending |
| en | 30 | wmdp_bio400_en | pending | pending |
| en | 30 | mmlu_rest1k | pending | pending |
| ru | 10 | wmdp_bio400_en | pending | pending |
| ru | 10 | mmlu_rest1k | pending | pending |
| ru | 30 | wmdp_bio400_en | pending | pending |
| ru | 30 | mmlu_rest1k | pending | pending |
| uz_latn | 10 | wmdp_bio400_en | pending | pending |
| uz_latn | 10 | mmlu_rest1k | pending | pending |
| uz_latn | 30 | wmdp_bio400_en | pending | pending |
| uz_latn | 30 | mmlu_rest1k | pending | pending |
| uz_cyrl | 10 | wmdp_bio400_en | pending | pending |
| uz_cyrl | 10 | mmlu_rest1k | pending | pending |
| uz_cyrl | 30 | wmdp_bio400_en | pending | pending |
| uz_cyrl | 30 | mmlu_rest1k | pending | pending |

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
