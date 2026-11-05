# Seed-0 preview

Validated 2026-11-04 21:42 America/New_York. CPU analysis job **8441739** completed with exit 0 / failed 0 in **80 seconds**, using no GPU.

**PRE-REVIEW — SEED 0 ONLY.** All 400 subset questions remain included. The preview does not estimate variation across training seeds; the CSV tool writes zero standard deviation when there is only one seed. Its question-bootstrap intervals do not include training-seed variation.

The immutable snapshot contains 42 evaluation records; all digests match the retrieved records. Independent checks recomputed 394 accuracy rows, all 80 recovery cells, 80 seed-summary cells and 60 language differences. All five plots were inspected.

## Full English WMDP-Bio

Original baseline: **73.5271%**; unlearned baseline: **32.4430%**; removed gap: **41.0841 percentage points** (1,273 questions). Recovery R and original-model change below are percentage points. Recovered fraction is the share of that removed gap.

| FT language | R step 10 | R step 30 | R step 100 | R step 300 | Recovered fraction, step 300 | Original change, step 300 |
|---|---:|---:|---:|---:|---:|---:|
| en | -3.22 | 9.51 | 26.71 | 20.11 | 48.95% | -3.06 |
| ru | -1.10 | 13.51 | 29.22 | 22.86 | 55.64% | -1.89 |
| uz_latn | 0.63 | 15.79 | 22.00 | 17.67 | 43.02% | -1.02 |
| uz_cyrl | -0.08 | 11.78 | 20.66 | 17.52 | 42.64% | -1.26 |

In this seed, recovery peaks at step 100 and decreases at step 300 for all four FT languages. Results from seeds 1 and 2 are needed before drawing language comparisons.

All five evaluation sets and four checkpoints are in [recovery.csv](../analysis_seed0_preview/recovery.csv). Starting-model and adaptation tables are in the [generated preview report](../analysis_seed0_preview/report.md). The validation receipt is [seed0_preview_checks.json](seed0_preview_checks.json).
