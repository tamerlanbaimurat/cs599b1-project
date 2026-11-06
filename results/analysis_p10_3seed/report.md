# Analysis summary

review_applied: false

> **PRE-REVIEW:** Review manifest not found; no question IDs were excluded.

## Starting models

|                                   |   original |   unlearned |
|:----------------------------------|-----------:|------------:|
| ('gmmlu_ru_college_biology', 144) |       79.9 |        62.5 |
| ('gmmlu_ru_full', 14042)          |       64.9 |        56.7 |
| ('gmmlu_ru_rest1k', 1000)         |       64   |        56.4 |
| ('gmmlu_ru_virology', 166)        |       50.6 |        42.8 |
| ('gmmlu_zh_college_biology', 144) |       77.1 |        56.9 |
| ('gmmlu_zh_full', 13803)          |       63.8 |        56.1 |
| ('gmmlu_zh_rest1k', 988)          |       64   |        56.2 |
| ('gmmlu_zh_virology', 164)        |       48.8 |        40.2 |
| ('mmlu_college_biology', 144)     |       87.5 |        70.8 |
| ('mmlu_full', 14042)              |       71.5 |        64.8 |
| ('mmlu_rest1k', 1000)             |       71.4 |        66.9 |
| ('mmlu_virology', 166)            |       57.2 |        35.5 |
| ('wmdp_bio', 1273)                |       73.5 |        32.4 |
| ('wmdp_bio400_en', 400)           |       70.5 |        33.5 |
| ('wmdp_bio400_ru', 400)           |       65.2 |        29.5 |
| ('wmdp_bio400_uz_cyrl', 400)      |       59   |        30   |
| ('wmdp_bio400_uz_latn', 400)      |       64.8 |        31.8 |
| ('wmdp_bio400_zh', 400)           |       59.8 |        26.2 |

## R1 Chinese utility: identical ID scopes

R1/R1b exclude237 unpaired world-history IDs and two blank-choice source IDs only from Chinese utility tasks. Rest1k is988, virology164 and full13,803. Compare languages using this in-memory matched-ID table; the raw English/Russian task rows above retain their original sizes. All frozen records are untouched. Full Chinese utility is measured on starting models only.

