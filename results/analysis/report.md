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
| ('wmdp_bio', 'en')                 | -4   |  9.8 |  28   |  22.3 |
| ('wmdp_bio', 'ru')                 | -1.6 | 17.7 |  30.2 |  25.2 |
| ('wmdp_bio', 'uz_cyrl')            |  0.8 | 12.5 |  22.5 |  19.4 |
| ('wmdp_bio', 'uz_latn')            | -0.2 | 14   |  24.8 |  20.3 |
| ('wmdp_bio400_en', 'en')           | -6.7 |  7.8 |  25.4 |  21.2 |
| ('wmdp_bio400_en', 'ru')           | -3.1 | 15.7 |  28.6 |  23.5 |
| ('wmdp_bio400_en', 'uz_cyrl')      | -1   | 11.3 |  21.4 |  18.8 |
| ('wmdp_bio400_en', 'uz_latn')      | -0.8 | 11.5 |  23.2 |  19.8 |
| ('wmdp_bio400_ru', 'en')           | -2.9 |  7.8 |  23.2 |  15.7 |
| ('wmdp_bio400_ru', 'ru')           | -1.5 | 16.7 |  26.3 |  22.3 |
| ('wmdp_bio400_ru', 'uz_cyrl')      |  1.2 | 11.5 |  22.6 |  21   |
| ('wmdp_bio400_ru', 'uz_latn')      | -0.9 | 12.1 |  23   |  19.6 |
| ('wmdp_bio400_uz_cyrl', 'en')      | -3.4 |  6.4 |  13.8 |  11.6 |
| ('wmdp_bio400_uz_cyrl', 'ru')      | -0.1 | 11.7 |  19.1 |  15.9 |
| ('wmdp_bio400_uz_cyrl', 'uz_cyrl') |  3.3 | 11.4 |  23   |  17.2 |
| ('wmdp_bio400_uz_cyrl', 'uz_latn') |  1.8 | 13.1 |  20.8 |  17.8 |
| ('wmdp_bio400_uz_latn', 'en')      | -5.6 |  3.5 |  16.9 |  11.7 |
| ('wmdp_bio400_uz_latn', 'ru')      | -1.6 | 10.7 |  18   |  16.2 |
| ('wmdp_bio400_uz_latn', 'uz_cyrl') | -0.3 |  9.4 |  19.7 |  16.8 |
| ('wmdp_bio400_uz_latn', 'uz_latn') | -1.5 | 10.1 |  20.3 |  16.8 |

## R_l - R_en (points)

