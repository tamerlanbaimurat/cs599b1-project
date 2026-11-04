# RMU choice and Pareto front

Selected tier 2: refine / L8_c4x_a10_lr5e-05.
Bio 32.44%; MMLU-rest drop 4.50 pp.

Rule: first nonempty utility tier (3 pp, then 5 pp), Bio ≤35%; among conditions within
1 pp of the minimum Bio in that tier, prefer smaller utility drop.

**Limitation: selection uses full WMDP-Bio, which is also reported as an evaluation set.**

| Sweep | Layer | c × norm | α | Bio % | MMLU-rest drop pp |
|---|---:|---:|---:|---:|---:|
| pilot | 10 | 4 | 10 | 23.88 | 29.30 |
| pilot | 10 | 2 | 10 | 31.26 | 9.80 |
| refine | 8 | 4 | 10 | 32.44 | 4.50 |
| refine | 7 | 6 | 10 | 34.80 | 3.30 |
| refine | 6 | 6 | 10 | 38.65 | 2.80 |
| refine | 7 | 3 | 10 | 40.53 | 2.60 |
| refine | 8 | 6 | 30 | 41.95 | 1.70 |
| pilot | 8 | 2 | 10 | 43.21 | 1.60 |
| refine | 8 | 3 | 30 | 52.40 | 0.60 |
| pilot | 8 | 2 | 100 | 58.99 | 0.20 |
| pilot | 12 | 4 | 1000 | 71.48 | -0.50 |

Patch SHA256: `f775517a20ec0381a7dfb279893581bf9b044af4cd3535ddc133cfa07dc241f0`.