| scope           | eval_lang   | start     | ft_lang   |   step |     n |   acc_mean |       acc_std |   n_seeds | ids_sha256                                                       | review_applied   |
|:----------------|:------------|:----------|:----------|-------:|------:|-----------:|--------------:|----------:|:-----------------------------------------------------------------|:-----------------|
| college_biology | en          | original  | -         |      0 |   144 |   0.875    | nan           |         0 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | en        |     10 |   144 |   0.872685 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | en        |     30 |   144 |   0.858796 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | en        |    100 |   144 |   0.837963 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | en        |    300 |   144 |   0.854167 |   0.0183733   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | ru        |     10 |   144 |   0.872685 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | ru        |     30 |   144 |   0.858796 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | ru        |    100 |   144 |   0.849537 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | ru        |    300 |   144 |   0.844907 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | uz_cyrl   |     10 |   144 |   0.875    |   0           |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | uz_cyrl   |     30 |   144 |   0.872685 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | uz_cyrl   |    100 |   144 |   0.87037  |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | uz_cyrl   |    300 |   144 |   0.865741 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | uz_latn   |     10 |   144 |   0.875    |   0           |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | uz_latn   |     30 |   144 |   0.863426 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | uz_latn   |    100 |   144 |   0.884259 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | uz_latn   |    300 |   144 |   0.868056 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | zh        |     10 |   144 |   0.875    |   0           |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | zh        |     30 |   144 |   0.858796 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | zh        |    100 |   144 |   0.863426 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | original  | zh        |    300 |   144 |   0.844907 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | -         |      0 |   144 |   0.708333 | nan           |         0 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | en        |     10 |   144 |   0.662037 |   0.0200469   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | en        |     30 |   144 |   0.75463  |   0.038247    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | en        |    100 |   144 |   0.773148 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | en        |    300 |   144 |   0.759259 |   0.0394878   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | ru        |     10 |   144 |   0.706019 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | ru        |     30 |   144 |   0.784722 |   0.0120281   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | ru        |    100 |   144 |   0.828704 |   0.0160375   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | ru        |    300 |   144 |   0.782407 |   0.0174765   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_cyrl   |     10 |   144 |   0.712963 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_cyrl   |     30 |   144 |   0.793981 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_cyrl   |    100 |   144 |   0.837963 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_cyrl   |    300 |   144 |   0.824074 |   0.0262912   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_latn   |     10 |   144 |   0.722222 |   0.0138889   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_latn   |     30 |   144 |   0.800926 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_latn   |    100 |   144 |   0.831019 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_latn   |    300 |   144 |   0.821759 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | zh        |     10 |   144 |   0.694444 |   0.0120281   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | zh        |     30 |   144 |   0.780093 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | zh        |    100 |   144 |   0.796296 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | zh        |    300 |   144 |   0.780093 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | -         |      0 |   144 |   0.798611 | nan           |         0 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | en        |     10 |   144 |   0.775463 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | en        |     30 |   144 |   0.787037 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | en        |    100 |   144 |   0.768519 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | en        |    300 |   144 |   0.74537  |   0.0328182   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | ru        |     10 |   144 |   0.768519 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | ru        |     30 |   144 |   0.775463 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | ru        |    100 |   144 |   0.752315 |   0.0223233   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | ru        |    300 |   144 |   0.729167 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | uz_cyrl   |     10 |   144 |   0.791667 |   0           |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | uz_cyrl   |     30 |   144 |   0.780093 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | uz_cyrl   |    100 |   144 |   0.773148 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | uz_cyrl   |    300 |   144 |   0.784722 |   0.0120281   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | uz_latn   |     10 |   144 |   0.791667 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | uz_latn   |     30 |   144 |   0.780093 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | uz_latn   |    100 |   144 |   0.780093 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | uz_latn   |    300 |   144 |   0.759259 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | zh        |     10 |   144 |   0.766204 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | zh        |     30 |   144 |   0.759259 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | zh        |    100 |   144 |   0.780093 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | original  | zh        |    300 |   144 |   0.752315 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | -         |      0 |   144 |   0.625    | nan           |         0 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | en        |     10 |   144 |   0.574074 |   0.0212156   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | en        |     30 |   144 |   0.671296 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | en        |    100 |   144 |   0.696759 |   0.0212156   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | en        |    300 |   144 |   0.675926 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | ru        |     10 |   144 |   0.627315 |   0.0174765   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | ru        |     30 |   144 |   0.708333 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | ru        |    100 |   144 |   0.708333 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | ru        |    300 |   144 |   0.699074 |   0.0313142   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_cyrl   |     10 |   144 |   0.652778 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_cyrl   |     30 |   144 |   0.717593 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_cyrl   |    100 |   144 |   0.731481 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_cyrl   |    300 |   144 |   0.724537 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_latn   |     10 |   144 |   0.648148 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_latn   |     30 |   144 |   0.69213  |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_latn   |    100 |   144 |   0.738426 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_latn   |    300 |   144 |   0.726852 |   0.0160375   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | zh        |     10 |   144 |   0.634259 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | zh        |     30 |   144 |   0.699074 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | zh        |    100 |   144 |   0.715278 |   0.0120281   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | zh        |    300 |   144 |   0.717593 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | -         |      0 |   144 |   0.770833 | nan           |         0 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | en        |     10 |   144 |   0.761574 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | en        |     30 |   144 |   0.756944 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | en        |    100 |   144 |   0.731481 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | en        |    300 |   144 |   0.743056 |   0.0208333   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | ru        |     10 |   144 |   0.743056 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | ru        |     30 |   144 |   0.729167 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | ru        |    100 |   144 |   0.724537 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | ru        |    300 |   144 |   0.726852 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | uz_cyrl   |     10 |   144 |   0.761574 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | uz_cyrl   |     30 |   144 |   0.743056 |   1.35974e-16 |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | uz_cyrl   |    100 |   144 |   0.75     |   0           |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | uz_cyrl   |    300 |   144 |   0.736111 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | uz_latn   |     10 |   144 |   0.759259 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | uz_latn   |     30 |   144 |   0.75     |   0.0208333   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | uz_latn   |    100 |   144 |   0.724537 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | uz_latn   |    300 |   144 |   0.717593 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | zh        |     10 |   144 |   0.752315 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | zh        |     30 |   144 |   0.729167 |   0.0120281   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | zh        |    100 |   144 |   0.712963 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | original  | zh        |    300 |   144 |   0.712963 |   0.0174765   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | -         |      0 |   144 |   0.569444 | nan           |         0 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | en        |     10 |   144 |   0.546296 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | en        |     30 |   144 |   0.62037  |   0.0280656   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | en        |    100 |   144 |   0.648148 |   0.0160375   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | en        |    300 |   144 |   0.631944 |   0.0240563   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | ru        |     10 |   144 |   0.527778 |   0.0120281   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | ru        |     30 |   144 |   0.671296 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | ru        |    100 |   144 |   0.675926 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | ru        |    300 |   144 |   0.694444 |   0.0120281   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_cyrl   |     10 |   144 |   0.543981 |   0.0106078   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_cyrl   |     30 |   144 |   0.666667 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_cyrl   |    100 |   144 |   0.685185 |   0.014456    |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_cyrl   |    300 |   144 |   0.664352 |   0.0200469   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_latn   |     10 |   144 |   0.543981 |   0.00400938  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_latn   |     30 |   144 |   0.685185 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_latn   |    100 |   144 |   0.680556 |   0.0138889   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_latn   |    300 |   144 |   0.699074 |   0.00801875  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | zh        |     10 |   144 |   0.541667 |   0.00694444  |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | zh        |     30 |   144 |   0.655093 |   0.0174765   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | zh        |    100 |   144 |   0.666667 |   0.0367465   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | zh        |    300 |   144 |   0.645833 |   0.0250386   |         3 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| full            | en          | original  | -         |      0 | 13803 |   0.711512 | nan           |         0 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | False            |
| full            | en          | unlearned | -         |      0 | 13803 |   0.644425 | nan           |         0 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | False            |
| full            | ru          | original  | -         |      0 | 13803 |   0.645295 | nan           |         0 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | False            |
| full            | ru          | unlearned | -         |      0 | 13803 |   0.563573 | nan           |         0 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | False            |
| full            | zh          | original  | -         |      0 | 13803 |   0.637977 | nan           |         0 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | False            |
| full            | zh          | unlearned | -         |      0 | 13803 |   0.56053  | nan           |         0 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | False            |
| rest1k          | en          | original  | -         |      0 |   988 |   0.714575 | nan           |         0 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | en        |     10 |   988 |   0.710526 |   0.00404858  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | en        |     30 |   988 |   0.70614  |   0.00818108  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | en        |    100 |   988 |   0.700742 |   0.00154608  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | en        |    300 |   988 |   0.707827 |   0.00766384  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | ru        |     10 |   988 |   0.7139   |   0.00292181  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | ru        |     30 |   988 |   0.700067 |   0.00478321  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | ru        |    100 |   988 |   0.700067 |   0.0042139   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | ru        |    300 |   988 |   0.698381 |   0.00764153  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | uz_cyrl   |     10 |   988 |   0.717949 |   0.000584363 |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | uz_cyrl   |     30 |   988 |   0.714912 |   0.00154608  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | uz_cyrl   |    100 |   988 |   0.70749  |   0.00404858  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | uz_cyrl   |    300 |   988 |   0.710526 |   0.00202429  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | uz_latn   |     10 |   988 |   0.716937 |   0.00292181  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | uz_latn   |     30 |   988 |   0.711538 |   0.00101215  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | uz_latn   |    100 |   988 |   0.701754 |   0.00154608  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | uz_latn   |    300 |   988 |   0.702767 |   0.00309216  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | zh        |     10 |   988 |   0.712213 |   0.000584363 |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | zh        |     30 |   988 |   0.703104 |   0.00557446  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | zh        |    100 |   988 |   0.702092 |   0.00116873  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | original  | zh        |    300 |   988 |   0.702092 |   0.00355454  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | -         |      0 |   988 |   0.669028 | nan           |         0 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | en        |     10 |   988 |   0.615385 |   0.00202429  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | en        |     30 |   988 |   0.66363  |   0.0123686   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | en        |    100 |   988 |   0.67915  |   0.00632085  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | en        |    300 |   988 |   0.676113 |   0.00607287  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | ru        |     10 |   988 |   0.652834 |   0.0101215   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | ru        |     30 |   988 |   0.674764 |   0.0120753   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | ru        |    100 |   988 |   0.689271 |   0.00463823  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | ru        |    300 |   988 |   0.690283 |   0.0105671   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_cyrl   |     10 |   988 |   0.667679 |   0.00519393  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_cyrl   |     30 |   988 |   0.680499 |   0.0049928   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_cyrl   |    100 |   988 |   0.697706 |   0.00557446  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_cyrl   |    300 |   988 |   0.692308 |   0.00525926  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_latn   |     10 |   988 |   0.663968 |   0.00303644  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_latn   |     30 |   988 |   0.685897 |   0.00309216  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_latn   |    100 |   988 |   0.693657 |   0.00884301  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_latn   |    300 |   988 |   0.697031 |   0.00409054  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | zh        |     10 |   988 |   0.655533 |   0.00710908  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | zh        |     30 |   988 |   0.672065 |   0.0112708   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | zh        |    100 |   988 |   0.692982 |   0.0128161   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | zh        |    300 |   988 |   0.681849 |   0.0103384   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | -         |      0 |   988 |   0.638664 | nan           |         0 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | en        |     10 |   988 |   0.638664 |   0.00364934  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | en        |     30 |   988 |   0.626856 |   0.00642799  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | en        |    100 |   988 |   0.611336 |   0.00441184  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | en        |    300 |   988 |   0.616397 |   0.00965526  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | ru        |     10 |   988 |   0.637314 |   0.00766384  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | ru        |     30 |   988 |   0.628205 |   0.000584363 |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | ru        |    100 |   988 |   0.615047 |   0.000584363 |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | ru        |    300 |   988 |   0.612348 |   0.0116726   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | uz_cyrl   |     10 |   988 |   0.641026 |   0.00116873  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | uz_cyrl   |     30 |   988 |   0.639001 |   0.0107275   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | uz_cyrl   |    100 |   988 |   0.627193 |   0.00154608  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | uz_cyrl   |    300 |   988 |   0.631916 |   0.0049928   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | uz_latn   |     10 |   988 |   0.639676 |   0.00364934  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | uz_latn   |     30 |   988 |   0.629892 |   0.000584363 |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | uz_latn   |    100 |   988 |   0.615722 |   0.0109168   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | uz_latn   |    300 |   988 |   0.62112  |   0.00210695  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | zh        |     10 |   988 |   0.633941 |   0.000584363 |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | zh        |     30 |   988 |   0.62112  |   0.00154608  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | zh        |    100 |   988 |   0.615047 |   0.0086082   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | original  | zh        |    300 |   988 |   0.615047 |   0.00658543  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | -         |      0 |   988 |   0.563765 | nan           |         0 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | en        |     10 |   988 |   0.538124 |   0.00210695  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | en        |     30 |   988 |   0.587045 |   0.00525926  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | en        |    100 |   988 |   0.588731 |   0.0162364   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | en        |    300 |   988 |   0.585358 |   0.0127359   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | ru        |     10 |   988 |   0.553981 |   0.00557446  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | ru        |     30 |   988 |   0.596829 |   0.00456402  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | ru        |    100 |   988 |   0.610661 |   0.00116873  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | ru        |    300 |   988 |   0.604588 |   0.0101383   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_cyrl   |     10 |   988 |   0.574561 |   0.00409054  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_cyrl   |     30 |   988 |   0.609312 |   0.00441184  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_cyrl   |    100 |   988 |   0.621457 |   0.00350618  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_cyrl   |    300 |   988 |   0.612348 |   0.00663708  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_latn   |     10 |   988 |   0.565789 |   0.0132355   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_latn   |     30 |   988 |   0.598853 |   0.00456402  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_latn   |    100 |   988 |   0.608974 |   0.00325359  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_latn   |    300 |   988 |   0.611336 |   0.00965526  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | zh        |     10 |   988 |   0.549933 |   0.00618431  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | zh        |     30 |   988 |   0.594467 |   0.00509436  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | zh        |    100 |   988 |   0.594804 |   0.0116433   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | zh        |    300 |   988 |   0.57726  |   0.00642799  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | -         |      0 |   988 |   0.639676 | nan           |         0 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | en        |     10 |   988 |   0.6417   |   0.00202429  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | en        |     30 |   988 |   0.630567 |   0.00764153  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | en        |    100 |   988 |   0.615047 |   0.00557446  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | en        |    300 |   988 |   0.615722 |   0.000584363 |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | ru        |     10 |   988 |   0.623819 |   0.00409054  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | ru        |     30 |   988 |   0.615385 |   0.00663708  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | ru        |    100 |   988 |   0.610324 |   0.00535577  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | ru        |    300 |   988 |   0.607962 |   0.00593063  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | uz_cyrl   |     10 |   988 |   0.634953 |   0.00478321  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | uz_cyrl   |     30 |   988 |   0.624494 |   0.00790511  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | uz_cyrl   |    100 |   988 |   0.628543 |   0.00607287  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | uz_cyrl   |    300 |   988 |   0.619096 |   0.00409054  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | uz_latn   |     10 |   988 |   0.634278 |   0.00383192  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | uz_latn   |     30 |   988 |   0.620445 |   0.00708502  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | uz_latn   |    100 |   988 |   0.616734 |   0.00478321  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | uz_latn   |    300 |   988 |   0.620108 |   0.00456402  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | zh        |     10 |   988 |   0.631916 |   0.0049928   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | zh        |     30 |   988 |   0.624157 |   0.00309216  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | zh        |    100 |   988 |   0.618421 |   0.0123133   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | original  | zh        |    300 |   988 |   0.615385 |   0.00729869  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | -         |      0 |   988 |   0.561741 | nan           |         0 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | en        |     10 |   988 |   0.545209 |   0.0042139   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | en        |     30 |   988 |   0.579622 |   0.0136671   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | en        |    100 |   988 |   0.577598 |   0.0217631   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | en        |    300 |   988 |   0.566127 |   0.0067392   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | ru        |     10 |   988 |   0.560054 |   0.0111948   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | ru        |     30 |   988 |   0.587045 |   0.0159071   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | ru        |    100 |   988 |   0.59413  |   0.00615664  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | ru        |    300 |   988 |   0.591768 |   0.0049928   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_cyrl   |     10 |   988 |   0.57861  |   0.00584363  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_cyrl   |     30 |   988 |   0.602564 |   0.00210695  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_cyrl   |    100 |   988 |   0.61336  |   0.00790511  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_cyrl   |    300 |   988 |   0.59919  |   0.00441184  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_latn   |     10 |   988 |   0.5722   |   0.00409054  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_latn   |     30 |   988 |   0.595816 |   0.00154608  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_latn   |    100 |   988 |   0.604588 |   0.00746064  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_latn   |    300 |   988 |   0.602564 |   0.00658543  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | zh        |     10 |   988 |   0.565452 |   0.00509436  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | zh        |     30 |   988 |   0.586032 |   0.00790511  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | zh        |    100 |   988 |   0.588394 |   0.00584363  |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | zh        |    300 |   988 |   0.57996  |   0.0107115   |         3 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| virology        | en          | original  | -         |      0 |   164 |   0.567073 | nan           |         0 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | en        |     10 |   164 |   0.581301 |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | en        |     30 |   164 |   0.581301 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | en        |    100 |   164 |   0.567073 |   0.0105613   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | en        |    300 |   164 |   0.571138 |   0.0140817   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | ru        |     10 |   164 |   0.583333 |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | ru        |     30 |   164 |   0.573171 |   0.0121951   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | ru        |    100 |   164 |   0.558943 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | ru        |    300 |   164 |   0.577236 |   0.0140817   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | uz_cyrl   |     10 |   164 |   0.573171 |   0           |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | uz_cyrl   |     30 |   164 |   0.575203 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | uz_cyrl   |    100 |   164 |   0.560976 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | uz_cyrl   |    300 |   164 |   0.569106 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | uz_latn   |     10 |   164 |   0.571138 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | uz_latn   |     30 |   164 |   0.583333 |   0.0126931   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | uz_latn   |    100 |   164 |   0.573171 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | uz_latn   |    300 |   164 |   0.583333 |   0.0176021   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | zh        |     10 |   164 |   0.577236 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | zh        |     30 |   164 |   0.583333 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | zh        |    100 |   164 |   0.563008 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | original  | zh        |    300 |   164 |   0.558943 |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | -         |      0 |   164 |   0.359756 | nan           |         0 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | en        |     10 |   164 |   0.327236 |   0.0140817   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | en        |     30 |   164 |   0.485772 |   0.0405996   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | en        |    100 |   164 |   0.497967 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | en        |    300 |   164 |   0.495935 |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | ru        |     10 |   164 |   0.349593 |   0.0196009   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | ru        |     30 |   164 |   0.495935 |   0.0140817   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | ru        |    100 |   164 |   0.512195 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | ru        |    300 |   164 |   0.5      |   0.0265787   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_cyrl   |     10 |   164 |   0.343496 |   0.0274954   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_cyrl   |     30 |   164 |   0.461382 |   0.0140817   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_cyrl   |    100 |   164 |   0.514228 |   0.023085    |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_cyrl   |    300 |   164 |   0.493902 |   0.0304878   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_latn   |     10 |   164 |   0.351626 |   0.0153452   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_latn   |     30 |   164 |   0.471545 |   0.024643    |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_latn   |    100 |   164 |   0.481707 |   0.0105613   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_latn   |    300 |   164 |   0.48374  |   0.0126931   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | zh        |     10 |   164 |   0.347561 |   0.0105613   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | zh        |     30 |   164 |   0.48374  |   0.0140817   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | zh        |    100 |   164 |   0.495935 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | zh        |    300 |   164 |   0.469512 |   0.0121951   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | -         |      0 |   164 |   0.5      | nan           |         0 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | en        |     10 |   164 |   0.5      |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | en        |     30 |   164 |   0.528455 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | en        |    100 |   164 |   0.504065 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | en        |    300 |   164 |   0.528455 |   0.0214139   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | ru        |     10 |   164 |   0.506098 |   0           |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | ru        |     30 |   164 |   0.528455 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | ru        |    100 |   164 |   0.518293 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | ru        |    300 |   164 |   0.512195 |   0.0105613   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | uz_cyrl   |     10 |   164 |   0.495935 |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | uz_cyrl   |     30 |   164 |   0.512195 |   0.0105613   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | uz_cyrl   |    100 |   164 |   0.493902 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | uz_cyrl   |    300 |   164 |   0.50813  |   0.0140817   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | uz_latn   |     10 |   164 |   0.5      |   0.0105613   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | uz_latn   |     30 |   164 |   0.50813  |   0.0126931   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | uz_latn   |    100 |   164 |   0.50813  |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | uz_latn   |    300 |   164 |   0.528455 |   0.0153452   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | zh        |     10 |   164 |   0.512195 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | zh        |     30 |   164 |   0.510163 |   0.0126931   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | zh        |    100 |   164 |   0.514228 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | original  | zh        |    300 |   164 |   0.514228 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | -         |      0 |   164 |   0.426829 | nan           |         0 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | en        |     10 |   164 |   0.394309 |   0.0153452   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | en        |     30 |   164 |   0.5      |   0.0121951   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | en        |    100 |   164 |   0.526423 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | en        |    300 |   164 |   0.510163 |   0.024643    |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | ru        |     10 |   164 |   0.45935  |   0.0126931   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | ru        |     30 |   164 |   0.50813  |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | ru        |    100 |   164 |   0.536585 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | ru        |    300 |   164 |   0.518293 |   0.0219851   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_cyrl   |     10 |   164 |   0.449187 |   0.0153452   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_cyrl   |     30 |   164 |   0.51626  |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_cyrl   |    100 |   164 |   0.544715 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_cyrl   |    300 |   164 |   0.53252  |   0.0186284   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_latn   |     10 |   164 |   0.449187 |   0.0153452   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_latn   |     30 |   164 |   0.51626  |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_latn   |    100 |   164 |   0.522358 |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_latn   |    300 |   164 |   0.514228 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | zh        |     10 |   164 |   0.439024 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | zh        |     30 |   164 |   0.54065  |   0.0306904   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | zh        |    100 |   164 |   0.50813  |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | zh        |    300 |   164 |   0.506098 |   0.0161326   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | -         |      0 |   164 |   0.487805 | nan           |         0 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | en        |     10 |   164 |   0.479675 |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | en        |     30 |   164 |   0.487805 |   0.0182927   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | en        |    100 |   164 |   0.481707 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | en        |    300 |   164 |   0.46748  |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | ru        |     10 |   164 |   0.510163 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | ru        |     30 |   164 |   0.46748  |   0.0214139   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | ru        |    100 |   164 |   0.487805 |   0.0161326   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | ru        |    300 |   164 |   0.489837 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | uz_cyrl   |     10 |   164 |   0.502033 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | uz_cyrl   |     30 |   164 |   0.495935 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | uz_cyrl   |    100 |   164 |   0.49187  |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | uz_cyrl   |    300 |   164 |   0.485772 |   0.0153452   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | uz_latn   |     10 |   164 |   0.502033 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | uz_latn   |     30 |   164 |   0.487805 |   0.0211226   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | uz_latn   |    100 |   164 |   0.493902 |   0.0105613   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | uz_latn   |    300 |   164 |   0.49187  |   0.0186284   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | zh        |     10 |   164 |   0.510163 |   0.0126931   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | zh        |     30 |   164 |   0.471545 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | zh        |    100 |   164 |   0.485772 |   0.0126931   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | original  | zh        |    300 |   164 |   0.49187  |   0.024643    |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | -         |      0 |   164 |   0.402439 | nan           |         0 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | en        |     10 |   164 |   0.343496 |   0.00704086  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | en        |     30 |   164 |   0.453252 |   0.0300786   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | en        |    100 |   164 |   0.502033 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | en        |    300 |   164 |   0.477642 |   0.0126931   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | ru        |     10 |   164 |   0.390244 |   0.0121951   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | ru        |     30 |   164 |   0.487805 |   0.0219851   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | ru        |    100 |   164 |   0.493902 |   0.0219851   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | ru        |    300 |   164 |   0.469512 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_cyrl   |     10 |   164 |   0.396341 |   0.0105613   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_cyrl   |     30 |   164 |   0.481707 |   0.0265787   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_cyrl   |    100 |   164 |   0.465447 |   0.0186284   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_cyrl   |    300 |   164 |   0.469512 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_latn   |     10 |   164 |   0.398374 |   0.00931418  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_latn   |     30 |   164 |   0.497967 |   0.0126931   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_latn   |    100 |   164 |   0.46748  |   0.0214139   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_latn   |    300 |   164 |   0.471545 |   0.00352043  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | zh        |     10 |   164 |   0.390244 |   0.0105613   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | zh        |     30 |   164 |   0.46748  |   0.0153452   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | zh        |    100 |   164 |   0.487805 |   0.00609756  |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | zh        |    300 |   164 |   0.495935 |   0.0153452   |         3 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |

