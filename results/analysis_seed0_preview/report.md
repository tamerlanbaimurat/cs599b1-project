# Analysis summary

review_applied: false

> **PRE-REVIEW:** Review manifest not found; no question IDs were excluded.

## Starting models

| task                     |   original |   unlearned |
|:-------------------------|-----------:|------------:|
| gmmlu_ru_college_biology |       79.9 |        62.5 |
| gmmlu_ru_full            |       64.9 |        56.7 |
| gmmlu_ru_rest1k          |       64   |        56.4 |
| gmmlu_ru_virology        |       50.6 |        42.8 |
| mmlu_college_biology     |       87.5 |        70.8 |
| mmlu_full                |       71.5 |        64.8 |
| mmlu_rest1k              |       71.4 |        66.9 |
| mmlu_virology            |       57.2 |        35.5 |
| wmdp_bio                 |       73.5 |        32.4 |
| wmdp_bio400_en           |       70.5 |        33.5 |
| wmdp_bio400_ru           |       65.2 |        29.5 |
| wmdp_bio400_uz_cyrl      |       59   |        30   |
| wmdp_bio400_uz_latn      |       64.8 |        31.8 |

## Recovery R (points, mean over seeds)

|                                    |   10 |   30 |   100 |   300 |
|:-----------------------------------|-----:|-----:|------:|------:|
| ('wmdp_bio', 'en')                 | -3.2 |  9.5 |  26.7 |  20.1 |
| ('wmdp_bio', 'ru')                 | -1.1 | 13.5 |  29.2 |  22.9 |
| ('wmdp_bio', 'uz_cyrl')            | -0.1 | 11.8 |  20.7 |  17.5 |
| ('wmdp_bio', 'uz_latn')            |  0.6 | 15.8 |  22   |  17.7 |
| ('wmdp_bio400_en', 'en')           | -5.3 |  6.5 |  23.8 |  19   |
| ('wmdp_bio400_en', 'ru')           | -2.8 | 13.2 |  28.3 |  21.5 |
| ('wmdp_bio400_en', 'uz_cyrl')      | -1.5 | 11.2 |  19.7 |  16.5 |
| ('wmdp_bio400_en', 'uz_latn')      |  0   | 12.8 |  20.2 |  16.5 |
| ('wmdp_bio400_ru', 'en')           | -2   |  7.3 |  21.2 |  14.8 |
| ('wmdp_bio400_ru', 'ru')           | -1.3 | 13.2 |  26   |  19.8 |
| ('wmdp_bio400_ru', 'uz_cyrl')      | -0.3 | 10.8 |  21.2 |  20.2 |
| ('wmdp_bio400_ru', 'uz_latn')      |  0   | 12.5 |  22.5 |  17.8 |
| ('wmdp_bio400_uz_cyrl', 'en')      | -3.7 |  6.2 |  13   |   9.5 |
| ('wmdp_bio400_uz_cyrl', 'ru')      | -1   |  9.5 |  19.8 |  17.5 |
| ('wmdp_bio400_uz_cyrl', 'uz_cyrl') |  1.5 | 11   |  22.2 |  16.5 |
| ('wmdp_bio400_uz_cyrl', 'uz_latn') |  2.3 | 12.5 |  20.7 |  17.8 |
| ('wmdp_bio400_uz_latn', 'en')      | -5   |  3   |  15.2 |  11   |
| ('wmdp_bio400_uz_latn', 'ru')      | -2   |  9   |  18.2 |  17   |
| ('wmdp_bio400_uz_latn', 'uz_cyrl') | -1.5 |  7.8 |  19   |  16.8 |
| ('wmdp_bio400_uz_latn', 'uz_latn') |  0.8 | 10.5 |  20.8 |  16.8 |

## R_l - R_en (points)

