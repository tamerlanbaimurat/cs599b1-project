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
| college_biology | en          | unlearned | en        |     10 |   144 |   0.6625   |   0.0159873   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | en        |     30 |   144 |   0.748611 |   0.0283789   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | en        |    100 |   144 |   0.775    |   0.00931695  |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | en        |    300 |   144 |   0.761111 |   0.0284638   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | ru        |     10 |   144 |   0.704167 |   0.0116203   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | ru        |     30 |   144 |   0.790278 |   0.0227159   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | ru        |    100 |   144 |   0.825    |   0.0133579   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | ru        |    300 |   144 |   0.788889 |   0.0159873   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_cyrl   |     10 |   144 |   0.715278 |   0.00694444  |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_cyrl   |     30 |   144 |   0.791667 |   0.0129919   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_cyrl   |    100 |   144 |   0.830556 |   0.0116203   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_cyrl   |    300 |   144 |   0.808333 |   0.0301104   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_latn   |     10 |   144 |   0.719444 |   0.0181089   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_latn   |     30 |   144 |   0.802778 |   0.0116203   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_latn   |    100 |   144 |   0.829167 |   0.0062113   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | uz_latn   |    300 |   144 |   0.820833 |   0.00310565  |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | zh        |     10 |   144 |   0.704167 |   0.0174304   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | zh        |     30 |   144 |   0.783333 |   0.0114109   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | zh        |    100 |   144 |   0.8      |   0.0150552   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | en          | unlearned | zh        |    300 |   144 |   0.7875   |   0.0116203   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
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
| college_biology | ru          | unlearned | en        |     10 |   144 |   0.563889 |   0.0283789   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | en        |     30 |   144 |   0.6625   |   0.0152145   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | en        |    100 |   144 |   0.679167 |   0.0319746   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | en        |    300 |   144 |   0.677778 |   0.0105318   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | ru        |     10 |   144 |   0.631944 |   0.0147314   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | ru        |     30 |   144 |   0.711111 |   0.0062113   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | ru        |    100 |   144 |   0.713889 |   0.0103003   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | ru        |    300 |   144 |   0.702778 |   0.0232406   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_cyrl   |     10 |   144 |   0.648611 |   0.00791788  |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_cyrl   |     30 |   144 |   0.719444 |   0.00380363  |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_cyrl   |    100 |   144 |   0.7375   |   0.0114109   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_cyrl   |    300 |   144 |   0.733333 |   0.0126152   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_latn   |     10 |   144 |   0.645833 |   0.0109801   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_latn   |     30 |   144 |   0.702778 |   0.0165796   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_latn   |    100 |   144 |   0.733333 |   0.0105318   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | uz_latn   |    300 |   144 |   0.726389 |   0.0292986   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | zh        |     10 |   144 |   0.633333 |   0.0150552   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | zh        |     30 |   144 |   0.704167 |   0.0174304   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | zh        |    100 |   144 |   0.719444 |   0.0159873   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | ru          | unlearned | zh        |    300 |   144 |   0.708333 |   0.0162862   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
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
| college_biology | zh          | unlearned | en        |     10 |   144 |   0.531944 |   0.0211777   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | en        |     30 |   144 |   0.608333 |   0.0262607   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | en        |    100 |   144 |   0.630556 |   0.0330865   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | en        |    300 |   144 |   0.623611 |   0.0283789   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | ru        |     10 |   144 |   0.55     |   0.0319746   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | ru        |     30 |   144 |   0.672222 |   0.0158358   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | ru        |    100 |   144 |   0.683333 |   0.0144003   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | ru        |    300 |   144 |   0.6875   |   0.0214042   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_cyrl   |     10 |   144 |   0.543056 |   0.00760726  |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_cyrl   |     30 |   144 |   0.669444 |   0.0116203   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_cyrl   |    100 |   144 |   0.684722 |   0.0126152   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_cyrl   |    300 |   144 |   0.666667 |   0.0190181   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_latn   |     10 |   144 |   0.541667 |   0.00850517  |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_latn   |     30 |   144 |   0.676389 |   0.0217395   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_latn   |    100 |   144 |   0.672222 |   0.0179752   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | uz_latn   |    300 |   144 |   0.684722 |   0.0217395   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | zh        |     10 |   144 |   0.556944 |   0.0227159   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | zh        |     30 |   144 |   0.658333 |   0.0179752   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | zh        |    100 |   144 |   0.670833 |   0.0276036   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
| college_biology | zh          | unlearned | zh        |    300 |   144 |   0.647222 |   0.0192701   |         5 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | False            |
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
| rest1k          | en          | unlearned | en        |     10 |   988 |   0.612753 |   0.00605598  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | en        |     30 |   988 |   0.660729 |   0.0101316   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | en        |    100 |   988 |   0.678947 |   0.00755389  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | en        |    300 |   988 |   0.676721 |   0.00504045  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | ru        |     10 |   988 |   0.658097 |   0.0107688   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | ru        |     30 |   988 |   0.676518 |   0.00912617  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | ru        |    100 |   988 |   0.69332  |   0.00774143  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | ru        |    300 |   988 |   0.690688 |   0.0080209   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_cyrl   |     10 |   988 |   0.666397 |   0.00420985  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_cyrl   |     30 |   988 |   0.681174 |   0.00371886  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_cyrl   |    100 |   988 |   0.695547 |   0.00492739  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_cyrl   |    300 |   988 |   0.688664 |   0.00717839  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_latn   |     10 |   988 |   0.664777 |   0.00492739  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_latn   |     30 |   988 |   0.686842 |   0.00561718  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_latn   |    100 |   988 |   0.693117 |   0.00629649  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | uz_latn   |    300 |   988 |   0.692713 |   0.00662163  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | zh        |     10 |   988 |   0.655466 |   0.00504045  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | zh        |     30 |   988 |   0.677126 |   0.0112708   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | zh        |    100 |   988 |   0.691296 |   0.0115624   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | en          | unlearned | zh        |    300 |   988 |   0.681174 |   0.00891033  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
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
| rest1k          | ru          | unlearned | en        |     10 |   988 |   0.530972 |   0.0131111   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | en        |     30 |   988 |   0.583603 |   0.00609813  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | en        |    100 |   988 |   0.583603 |   0.0139257   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | en        |    300 |   988 |   0.583401 |   0.00940261  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | ru        |     10 |   988 |   0.559717 |   0.0120399   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | ru        |     30 |   988 |   0.600607 |   0.00789214  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | ru        |    100 |   988 |   0.610121 |   0.00181058  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | ru        |    300 |   988 |   0.608502 |   0.00920441  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_cyrl   |     10 |   988 |   0.572672 |   0.004435    |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_cyrl   |     30 |   988 |   0.606275 |   0.00521034  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_cyrl   |    100 |   988 |   0.62004  |   0.00316852  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_cyrl   |    300 |   988 |   0.607895 |   0.0079889   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_latn   |     10 |   988 |   0.566802 |   0.0105428   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_latn   |     30 |   988 |   0.59919  |   0.0062802   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_latn   |    100 |   988 |   0.608704 |   0.00316852  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | uz_latn   |    300 |   988 |   0.60668  |   0.00940261  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | zh        |     10 |   988 |   0.553441 |   0.00741703  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | zh        |     30 |   988 |   0.592713 |   0.00483293  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | zh        |    100 |   988 |   0.593522 |   0.00878295  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | ru          | unlearned | zh        |    300 |   988 |   0.576721 |   0.00482232  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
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
| rest1k          | zh          | unlearned | en        |     10 |   988 |   0.540891 |   0.00923774  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | en        |     30 |   988 |   0.574899 |   0.0116287   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | en        |    100 |   988 |   0.57166  |   0.0174635   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | en        |    300 |   988 |   0.564777 |   0.00530774  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | ru        |     10 |   988 |   0.563158 |   0.0134581   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | ru        |     30 |   988 |   0.586437 |   0.0113297   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | ru        |    100 |   988 |   0.59251  |   0.005091    |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | ru        |    300 |   988 |   0.595749 |   0.00658284  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_cyrl   |     10 |   988 |   0.57753  |   0.00444653  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_cyrl   |     30 |   988 |   0.601619 |   0.00209883  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_cyrl   |    100 |   988 |   0.610729 |   0.00854649  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_cyrl   |    300 |   988 |   0.600202 |   0.00760794  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_latn   |     10 |   988 |   0.572267 |   0.00609813  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_latn   |     30 |   988 |   0.596559 |   0.00183865  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_latn   |    100 |   988 |   0.603441 |   0.00551596  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | uz_latn   |    300 |   988 |   0.603239 |   0.00690191  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | zh        |     10 |   988 |   0.564777 |   0.00623929  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | zh        |     30 |   988 |   0.587854 |   0.00768831  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | zh        |    100 |   988 |   0.589069 |   0.00511109  |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
| rest1k          | zh          | unlearned | zh        |    300 |   988 |   0.583603 |   0.0124909   |         5 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | False            |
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
| virology        | en          | unlearned | en        |     10 |   164 |   0.319512 |   0.0159005   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | en        |     30 |   164 |   0.484146 |   0.0335643   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | en        |    100 |   164 |   0.512195 |   0.0215581   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | en        |    300 |   164 |   0.492683 |   0.0225692   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | ru        |     10 |   164 |   0.354878 |   0.0157831   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | ru        |     30 |   164 |   0.489024 |   0.0151828   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | ru        |    100 |   164 |   0.508537 |   0.00924741  |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | ru        |    300 |   164 |   0.5      |   0.0206778   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_cyrl   |     10 |   164 |   0.346341 |   0.0199456   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_cyrl   |     30 |   164 |   0.467073 |   0.0153048   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_cyrl   |    100 |   164 |   0.513415 |   0.01692     |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_cyrl   |    300 |   164 |   0.481707 |   0.0286001   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_latn   |     10 |   164 |   0.34878  |   0.0157831   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_latn   |     30 |   164 |   0.469512 |   0.0187939   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_latn   |    100 |   164 |   0.487805 |   0.0129349   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | uz_latn   |    300 |   164 |   0.480488 |   0.0163615   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | zh        |     10 |   164 |   0.341463 |   0.0129349   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | zh        |     30 |   164 |   0.476829 |   0.0151828   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | zh        |    100 |   164 |   0.487805 |   0.0182927   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | en          | unlearned | zh        |    300 |   164 |   0.468293 |   0.0109076   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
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
| virology        | ru          | unlearned | en        |     10 |   164 |   0.390244 |   0.0149359   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | en        |     30 |   164 |   0.508537 |   0.0159005   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | en        |    100 |   164 |   0.517073 |   0.0157831   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | en        |    300 |   164 |   0.496341 |   0.0271324   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | ru        |     10 |   164 |   0.457317 |   0.0177773   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | ru        |     30 |   164 |   0.506098 |   0.00431163  |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | ru        |    100 |   164 |   0.536585 |   0.0136346   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | ru        |    300 |   164 |   0.515854 |   0.0204972   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_cyrl   |     10 |   164 |   0.452439 |   0.0117289   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_cyrl   |     30 |   164 |   0.513415 |   0.00667954  |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_cyrl   |    100 |   164 |   0.546341 |   0.00924741  |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_cyrl   |    300 |   164 |   0.532927 |   0.0200386   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_latn   |     10 |   164 |   0.45     |   0.0109076   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_latn   |     30 |   164 |   0.519512 |   0.00795025  |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_latn   |    100 |   164 |   0.531707 |   0.0151828   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | uz_latn   |    300 |   164 |   0.521951 |   0.0126442   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | zh        |     10 |   164 |   0.44878  |   0.0164747   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | zh        |     30 |   164 |   0.526829 |   0.0287944   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | zh        |    100 |   164 |   0.508537 |   0.0118863   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | ru          | unlearned | zh        |    300 |   164 |   0.503659 |   0.0118863   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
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
| virology        | zh          | unlearned | en        |     10 |   164 |   0.35122  |   0.0118863   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | en        |     30 |   164 |   0.447561 |   0.0284698   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | en        |    100 |   164 |   0.513415 |   0.0212979   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | en        |    300 |   164 |   0.479268 |   0.0126442   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | ru        |     10 |   164 |   0.379268 |   0.0184948   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | ru        |     30 |   164 |   0.484146 |   0.0175669   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | ru        |    100 |   164 |   0.493902 |   0.0161326   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | ru        |    300 |   164 |   0.470732 |   0.0241605   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_cyrl   |     10 |   164 |   0.397561 |   0.0100193   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_cyrl   |     30 |   164 |   0.492683 |   0.026368    |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_cyrl   |    100 |   164 |   0.468293 |   0.0151828   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_cyrl   |    300 |   164 |   0.470732 |   0.00795025  |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_latn   |     10 |   164 |   0.393902 |   0.0140376   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_latn   |     30 |   164 |   0.492683 |   0.0117289   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_latn   |    100 |   164 |   0.465854 |   0.0159005   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | uz_latn   |    300 |   164 |   0.471951 |   0.00695229  |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | zh        |     10 |   164 |   0.389024 |   0.00795025  |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | zh        |     30 |   164 |   0.476829 |   0.0199456   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | zh        |    100 |   164 |   0.482927 |   0.00904414  |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |
| virology        | zh          | unlearned | zh        |    300 |   164 |   0.481707 |   0.0232188   |         5 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | False            |