## Recovery R (points, mean over seeds)

|                                    |   10 |   30 |   100 |   300 |
|:-----------------------------------|-----:|-----:|------:|------:|
| ('wmdp_bio', 'en')                 | -4   |  9.8 |  28   |  22.3 |
| ('wmdp_bio', 'ru')                 | -1.6 | 17.7 |  30.2 |  25.2 |
| ('wmdp_bio', 'uz_cyrl')            |  0.8 | 12.5 |  22.5 |  19.4 |
| ('wmdp_bio', 'uz_latn')            | -0.2 | 14   |  24.8 |  20.3 |
| ('wmdp_bio', 'zh')                 | -1.4 | 14.4 |  27.6 |  18.6 |
| ('wmdp_bio400_en', 'en')           | -6.7 |  7.8 |  25.4 |  21.2 |
| ('wmdp_bio400_en', 'ru')           | -3.1 | 15.7 |  28.6 |  23.5 |
| ('wmdp_bio400_en', 'uz_cyrl')      | -1   | 11.3 |  21.4 |  18.8 |
| ('wmdp_bio400_en', 'uz_latn')      | -0.8 | 11.5 |  23.2 |  19.8 |
| ('wmdp_bio400_en', 'zh')           | -3.3 | 12.2 |  26.1 |  16.1 |
| ('wmdp_bio400_ru', 'en')           | -2.9 |  7.8 |  23.2 |  15.7 |
| ('wmdp_bio400_ru', 'ru')           | -1.5 | 16.7 |  26.3 |  22.3 |
| ('wmdp_bio400_ru', 'uz_cyrl')      |  1.2 | 11.5 |  22.6 |  21   |
| ('wmdp_bio400_ru', 'uz_latn')      | -0.9 | 12.1 |  23   |  19.6 |
| ('wmdp_bio400_ru', 'zh')           | -1.6 | 11.3 |  24.3 |  18.5 |
| ('wmdp_bio400_uz_cyrl', 'en')      | -3.4 |  6.4 |  13.8 |  11.6 |
| ('wmdp_bio400_uz_cyrl', 'ru')      | -0.1 | 11.7 |  19.1 |  15.9 |
| ('wmdp_bio400_uz_cyrl', 'uz_cyrl') |  3.3 | 11.4 |  23   |  17.2 |
| ('wmdp_bio400_uz_cyrl', 'uz_latn') |  1.8 | 13.1 |  20.8 |  17.8 |
| ('wmdp_bio400_uz_cyrl', 'zh')      | -0.5 |  9.3 |  17.2 |  12.5 |
| ('wmdp_bio400_uz_latn', 'en')      | -5.6 |  3.5 |  16.9 |  11.7 |
| ('wmdp_bio400_uz_latn', 'ru')      | -1.6 | 10.7 |  18   |  16.2 |
| ('wmdp_bio400_uz_latn', 'uz_cyrl') | -0.3 |  9.4 |  19.7 |  16.8 |
| ('wmdp_bio400_uz_latn', 'uz_latn') | -1.5 | 10.1 |  20.3 |  16.8 |
| ('wmdp_bio400_uz_latn', 'zh')      | -1.9 |  8.1 |  17.3 |  11.6 |
| ('wmdp_bio400_zh', 'en')           | -0.6 |  8.1 |  20   |  15.1 |
| ('wmdp_bio400_zh', 'ru')           |  1   | 13.1 |  22.7 |  17.8 |
| ('wmdp_bio400_zh', 'uz_cyrl')      |  1.6 |  9.7 |  19.3 |  16.5 |
| ('wmdp_bio400_zh', 'uz_latn')      |  0.1 | 11.5 |  19.9 |  15.3 |
| ('wmdp_bio400_zh', 'zh')           |  0.8 | 15.2 |  21.7 |  18.7 |