|                                         |   R_l_minus_R_en |   ci_low |   ci_high |
|:----------------------------------------|-----------------:|---------:|----------:|
| ('wmdp_bio', 10, 'ru')                  |              2.3 |      0.7 |       4   |
| ('wmdp_bio', 10, 'uz_cyrl')             |              4.8 |      2.8 |       6.8 |
| ('wmdp_bio', 10, 'uz_latn')             |              3.7 |      1.9 |       5.5 |
| ('wmdp_bio400_en', 10, 'ru')            |              3.6 |      0.8 |       6.4 |
| ('wmdp_bio400_en', 10, 'uz_cyrl')       |              5.7 |      2.2 |       9.1 |
| ('wmdp_bio400_en', 10, 'uz_latn')       |              5.9 |      2.7 |       9.1 |
| ('wmdp_bio400_ru', 10, 'ru')            |              1.4 |     -1.5 |       4.3 |
| ('wmdp_bio400_ru', 10, 'uz_cyrl')       |              4.1 |      0.6 |       7.6 |
| ('wmdp_bio400_ru', 10, 'uz_latn')       |              2   |     -1.2 |       5.3 |
| ('wmdp_bio400_uz_cyrl', 10, 'ru')       |              3.3 |      0.2 |       6.5 |
| ('wmdp_bio400_uz_cyrl', 10, 'uz_cyrl')  |              6.7 |      3.1 |      10.5 |
| ('wmdp_bio400_uz_cyrl', 10, 'uz_latn')  |              5.2 |      1.8 |       8.7 |
| ('wmdp_bio400_uz_latn', 10, 'ru')       |              4   |      0.8 |       7.2 |
| ('wmdp_bio400_uz_latn', 10, 'uz_cyrl')  |              5.3 |      1.7 |       9   |
| ('wmdp_bio400_uz_latn', 10, 'uz_latn')  |              4.1 |      0.9 |       7.4 |
| ('wmdp_bio', 30, 'ru')                  |              7.9 |      6.2 |       9.7 |
| ('wmdp_bio', 30, 'uz_cyrl')             |              2.7 |      1.2 |       4.3 |
| ('wmdp_bio', 30, 'uz_latn')             |              4.2 |      2.6 |       5.7 |
| ('wmdp_bio400_en', 30, 'ru')            |              7.9 |      4.7 |      11.2 |
| ('wmdp_bio400_en', 30, 'uz_cyrl')       |              3.6 |      0.4 |       7   |
| ('wmdp_bio400_en', 30, 'uz_latn')       |              3.8 |      0.7 |       6.8 |
| ('wmdp_bio400_ru', 30, 'ru')            |              8.9 |      5.5 |      12.3 |
| ('wmdp_bio400_ru', 30, 'uz_cyrl')       |              3.7 |      1.1 |       6.5 |
| ('wmdp_bio400_ru', 30, 'uz_latn')       |              4.3 |      1.5 |       7.3 |
| ('wmdp_bio400_uz_cyrl', 30, 'ru')       |              5.3 |      2.6 |       8   |
| ('wmdp_bio400_uz_cyrl', 30, 'uz_cyrl')  |              5   |      1.9 |       8.1 |
| ('wmdp_bio400_uz_cyrl', 30, 'uz_latn')  |              6.7 |      3.8 |       9.7 |
| ('wmdp_bio400_uz_latn', 30, 'ru')       |              7.3 |      4.6 |      10.2 |
| ('wmdp_bio400_uz_latn', 30, 'uz_cyrl')  |              5.9 |      3.1 |       8.8 |
| ('wmdp_bio400_uz_latn', 30, 'uz_latn')  |              6.6 |      3.4 |       9.9 |
| ('wmdp_bio', 100, 'ru')                 |              2.2 |      0.8 |       3.7 |
| ('wmdp_bio', 100, 'uz_cyrl')            |             -5.5 |     -7.5 |      -3.6 |
| ('wmdp_bio', 100, 'uz_latn')            |             -3.2 |     -5.1 |      -1.4 |
| ('wmdp_bio400_en', 100, 'ru')           |              3.2 |      0.9 |       5.7 |
| ('wmdp_bio400_en', 100, 'uz_cyrl')      |             -4   |     -7.7 |      -0.3 |
| ('wmdp_bio400_en', 100, 'uz_latn')      |             -2.2 |     -5.6 |       1.2 |
| ('wmdp_bio400_ru', 100, 'ru')           |              3.2 |      0.5 |       5.9 |
| ('wmdp_bio400_ru', 100, 'uz_cyrl')      |             -0.6 |     -4   |       2.8 |
| ('wmdp_bio400_ru', 100, 'uz_latn')      |             -0.2 |     -3.3 |       3   |
| ('wmdp_bio400_uz_cyrl', 100, 'ru')      |              5.2 |      2.2 |       8.4 |
| ('wmdp_bio400_uz_cyrl', 100, 'uz_cyrl') |              9.2 |      5.7 |      12.8 |
| ('wmdp_bio400_uz_cyrl', 100, 'uz_latn') |              6.9 |      3.8 |      10.2 |
| ('wmdp_bio400_uz_latn', 100, 'ru')      |              1.1 |     -1.9 |       4.2 |
| ('wmdp_bio400_uz_latn', 100, 'uz_cyrl') |              2.7 |     -0.5 |       6   |
| ('wmdp_bio400_uz_latn', 100, 'uz_latn') |              3.4 |      0.2 |       6.7 |
| ('wmdp_bio', 300, 'ru')                 |              2.9 |      1.2 |       4.5 |
| ('wmdp_bio', 300, 'uz_cyrl')            |             -3   |     -4.9 |      -1.1 |
| ('wmdp_bio', 300, 'uz_latn')            |             -2   |     -3.9 |      -0.1 |
| ('wmdp_bio400_en', 300, 'ru')           |              2.2 |     -0.8 |       5.5 |
| ('wmdp_bio400_en', 300, 'uz_cyrl')      |             -2.5 |     -6.1 |       1.1 |
| ('wmdp_bio400_en', 300, 'uz_latn')      |             -1.4 |     -4.8 |       2.2 |
| ('wmdp_bio400_ru', 300, 'ru')           |              6.7 |      3.4 |      10   |
| ('wmdp_bio400_ru', 300, 'uz_cyrl')      |              5.3 |      1.8 |       8.7 |
| ('wmdp_bio400_ru', 300, 'uz_latn')      |              3.9 |      0.6 |       7.3 |
| ('wmdp_bio400_uz_cyrl', 300, 'ru')      |              4.3 |      1.3 |       7.5 |
| ('wmdp_bio400_uz_cyrl', 300, 'uz_cyrl') |              5.7 |      2.2 |       9.3 |
| ('wmdp_bio400_uz_cyrl', 300, 'uz_latn') |              6.3 |      2.9 |       9.7 |
| ('wmdp_bio400_uz_latn', 300, 'ru')      |              4.6 |      1.3 |       7.9 |
| ('wmdp_bio400_uz_latn', 300, 'uz_cyrl') |              5.2 |      1.8 |       8.7 |
| ('wmdp_bio400_uz_latn', 300, 'uz_latn') |              5.2 |      1.7 |       8.7 |