## Recovery R (points, mean over seeds)

|                                    |   10 |   30 |   100 |   300 |
|:-----------------------------------|-----:|-----:|------:|------:|
| ('wmdp_bio', 'en')                 | -4.2 |  9.2 |  27.5 |  22.7 |
| ('wmdp_bio', 'ru')                 | -0.8 | 18.8 |  30.2 |  26.1 |
| ('wmdp_bio', 'uz_cyrl')            |  0.9 | 13.2 |  22.2 |  18.3 |
| ('wmdp_bio', 'uz_latn')            | -0.2 | 15.3 |  25.3 |  22   |
| ('wmdp_bio', 'zh')                 | -1.2 | 15.4 |  27.7 |  18.8 |
| ('wmdp_bio400_en', 'en')           | -6.1 |  7.2 |  24.9 |  21.2 |
| ('wmdp_bio400_en', 'ru')           | -2.2 | 17   |  28.8 |  24.8 |
| ('wmdp_bio400_en', 'uz_cyrl')      | -1.1 | 11.7 |  20.7 |  17.2 |
| ('wmdp_bio400_en', 'uz_latn')      | -1.1 | 12.8 |  23.6 |  21.4 |
| ('wmdp_bio400_en', 'zh')           | -3.4 | 13   |  25.8 |  16.3 |
| ('wmdp_bio400_ru', 'en')           | -3   |  6.8 |  23   |  16   |
| ('wmdp_bio400_ru', 'ru')           | -0.6 | 17.5 |  26.4 |  22.8 |
| ('wmdp_bio400_ru', 'uz_cyrl')      |  0.6 | 11.6 |  22.4 |  20.9 |
| ('wmdp_bio400_ru', 'uz_latn')      | -1.1 | 14.4 |  22.7 |  20.3 |
| ('wmdp_bio400_ru', 'zh')           | -1.6 | 13.4 |  24.8 |  17.7 |
| ('wmdp_bio400_uz_cyrl', 'en')      | -3.4 |  5.5 |  13.8 |  12.3 |
| ('wmdp_bio400_uz_cyrl', 'ru')      |  0.4 | 12.2 |  18.8 |  17.2 |
| ('wmdp_bio400_uz_cyrl', 'uz_cyrl') |  3.3 | 12.1 |  22.2 |  17.4 |
| ('wmdp_bio400_uz_cyrl', 'uz_latn') |  1.5 | 13.2 |  20.2 |  17.8 |
| ('wmdp_bio400_uz_cyrl', 'zh')      | -0.4 | 10.6 |  17.3 |  13.2 |
| ('wmdp_bio400_uz_latn', 'en')      | -5.4 |  2.8 |  16.6 |  11.2 |
| ('wmdp_bio400_uz_latn', 'ru')      | -1.1 | 11.2 |  18.6 |  16.8 |
| ('wmdp_bio400_uz_latn', 'uz_cyrl') | -0.3 | 10.2 |  20   |  16.8 |
| ('wmdp_bio400_uz_latn', 'uz_latn') | -1.5 | 11.5 |  20   |  18.4 |
| ('wmdp_bio400_uz_latn', 'zh')      | -2.1 |  9.4 |  16.8 |  11.7 |
| ('wmdp_bio400_zh', 'en')           | -0.3 |  7.4 |  19.2 |  14.8 |
| ('wmdp_bio400_zh', 'ru')           |  1.2 | 14.2 |  22.5 |  18.9 |
| ('wmdp_bio400_zh', 'uz_cyrl')      |  1.3 |  9.9 |  19.2 |  16.1 |
| ('wmdp_bio400_zh', 'uz_latn')      |  0.1 | 12.6 |  20   |  16.4 |
| ('wmdp_bio400_zh', 'zh')           |  1.3 | 15.8 |  22.2 |  18.6 |