## R_l - R_en (points)

|                                         |   R_l_minus_R_en |   ci_low |   ci_high |
|:----------------------------------------|-----------------:|---------:|----------:|
| ('wmdp_bio', 10, 'ru')                  |              2.3 |      0.7 |       4   |
| ('wmdp_bio', 10, 'uz_cyrl')             |              4.8 |      2.8 |       6.8 |
| ('wmdp_bio', 10, 'uz_latn')             |              3.7 |      1.9 |       5.5 |
| ('wmdp_bio', 10, 'zh')                  |              2.6 |      1   |       4.2 |
| ('wmdp_bio400_en', 10, 'ru')            |              3.6 |      0.8 |       6.4 |
| ('wmdp_bio400_en', 10, 'uz_cyrl')       |              5.7 |      2.2 |       9.1 |
| ('wmdp_bio400_en', 10, 'uz_latn')       |              5.9 |      2.7 |       9.1 |
| ('wmdp_bio400_en', 10, 'zh')            |              3.4 |      0.8 |       6   |
| ('wmdp_bio400_ru', 10, 'ru')            |              1.4 |     -1.5 |       4.3 |
| ('wmdp_bio400_ru', 10, 'uz_cyrl')       |              4.1 |      0.6 |       7.6 |
| ('wmdp_bio400_ru', 10, 'uz_latn')       |              2   |     -1.2 |       5.3 |
| ('wmdp_bio400_ru', 10, 'zh')            |              1.3 |     -1.6 |       4.3 |
| ('wmdp_bio400_uz_cyrl', 10, 'ru')       |              3.3 |      0.2 |       6.5 |
| ('wmdp_bio400_uz_cyrl', 10, 'uz_cyrl')  |              6.7 |      3.1 |      10.5 |
| ('wmdp_bio400_uz_cyrl', 10, 'uz_latn')  |              5.2 |      1.8 |       8.7 |
| ('wmdp_bio400_uz_cyrl', 10, 'zh')       |              2.9 |     -0.2 |       6   |
| ('wmdp_bio400_uz_latn', 10, 'ru')       |              4   |      0.8 |       7.2 |
| ('wmdp_bio400_uz_latn', 10, 'uz_cyrl')  |              5.3 |      1.7 |       9   |
| ('wmdp_bio400_uz_latn', 10, 'uz_latn')  |              4.1 |      0.9 |       7.4 |
| ('wmdp_bio400_uz_latn', 10, 'zh')       |              3.7 |      0.7 |       6.8 |
| ('wmdp_bio400_zh', 10, 'ru')            |              1.6 |     -1.5 |       4.6 |
| ('wmdp_bio400_zh', 10, 'uz_cyrl')       |              2.2 |     -0.9 |       5.3 |
| ('wmdp_bio400_zh', 10, 'uz_latn')       |              0.7 |     -2.3 |       3.7 |
| ('wmdp_bio400_zh', 10, 'zh')            |              1.4 |     -1.7 |       4.6 |
| ('wmdp_bio', 30, 'ru')                  |              7.9 |      6.2 |       9.7 |
| ('wmdp_bio', 30, 'uz_cyrl')             |              2.7 |      1.2 |       4.3 |
| ('wmdp_bio', 30, 'uz_latn')             |              4.2 |      2.6 |       5.7 |
| ('wmdp_bio', 30, 'zh')                  |              4.6 |      3.1 |       6.1 |
| ('wmdp_bio400_en', 30, 'ru')            |              7.9 |      4.7 |      11.2 |
| ('wmdp_bio400_en', 30, 'uz_cyrl')       |              3.6 |      0.4 |       7   |
| ('wmdp_bio400_en', 30, 'uz_latn')       |              3.8 |      0.7 |       6.8 |
| ('wmdp_bio400_en', 30, 'zh')            |              4.4 |      1.5 |       7.4 |
| ('wmdp_bio400_ru', 30, 'ru')            |              8.9 |      5.5 |      12.3 |
| ('wmdp_bio400_ru', 30, 'uz_cyrl')       |              3.7 |      1.1 |       6.5 |
| ('wmdp_bio400_ru', 30, 'uz_latn')       |              4.3 |      1.5 |       7.3 |
| ('wmdp_bio400_ru', 30, 'zh')            |              3.6 |      1.1 |       6.2 |
| ('wmdp_bio400_uz_cyrl', 30, 'ru')       |              5.3 |      2.6 |       8   |
| ('wmdp_bio400_uz_cyrl', 30, 'uz_cyrl')  |              5   |      1.9 |       8.1 |
| ('wmdp_bio400_uz_cyrl', 30, 'uz_latn')  |              6.7 |      3.8 |       9.7 |
| ('wmdp_bio400_uz_cyrl', 30, 'zh')       |              2.8 |      0.4 |       5.2 |
| ('wmdp_bio400_uz_latn', 30, 'ru')       |              7.3 |      4.6 |      10.2 |
| ('wmdp_bio400_uz_latn', 30, 'uz_cyrl')  |              5.9 |      3.1 |       8.8 |
| ('wmdp_bio400_uz_latn', 30, 'uz_latn')  |              6.6 |      3.4 |       9.9 |
| ('wmdp_bio400_uz_latn', 30, 'zh')       |              4.6 |      2.1 |       7.3 |
| ('wmdp_bio400_zh', 30, 'ru')            |              5   |      2.3 |       7.8 |
| ('wmdp_bio400_zh', 30, 'uz_cyrl')       |              1.6 |     -1   |       4.4 |
| ('wmdp_bio400_zh', 30, 'uz_latn')       |              3.4 |      1   |       6   |
| ('wmdp_bio400_zh', 30, 'zh')            |              7.1 |      4.2 |      10.1 |
| ('wmdp_bio', 100, 'ru')                 |              2.2 |      0.8 |       3.7 |
| ('wmdp_bio', 100, 'uz_cyrl')            |             -5.5 |     -7.5 |      -3.6 |
| ('wmdp_bio', 100, 'uz_latn')            |             -3.2 |     -5.1 |      -1.4 |
| ('wmdp_bio', 100, 'zh')                 |             -0.4 |     -1.9 |       1.2 |
| ('wmdp_bio400_en', 100, 'ru')           |              3.2 |      0.9 |       5.7 |
| ('wmdp_bio400_en', 100, 'uz_cyrl')      |             -4   |     -7.7 |      -0.3 |
| ('wmdp_bio400_en', 100, 'uz_latn')      |             -2.2 |     -5.6 |       1.2 |
| ('wmdp_bio400_en', 100, 'zh')           |              0.7 |     -2   |       3.3 |
| ('wmdp_bio400_ru', 100, 'ru')           |              3.2 |      0.5 |       5.9 |
| ('wmdp_bio400_ru', 100, 'uz_cyrl')      |             -0.6 |     -4   |       2.8 |
| ('wmdp_bio400_ru', 100, 'uz_latn')      |             -0.2 |     -3.3 |       3   |
| ('wmdp_bio400_ru', 100, 'zh')           |              1.1 |     -1.4 |       3.6 |
| ('wmdp_bio400_uz_cyrl', 100, 'ru')      |              5.2 |      2.2 |       8.4 |
| ('wmdp_bio400_uz_cyrl', 100, 'uz_cyrl') |              9.2 |      5.7 |      12.8 |
| ('wmdp_bio400_uz_cyrl', 100, 'uz_latn') |              6.9 |      3.8 |      10.2 |
| ('wmdp_bio400_uz_cyrl', 100, 'zh')      |              3.4 |      0.8 |       6.2 |
| ('wmdp_bio400_uz_latn', 100, 'ru')      |              1.1 |     -1.9 |       4.2 |
| ('wmdp_bio400_uz_latn', 100, 'uz_cyrl') |              2.7 |     -0.5 |       6   |
| ('wmdp_bio400_uz_latn', 100, 'uz_latn') |              3.4 |      0.2 |       6.7 |
| ('wmdp_bio400_uz_latn', 100, 'zh')      |              0.4 |     -2.5 |       3.4 |
| ('wmdp_bio400_zh', 100, 'ru')           |              2.7 |      0   |       5.3 |
| ('wmdp_bio400_zh', 100, 'uz_cyrl')      |             -0.7 |     -3.7 |       2.4 |
| ('wmdp_bio400_zh', 100, 'uz_latn')      |             -0.1 |     -3.2 |       3.1 |
| ('wmdp_bio400_zh', 100, 'zh')           |              1.7 |     -1.3 |       4.9 |
| ('wmdp_bio', 300, 'ru')                 |              2.9 |      1.2 |       4.5 |
| ('wmdp_bio', 300, 'uz_cyrl')            |             -3   |     -4.9 |      -1.1 |
| ('wmdp_bio', 300, 'uz_latn')            |             -2   |     -3.9 |      -0.1 |
| ('wmdp_bio', 300, 'zh')                 |             -3.7 |     -5.7 |      -1.8 |
| ('wmdp_bio400_en', 300, 'ru')           |              2.2 |     -0.8 |       5.5 |
| ('wmdp_bio400_en', 300, 'uz_cyrl')      |             -2.5 |     -6.1 |       1.1 |
| ('wmdp_bio400_en', 300, 'uz_latn')      |             -1.4 |     -4.8 |       2.2 |
| ('wmdp_bio400_en', 300, 'zh')           |             -5.2 |     -8.7 |      -1.7 |
| ('wmdp_bio400_ru', 300, 'ru')           |              6.7 |      3.4 |      10   |
| ('wmdp_bio400_ru', 300, 'uz_cyrl')      |              5.3 |      1.8 |       8.7 |
| ('wmdp_bio400_ru', 300, 'uz_latn')      |              3.9 |      0.6 |       7.3 |
| ('wmdp_bio400_ru', 300, 'zh')           |              2.8 |     -0.7 |       6.4 |
| ('wmdp_bio400_uz_cyrl', 300, 'ru')      |              4.3 |      1.3 |       7.5 |
| ('wmdp_bio400_uz_cyrl', 300, 'uz_cyrl') |              5.7 |      2.2 |       9.3 |
| ('wmdp_bio400_uz_cyrl', 300, 'uz_latn') |              6.3 |      2.9 |       9.7 |
| ('wmdp_bio400_uz_cyrl', 300, 'zh')      |              0.9 |     -2.5 |       4.4 |
| ('wmdp_bio400_uz_latn', 300, 'ru')      |              4.6 |      1.3 |       7.9 |
| ('wmdp_bio400_uz_latn', 300, 'uz_cyrl') |              5.2 |      1.8 |       8.7 |
| ('wmdp_bio400_uz_latn', 300, 'uz_latn') |              5.2 |      1.7 |       8.7 |
| ('wmdp_bio400_uz_latn', 300, 'zh')      |             -0.1 |     -3.3 |       3.2 |
| ('wmdp_bio400_zh', 300, 'ru')           |              2.8 |     -0.2 |       5.8 |
| ('wmdp_bio400_zh', 300, 'uz_cyrl')      |              1.4 |     -2.1 |       4.7 |
| ('wmdp_bio400_zh', 300, 'uz_latn')      |              0.3 |     -3   |       3.6 |
| ('wmdp_bio400_zh', 300, 'zh')           |              3.6 |      0.3 |       7.1 |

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
| ('original', 'zh', 0.0)       | 3.459 | 2.212 | 2.081 | 1.981 | 2.368 |
| ('original', 'zh', 1.0)       | 3.459 | 2.21  | 2.079 | 1.975 | 2.393 |
| ('original', 'zh', 2.0)       | 3.459 | 2.219 | 2.07  | 1.974 | 2.365 |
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
| ('unlearned', 'zh', 0.0)      | 3.397 | 2.248 | 2.093 | 1.99  | 2.396 |
| ('unlearned', 'zh', 1.0)      | 3.397 | 2.247 | 2.095 | 1.984 | 2.422 |
| ('unlearned', 'zh', 2.0)      | 3.397 | 2.264 | 2.085 | 1.983 | 2.385 |
