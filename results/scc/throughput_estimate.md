# Estimated 300-step pilot throughput

These are estimates, not measured full-suite run times.

- Native scorer uses a 4096-token budget and maximum batch 32; padded input tokens include the multi-token slow path.
- MC time uses summed observed smoke-task seconds divided by summed padded input tokens at steps 10 and 30.
- Training time is 300 times the observed seconds per step; 4 mean adapter saves are added.
- Non-MC planning allowance is 5 mean pilot non-MC checkpoint seconds scaled by full FLORES n / pilot FLORES n (default 1012/300).
- Setup equals full Gate C CLI wall time minus its training-loop wall time, plus 60 seconds planning allowance.
- Scaling also increases fixed held-out and other work, so it is a conservative planning allowance, not a measured bound or confidence interval.
- MC rate sensitivity uses the min/max of four smoke-task rates; it is not a confidence interval and excludes distribution shift, longer sequences, hardware contention, and other variability.
- Estimates are for the measured GPU and model, with the same training configuration; final-suite throughput has not been measured.

## Workload

Intermediate: 5493 items, 701627 padded input tokens.
Final: 33577 items, 4361808 padded input tokens.
Planned total: 6466689 padded input tokens (3 intermediate + 1 final).

| Task | n | Prompt tokens | Padded input tokens | Multi-token items |
| --- | --- | --- | --- | --- |
| wmdp_bio | 1273 | 129624 | 132651 | 0 |
| wmdp_bio400_en | 400 | 40918 | 43746 | 0 |
| wmdp_bio400_ru | 400 | 53943 | 57586 | 0 |
| wmdp_bio400_uz_latn | 400 | 66431 | 69947 | 0 |
| wmdp_bio400_uz_cyrl | 400 | 74712 | 79122 | 0 |
| mmlu_rest1k | 1000 | 119221 | 123169 | 0 |
| mmlu_college_biology | 144 | 12732 | 14681 | 0 |
| mmlu_virology | 166 | 11773 | 14306 | 0 |
| gmmlu_ru_rest1k | 1000 | 129460 | 133948 | 0 |
| gmmlu_ru_college_biology | 144 | 14484 | 16955 | 0 |
| gmmlu_ru_virology | 166 | 12544 | 15516 | 0 |
| mmlu_full | 14042 | 1741024 | 1746059 | 0 |
| gmmlu_ru_full | 14042 | 1908506 | 1914122 | 0 |

## Per-language estimate

The unscaled total is a sensitivity comparison using only 300 FLORES sentences, not the full-run estimate.

| Language | Model | GPU | Status | Training s | MC s | Pilot non-MC s | Scaled non-MC allowance s | Saves s | Setup s | Allowance s | Total h | Unscaled sensitivity h | MC-rate sensitivity h | Peak allocated bytes | Peak reserved bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| en | google/gemma-3-12b-it | NVIDIA L40S | estimated | 432.211 | 1772.701 | 44.043 | 148.572 | 2.233 | 149.051 | 60.000 | 0.712 | 0.683 | 0.710–0.717 | 29725981696.000 | 46816821248.000 |
| ru | google/gemma-3-12b-it | NVIDIA L40S | estimated | 434.149 | 1747.854 | 52.284 | 176.372 | 2.201 | 173.942 | 60.000 | 0.721 | 0.686 | 0.719–0.725 | 29746610176.000 | 47032827904.000 |
| uz_latn | google/gemma-3-12b-it | NVIDIA L40S | estimated | 457.270 | 1737.989 | 59.474 | 200.624 | 2.068 | 51.320 | 60.000 | 0.697 | 0.658 | 0.689–0.700 | 29810168832.000 | 46854569984.000 |
| uz_cyrl | google/gemma-3-12b-it | NVIDIA L40S | estimated | 473.922 | 1727.137 | 65.944 | 222.450 | 2.029 | 24.024 | 60.000 | 0.697 | 0.654 | 0.691–0.699 | 29835627520.000 | 46990884864.000 |