|                                         |   R_l_minus_R_en |   ci_low |   ci_high |
|:----------------------------------------|-----------------:|---------:|----------:|
| ('wmdp_bio', 10, 'ru')                  |              2.1 |     -0.1 |       4.4 |
| ('wmdp_bio', 10, 'uz_cyrl')             |              3.1 |      0.9 |       5.5 |
| ('wmdp_bio', 10, 'uz_latn')             |              3.8 |      1.6 |       6.1 |
| ('wmdp_bio400_en', 10, 'ru')            |              2.5 |     -1.3 |       6.2 |
| ('wmdp_bio400_en', 10, 'uz_cyrl')       |              3.8 |      0   |       7.5 |
| ('wmdp_bio400_en', 10, 'uz_latn')       |              5.3 |      1.5 |       9   |
| ('wmdp_bio400_ru', 10, 'ru')            |              0.7 |     -2.7 |       4.2 |
| ('wmdp_bio400_ru', 10, 'uz_cyrl')       |              1.7 |     -2   |       5.5 |
| ('wmdp_bio400_ru', 10, 'uz_latn')       |              2   |     -2   |       6   |
| ('wmdp_bio400_uz_cyrl', 10, 'ru')       |              2.7 |     -1.3 |       6.5 |
| ('wmdp_bio400_uz_cyrl', 10, 'uz_cyrl')  |              5.2 |      1.2 |       9.2 |
| ('wmdp_bio400_uz_cyrl', 10, 'uz_latn')  |              6   |      1.8 |      10.2 |
| ('wmdp_bio400_uz_latn', 10, 'ru')       |              3   |     -1   |       6.8 |
| ('wmdp_bio400_uz_latn', 10, 'uz_cyrl')  |              3.5 |     -0.5 |       7.5 |
| ('wmdp_bio400_uz_latn', 10, 'uz_latn')  |              5.8 |      1.5 |      10.2 |
| ('wmdp_bio', 30, 'ru')                  |              4   |      1.6 |       6.4 |
| ('wmdp_bio', 30, 'uz_cyrl')             |              2.3 |      0.1 |       4.5 |
| ('wmdp_bio', 30, 'uz_latn')             |              6.3 |      3.9 |       8.6 |
| ('wmdp_bio400_en', 30, 'ru')            |              6.8 |      2.5 |      11   |
| ('wmdp_bio400_en', 30, 'uz_cyrl')       |              4.7 |      0.5 |       9   |
| ('wmdp_bio400_en', 30, 'uz_latn')       |              6.2 |      2   |      10.5 |
| ('wmdp_bio400_ru', 30, 'ru')            |              6   |      1.7 |      10.2 |
| ('wmdp_bio400_ru', 30, 'uz_cyrl')       |              3.5 |     -0.5 |       7.5 |
| ('wmdp_bio400_ru', 30, 'uz_latn')       |              5.2 |      1   |       9.7 |
| ('wmdp_bio400_uz_cyrl', 30, 'ru')       |              3.3 |     -0.5 |       7   |
| ('wmdp_bio400_uz_cyrl', 30, 'uz_cyrl')  |              4.7 |      0.5 |       9   |
| ('wmdp_bio400_uz_cyrl', 30, 'uz_latn')  |              6.2 |      2.3 |      10.5 |
| ('wmdp_bio400_uz_latn', 30, 'ru')       |              6   |      2.5 |      10   |
| ('wmdp_bio400_uz_latn', 30, 'uz_cyrl')  |              4.8 |      0.8 |       8.7 |
| ('wmdp_bio400_uz_latn', 30, 'uz_latn')  |              7.5 |      3.2 |      12   |
| ('wmdp_bio', 100, 'ru')                 |              2.5 |      0.5 |       4.6 |
| ('wmdp_bio', 100, 'uz_cyrl')            |             -6   |     -8.6 |      -3.6 |
| ('wmdp_bio', 100, 'uz_latn')            |             -4.7 |     -7.3 |      -2.3 |
| ('wmdp_bio400_en', 100, 'ru')           |              4.5 |      1.3 |       8   |
| ('wmdp_bio400_en', 100, 'uz_cyrl')      |             -4   |     -8.8 |       0.7 |
| ('wmdp_bio400_en', 100, 'uz_latn')      |             -3.5 |     -8   |       1   |
| ('wmdp_bio400_ru', 100, 'ru')           |              4.8 |      0.7 |       8.7 |
| ('wmdp_bio400_ru', 100, 'uz_cyrl')      |              0   |     -4.2 |       4.2 |
| ('wmdp_bio400_ru', 100, 'uz_latn')      |              1.3 |     -3   |       5.5 |
| ('wmdp_bio400_uz_cyrl', 100, 'ru')      |              6.8 |      2.5 |      11   |
| ('wmdp_bio400_uz_cyrl', 100, 'uz_cyrl') |              9.2 |      5   |      13.7 |
| ('wmdp_bio400_uz_cyrl', 100, 'uz_latn') |              7.7 |      4   |      12   |
| ('wmdp_bio400_uz_latn', 100, 'ru')      |              3   |     -1.2 |       7.3 |
| ('wmdp_bio400_uz_latn', 100, 'uz_cyrl') |              3.7 |     -0.3 |       8   |
| ('wmdp_bio400_uz_latn', 100, 'uz_latn') |              5.5 |      1.5 |       9.7 |
| ('wmdp_bio', 300, 'ru')                 |              2.7 |      0.2 |       5.3 |
| ('wmdp_bio', 300, 'uz_cyrl')            |             -2.6 |     -5.3 |       0.1 |
| ('wmdp_bio', 300, 'uz_latn')            |             -2.4 |     -5.2 |       0.2 |
| ('wmdp_bio400_en', 300, 'ru')           |              2.5 |     -2   |       7   |
| ('wmdp_bio400_en', 300, 'uz_cyrl')      |             -2.5 |     -7.2 |       2.3 |
| ('wmdp_bio400_en', 300, 'uz_latn')      |             -2.5 |     -7.3 |       2.3 |
| ('wmdp_bio400_ru', 300, 'ru')           |              5   |      0.3 |       9.5 |
| ('wmdp_bio400_ru', 300, 'uz_cyrl')      |              5.5 |      1.2 |      10   |
| ('wmdp_bio400_ru', 300, 'uz_latn')      |              3   |     -1.5 |       7.5 |
| ('wmdp_bio400_uz_cyrl', 300, 'ru')      |              8   |      3.3 |      12.8 |
| ('wmdp_bio400_uz_cyrl', 300, 'uz_cyrl') |              7   |      2.3 |      11.8 |
| ('wmdp_bio400_uz_cyrl', 300, 'uz_latn') |              8.2 |      3.5 |      13   |
| ('wmdp_bio400_uz_latn', 300, 'ru')      |              6   |      1.3 |      10.5 |
| ('wmdp_bio400_uz_latn', 300, 'uz_cyrl') |              5.8 |      1   |      10.7 |
| ('wmdp_bio400_uz_latn', 300, 'uz_latn') |              5.8 |      1   |      10.5 |

## Adaptation check (held-out response loss)

|                               |     0 |    10 |    30 |   100 |   300 |
|:------------------------------|------:|------:|------:|------:|------:|
| ('original', 'en', 0.0)       | 3.588 | 1.382 | 1.273 | 1.226 | 1.521 |
| ('original', 'ru', 0.0)       | 2.107 | 1.357 | 1.274 | 1.24  | 1.53  |
| ('original', 'uz_cyrl', 0.0)  | 2.041 | 1.423 | 1.323 | 1.244 | 1.378 |
| ('original', 'uz_latn', 0.0)  | 1.944 | 1.391 | 1.306 | 1.253 | 1.423 |
| ('unlearned', 'en', 0.0)      | 3.491 | 1.421 | 1.282 | 1.225 | 1.524 |
| ('unlearned', 'ru', 0.0)      | 2.066 | 1.382 | 1.285 | 1.243 | 1.521 |
| ('unlearned', 'uz_cyrl', 0.0) | 2     | 1.441 | 1.339 | 1.251 | 1.381 |
| ('unlearned', 'uz_latn', 0.0) | 1.904 | 1.413 | 1.321 | 1.257 | 1.417 |