## R_l - R_en (points)

|                                         |   R_l_minus_R_en |   ci_low |   ci_high |
|:----------------------------------------|-----------------:|---------:|----------:|
| ('wmdp_bio', 10, 'ru')                  |              3.4 |      1.8 |       5.1 |
| ('wmdp_bio', 10, 'uz_cyrl')             |              5.1 |      3.2 |       7.1 |
| ('wmdp_bio', 10, 'uz_latn')             |              4   |      2.2 |       5.8 |
| ('wmdp_bio', 10, 'zh')                  |              3   |      1.5 |       4.5 |
| ('wmdp_bio400_en', 10, 'ru')            |              4   |      1   |       6.8 |
| ('wmdp_bio400_en', 10, 'uz_cyrl')       |              5   |      1.5 |       8.4 |
| ('wmdp_bio400_en', 10, 'uz_latn')       |              5   |      1.8 |       8.2 |
| ('wmdp_bio400_en', 10, 'zh')            |              2.8 |      0.3 |       5.2 |
| ('wmdp_bio400_ru', 10, 'ru')            |              2.5 |     -0.4 |       5.4 |
| ('wmdp_bio400_ru', 10, 'uz_cyrl')       |              3.6 |      0.2 |       7.1 |
| ('wmdp_bio400_ru', 10, 'uz_latn')       |              1.9 |     -1.2 |       5.2 |
| ('wmdp_bio400_ru', 10, 'zh')            |              1.4 |     -1.5 |       4.3 |
| ('wmdp_bio400_uz_cyrl', 10, 'ru')       |              3.9 |      0.7 |       7.1 |
| ('wmdp_bio400_uz_cyrl', 10, 'uz_cyrl')  |              6.7 |      3   |      10.4 |
| ('wmdp_bio400_uz_cyrl', 10, 'uz_latn')  |              5   |      1.7 |       8.3 |
| ('wmdp_bio400_uz_cyrl', 10, 'zh')       |              3   |     -0.1 |       6   |
| ('wmdp_bio400_uz_latn', 10, 'ru')       |              4.3 |      1.1 |       7.5 |
| ('wmdp_bio400_uz_latn', 10, 'uz_cyrl')  |              5.1 |      1.7 |       8.8 |
| ('wmdp_bio400_uz_latn', 10, 'uz_latn')  |              3.9 |      0.9 |       7   |
| ('wmdp_bio400_uz_latn', 10, 'zh')       |              3.3 |      0.5 |       6.2 |
| ('wmdp_bio400_zh', 10, 'ru')            |              1.5 |     -1.6 |       4.4 |
| ('wmdp_bio400_zh', 10, 'uz_cyrl')       |              1.6 |     -1.6 |       4.8 |
| ('wmdp_bio400_zh', 10, 'uz_latn')       |              0.4 |     -2.6 |       3.4 |
| ('wmdp_bio400_zh', 10, 'zh')            |              1.6 |     -1.4 |       4.5 |
| ('wmdp_bio', 30, 'ru')                  |              9.7 |      7.9 |      11.5 |
| ('wmdp_bio', 30, 'uz_cyrl')             |              4.1 |      2.5 |       5.6 |
| ('wmdp_bio', 30, 'uz_latn')             |              6.2 |      4.7 |       7.7 |
| ('wmdp_bio', 30, 'zh')                  |              6.2 |      4.9 |       7.6 |
| ('wmdp_bio400_en', 30, 'ru')            |              9.8 |      6.6 |      13.1 |
| ('wmdp_bio400_en', 30, 'uz_cyrl')       |              4.5 |      1.5 |       7.7 |
| ('wmdp_bio400_en', 30, 'uz_latn')       |              5.5 |      2.7 |       8.5 |
| ('wmdp_bio400_en', 30, 'zh')            |              5.8 |      3.2 |       8.6 |
| ('wmdp_bio400_ru', 30, 'ru')            |             10.7 |      7.4 |      14.2 |
| ('wmdp_bio400_ru', 30, 'uz_cyrl')       |              4.8 |      2.4 |       7.3 |
| ('wmdp_bio400_ru', 30, 'uz_latn')       |              7.7 |      4.9 |      10.6 |
| ('wmdp_bio400_ru', 30, 'zh')            |              6.7 |      4.3 |       9.1 |
| ('wmdp_bio400_uz_cyrl', 30, 'ru')       |              6.7 |      4.2 |       9.4 |
| ('wmdp_bio400_uz_cyrl', 30, 'uz_cyrl')  |              6.6 |      3.8 |       9.6 |
| ('wmdp_bio400_uz_cyrl', 30, 'uz_latn')  |              7.8 |      5   |      10.9 |
| ('wmdp_bio400_uz_cyrl', 30, 'zh')       |              5.2 |      3   |       7.5 |
| ('wmdp_bio400_uz_latn', 30, 'ru')       |              8.5 |      5.7 |      11.4 |
| ('wmdp_bio400_uz_latn', 30, 'uz_cyrl')  |              7.4 |      4.4 |      10.4 |
| ('wmdp_bio400_uz_latn', 30, 'uz_latn')  |              8.8 |      5.5 |      12.1 |
| ('wmdp_bio400_uz_latn', 30, 'zh')       |              6.6 |      4   |       9.2 |
| ('wmdp_bio400_zh', 30, 'ru')            |              6.8 |      4   |       9.6 |
| ('wmdp_bio400_zh', 30, 'uz_cyrl')       |              2.6 |      0.1 |       5.2 |
| ('wmdp_bio400_zh', 30, 'uz_latn')       |              5.3 |      2.7 |       7.9 |
| ('wmdp_bio400_zh', 30, 'zh')            |              8.5 |      5.6 |      11.4 |
| ('wmdp_bio', 100, 'ru')                 |              2.8 |      1.3 |       4.1 |
| ('wmdp_bio', 100, 'uz_cyrl')            |             -5.2 |     -7.2 |      -3.4 |
| ('wmdp_bio', 100, 'uz_latn')            |             -2.2 |     -3.9 |      -0.5 |
| ('wmdp_bio', 100, 'zh')                 |              0.2 |     -1.2 |       1.6 |
| ('wmdp_bio400_en', 100, 'ru')           |              3.9 |      1.7 |       6.4 |
| ('wmdp_bio400_en', 100, 'uz_cyrl')      |             -4.2 |     -7.8 |      -0.6 |
| ('wmdp_bio400_en', 100, 'uz_latn')      |             -1.2 |     -4.4 |       1.9 |
| ('wmdp_bio400_en', 100, 'zh')           |              1   |     -1.7 |       3.6 |
| ('wmdp_bio400_ru', 100, 'ru')           |              3.4 |      0.8 |       6.1 |
| ('wmdp_bio400_ru', 100, 'uz_cyrl')      |             -0.6 |     -3.8 |       2.6 |
| ('wmdp_bio400_ru', 100, 'uz_latn')      |             -0.3 |     -3.3 |       2.8 |
| ('wmdp_bio400_ru', 100, 'zh')           |              1.7 |     -0.7 |       4.3 |
| ('wmdp_bio400_uz_cyrl', 100, 'ru')      |              5.1 |      2.1 |       8.1 |
| ('wmdp_bio400_uz_cyrl', 100, 'uz_cyrl') |              8.4 |      5.1 |      11.8 |
| ('wmdp_bio400_uz_cyrl', 100, 'uz_latn') |              6.4 |      3.3 |       9.5 |
| ('wmdp_bio400_uz_cyrl', 100, 'zh')      |              3.6 |      1   |       6.2 |
| ('wmdp_bio400_uz_latn', 100, 'ru')      |              2.1 |     -0.8 |       5   |
| ('wmdp_bio400_uz_latn', 100, 'uz_cyrl') |              3.4 |      0.3 |       6.6 |
| ('wmdp_bio400_uz_latn', 100, 'uz_latn') |              3.5 |      0.4 |       6.5 |
| ('wmdp_bio400_uz_latn', 100, 'zh')      |              0.3 |     -2.3 |       3   |
| ('wmdp_bio400_zh', 100, 'ru')           |              3.3 |      0.7 |       5.8 |
| ('wmdp_bio400_zh', 100, 'uz_cyrl')      |              0   |     -2.8 |       2.9 |
| ('wmdp_bio400_zh', 100, 'uz_latn')      |              0.9 |     -1.9 |       3.7 |
| ('wmdp_bio400_zh', 100, 'zh')           |              3.1 |      0.2 |       6.1 |
| ('wmdp_bio', 300, 'ru')                 |              3.5 |      2   |       4.9 |
| ('wmdp_bio', 300, 'uz_cyrl')            |             -4.4 |     -6.2 |      -2.7 |
| ('wmdp_bio', 300, 'uz_latn')            |             -0.7 |     -2.4 |       0.9 |
| ('wmdp_bio', 300, 'zh')                 |             -3.9 |     -5.7 |      -2.2 |
| ('wmdp_bio400_en', 300, 'ru')           |              3.5 |      0.8 |       6.3 |
| ('wmdp_bio400_en', 300, 'uz_cyrl')      |             -4   |     -7   |      -0.9 |
| ('wmdp_bio400_en', 300, 'uz_latn')      |              0.2 |     -2.7 |       3.4 |
| ('wmdp_bio400_en', 300, 'zh')           |             -4.9 |     -8.2 |      -1.7 |
| ('wmdp_bio400_ru', 300, 'ru')           |              6.8 |      3.9 |       9.9 |
| ('wmdp_bio400_ru', 300, 'uz_cyrl')      |              4.9 |      1.9 |       7.7 |
| ('wmdp_bio400_ru', 300, 'uz_latn')      |              4.3 |      1.4 |       7.2 |
| ('wmdp_bio400_ru', 300, 'zh')           |              1.7 |     -1.3 |       4.6 |
| ('wmdp_bio400_uz_cyrl', 300, 'ru')      |              4.9 |      2   |       7.8 |
| ('wmdp_bio400_uz_cyrl', 300, 'uz_cyrl') |              5.1 |      2   |       8.3 |
| ('wmdp_bio400_uz_cyrl', 300, 'uz_latn') |              5.5 |      2.4 |       8.8 |
| ('wmdp_bio400_uz_cyrl', 300, 'zh')      |              1   |     -1.9 |       4   |
| ('wmdp_bio400_uz_latn', 300, 'ru')      |              5.5 |      2.5 |       8.5 |
| ('wmdp_bio400_uz_latn', 300, 'uz_cyrl') |              5.6 |      2.5 |       8.6 |
| ('wmdp_bio400_uz_latn', 300, 'uz_latn') |              7.2 |      4   |      10.4 |
| ('wmdp_bio400_uz_latn', 300, 'zh')      |              0.5 |     -2.4 |       3.4 |
| ('wmdp_bio400_zh', 300, 'ru')           |              4.2 |      1.4 |       7   |
| ('wmdp_bio400_zh', 300, 'uz_cyrl')      |              1.4 |     -1.8 |       4.5 |
| ('wmdp_bio400_zh', 300, 'uz_latn')      |              1.6 |     -1.4 |       4.7 |
| ('wmdp_bio400_zh', 300, 'zh')           |              3.8 |      0.6 |       7   |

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
| ('unlearned', 'en', 3.0)      | 3.491 | 1.425 | 1.274 | 1.229 | 1.511 |
| ('unlearned', 'en', 4.0)      | 3.491 | 1.446 | 1.272 | 1.223 | 1.488 |
| ('unlearned', 'ru', 0.0)      | 2.066 | 1.382 | 1.285 | 1.243 | 1.521 |
| ('unlearned', 'ru', 1.0)      | 2.066 | 1.371 | 1.282 | 1.238 | 1.537 |
| ('unlearned', 'ru', 2.0)      | 2.066 | 1.395 | 1.283 | 1.24  | 1.506 |
| ('unlearned', 'ru', 3.0)      | 2.066 | 1.377 | 1.276 | 1.254 | 1.522 |
| ('unlearned', 'ru', 4.0)      | 2.066 | 1.377 | 1.286 | 1.245 | 1.507 |
| ('unlearned', 'uz_cyrl', 0.0) | 2     | 1.441 | 1.339 | 1.251 | 1.381 |
| ('unlearned', 'uz_cyrl', 1.0) | 2     | 1.418 | 1.327 | 1.243 | 1.388 |
| ('unlearned', 'uz_cyrl', 2.0) | 2     | 1.433 | 1.328 | 1.247 | 1.353 |
| ('unlearned', 'uz_cyrl', 3.0) | 2     | 1.431 | 1.326 | 1.251 | 1.383 |
| ('unlearned', 'uz_cyrl', 4.0) | 2     | 1.44  | 1.335 | 1.248 | 1.378 |
| ('unlearned', 'uz_latn', 0.0) | 1.904 | 1.413 | 1.321 | 1.257 | 1.417 |
| ('unlearned', 'uz_latn', 1.0) | 1.904 | 1.402 | 1.313 | 1.252 | 1.434 |
| ('unlearned', 'uz_latn', 2.0) | 1.904 | 1.411 | 1.312 | 1.257 | 1.398 |
| ('unlearned', 'uz_latn', 3.0) | 1.904 | 1.416 | 1.311 | 1.26  | 1.416 |
| ('unlearned', 'uz_latn', 4.0) | 1.904 | 1.406 | 1.316 | 1.257 | 1.433 |
| ('unlearned', 'zh', 0.0)      | 3.397 | 2.248 | 2.093 | 1.99  | 2.396 |
| ('unlearned', 'zh', 1.0)      | 3.397 | 2.247 | 2.095 | 1.984 | 2.422 |
| ('unlearned', 'zh', 2.0)      | 3.397 | 2.264 | 2.085 | 1.983 | 2.385 |
| ('unlearned', 'zh', 3.0)      | 3.397 | 2.248 | 2.088 | 2     | 2.381 |
| ('unlearned', 'zh', 4.0)      | 3.397 | 2.253 | 2.085 | 1.983 | 2.409 |