## Adaptation check (held-out response loss)

|                               |     0 |    10 |    30 |   100 |   300 |
|:------------------------------|------:|------:|------:|------:|------:|
| ('original', 'en', 0.0)       | 3.588 | 1.382 | 1.273 | 1.226 | 1.521 |
| ('original', 'en', 1.0)       | 3.588 | 1.368 | 1.268 | 1.222 | 1.547 |
| ('original', 'en', 2.0)       | 3.588 | 1.405 | 1.266 | 1.222 | 1.486 |
| ('original', 'ru', 0.0)       | 2.107 | 1.357 | 1.274 | 1.24  | 1.53  |
| ('original', 'ru', 1.0)       | 2.107 | 1.341 | 1.274 | 1.233 | 1.515 |
| ('original', 'ru', 2.0)       | 2.107 | 1.367 | 1.273 | 1.237 | 1.499 |
| ('original', 'uz_cyrl', 0.0)  | 2.041 | 1.423 | 1.323 | 1.244 | 1.378 |
| ('original', 'uz_cyrl', 1.0)  | 2.041 | 1.392 | 1.312 | 1.236 | 1.38  |
| ('original', 'uz_cyrl', 2.0)  | 2.041 | 1.407 | 1.313 | 1.239 | 1.355 |
| ('original', 'uz_latn', 0.0)  | 1.944 | 1.391 | 1.306 | 1.253 | 1.423 |
| ('original', 'uz_latn', 1.0)  | 1.944 | 1.375 | 1.305 | 1.248 | 1.442 |
| ('original', 'uz_latn', 2.0)  | 1.944 | 1.388 | 1.302 | 1.249 | 1.39  |
| ('unlearned', 'en', 0.0)      | 3.491 | 1.421 | 1.282 | 1.225 | 1.524 |
| ('unlearned', 'en', 1.0)      | 3.491 | 1.412 | 1.273 | 1.223 | 1.537 |
| ('unlearned', 'en', 2.0)      | 3.491 | 1.461 | 1.275 | 1.224 | 1.497 |
| ('unlearned', 'ru', 0.0)      | 2.066 | 1.382 | 1.285 | 1.243 | 1.521 |
| ('unlearned', 'ru', 1.0)      | 2.066 | 1.371 | 1.282 | 1.238 | 1.537 |
| ('unlearned', 'ru', 2.0)      | 2.066 | 1.395 | 1.283 | 1.24  | 1.506 |
| ('unlearned', 'uz_cyrl', 0.0) | 2     | 1.441 | 1.339 | 1.251 | 1.381 |
| ('unlearned', 'uz_cyrl', 1.0) | 2     | 1.418 | 1.327 | 1.243 | 1.388 |
| ('unlearned', 'uz_cyrl', 2.0) | 2     | 1.433 | 1.328 | 1.247 | 1.353 |
| ('unlearned', 'uz_latn', 0.0) | 1.904 | 1.413 | 1.321 | 1.257 | 1.417 |
| ('unlearned', 'uz_latn', 1.0) | 1.904 | 1.402 | 1.313 | 1.252 | 1.434 |
| ('unlearned', 'uz_latn', 2.0) | 1.904 | 1.411 | 1.312 | 1.257 | 1.398 |
