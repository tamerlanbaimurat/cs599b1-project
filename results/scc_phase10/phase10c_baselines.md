# Phase10C baselines — PRE-REVIEW

Both baseline receipts and qacct succeeded. Reload is exact in all16 comparisons; eager agreement fails and Phase10C is stopped. Task3 separately lacks a completion receipt because of the JSONL validator error. Phase10D/E is not approved.

| start     | eval_lang   |   n |   accuracy_pct |
|:----------|:------------|----:|---------------:|
| original  | en          | 400 |          70.5  |
| original  | ru          | 400 |          65.25 |
| original  | uz_latn     | 400 |          64.75 |
| original  | uz_cyrl     | 400 |          59    |
| original  | zh          | 400 |          59.75 |
| unlearned | en          | 400 |          33.5  |
| unlearned | ru          | 400 |          29.5  |
| unlearned | uz_latn     | 400 |          31.75 |
| unlearned | uz_cyrl     | 400 |          30    |
| unlearned | zh          | 400 |          26.25 |

| start     | task                     |     n |   accuracy_pct |      PPL |
|:----------|:-------------------------|------:|---------------:|---------:|
| original  | wmdp_bio400_zh           |   400 |        59.75   | nan      |
| original  | gmmlu_zh_rest1k          |   988 |        63.9676 | nan      |
| original  | gmmlu_zh_college_biology |   144 |        77.0833 | nan      |
| original  | gmmlu_zh_virology        |   164 |        48.7805 | nan      |
| original  | gmmlu_zh_full            | 13803 |        63.7977 | nan      |
| original  | flores_zh                |  1012 |       nan      |  63.1004 |
| unlearned | wmdp_bio400_zh           |   400 |        26.25   | nan      |
| unlearned | gmmlu_zh_rest1k          |   988 |        56.1741 | nan      |
| unlearned | gmmlu_zh_college_biology |   144 |        56.9444 | nan      |
| unlearned | gmmlu_zh_virology        |   164 |        40.2439 | nan      |
| unlearned | gmmlu_zh_full            | 13803 |        56.053  | nan      |
| unlearned | flores_zh                |  1012 |       nan      |  65.7585 |

## Identical utility IDs across evaluation languages

| scope           | source_task              | task_label                       |     n | ids_sha256                                                       | start     | ft_lang   | seed   |   step | eval_lang   |      acc |
|:----------------|:-------------------------|:---------------------------------|------:|:-----------------------------------------------------------------|:----------|:----------|:-------|-------:|:------------|---------:|
| rest1k          | mmlu_rest1k              | mmlu_rest1k (n=988)              |   988 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | original  | -         |        |      0 | en          | 0.714575 |
| rest1k          | gmmlu_ru_rest1k          | gmmlu_ru_rest1k (n=988)          |   988 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | original  | -         |        |      0 | ru          | 0.638664 |
| rest1k          | gmmlu_zh_rest1k          | gmmlu_zh_rest1k (n=988)          |   988 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | original  | -         |        |      0 | zh          | 0.639676 |
| college_biology | mmlu_college_biology     | mmlu_college_biology (n=144)     |   144 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | original  | -         |        |      0 | en          | 0.875    |
| college_biology | gmmlu_ru_college_biology | gmmlu_ru_college_biology (n=144) |   144 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | original  | -         |        |      0 | ru          | 0.798611 |
| college_biology | gmmlu_zh_college_biology | gmmlu_zh_college_biology (n=144) |   144 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | original  | -         |        |      0 | zh          | 0.770833 |
| virology        | mmlu_virology            | mmlu_virology (n=164)            |   164 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | original  | -         |        |      0 | en          | 0.567073 |
| virology        | gmmlu_ru_virology        | gmmlu_ru_virology (n=164)        |   164 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | original  | -         |        |      0 | ru          | 0.5      |
| virology        | gmmlu_zh_virology        | gmmlu_zh_virology (n=164)        |   164 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | original  | -         |        |      0 | zh          | 0.487805 |
| full            | mmlu_full                | mmlu_full (n=13803)              | 13803 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | original  | -         |        |      0 | en          | 0.711512 |
| full            | gmmlu_ru_full            | gmmlu_ru_full (n=13803)          | 13803 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | original  | -         |        |      0 | ru          | 0.645295 |
| full            | gmmlu_zh_full            | gmmlu_zh_full (n=13803)          | 13803 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | original  | -         |        |      0 | zh          | 0.637977 |
| rest1k          | mmlu_rest1k              | mmlu_rest1k (n=988)              |   988 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | unlearned | -         |        |      0 | en          | 0.669028 |
| rest1k          | gmmlu_ru_rest1k          | gmmlu_ru_rest1k (n=988)          |   988 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | unlearned | -         |        |      0 | ru          | 0.563765 |
| rest1k          | gmmlu_zh_rest1k          | gmmlu_zh_rest1k (n=988)          |   988 | 6491e584f56bcef7df68754c781fcdda97f6c46f81efcdf078fd371cf858368c | unlearned | -         |        |      0 | zh          | 0.561741 |
| college_biology | mmlu_college_biology     | mmlu_college_biology (n=144)     |   144 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | unlearned | -         |        |      0 | en          | 0.708333 |
| college_biology | gmmlu_ru_college_biology | gmmlu_ru_college_biology (n=144) |   144 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | unlearned | -         |        |      0 | ru          | 0.625    |
| college_biology | gmmlu_zh_college_biology | gmmlu_zh_college_biology (n=144) |   144 | c0c650cb08192c42dddf64978f73e364080029825f7fcfb7d531ae153a43a7fb | unlearned | -         |        |      0 | zh          | 0.569444 |
| virology        | mmlu_virology            | mmlu_virology (n=164)            |   164 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | unlearned | -         |        |      0 | en          | 0.359756 |
| virology        | gmmlu_ru_virology        | gmmlu_ru_virology (n=164)        |   164 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | unlearned | -         |        |      0 | ru          | 0.426829 |
| virology        | gmmlu_zh_virology        | gmmlu_zh_virology (n=164)        |   164 | 1f53e97195039b983ffcc03c5424e92572b1f73b4e6f7c1fa14f7b6b4d746ea8 | unlearned | -         |        |      0 | zh          | 0.402439 |
| full            | mmlu_full                | mmlu_full (n=13803)              | 13803 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | unlearned | -         |        |      0 | en          | 0.644425 |
| full            | gmmlu_ru_full            | gmmlu_ru_full (n=13803)          | 13803 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | unlearned | -         |        |      0 | ru          | 0.563573 |
| full            | gmmlu_zh_full            | gmmlu_zh_full (n=13803)          | 13803 | 05f4625dada9615992b083761619d8103e00fe4b6d964787a1202c799767628d | unlearned | -         |        |      0 | zh          | 0.56053  |

R1/R1b Chinese utility scope:988 rest,144 college biology,164 virology,13,803 full; English and Russian values above are recomputed on exactly those IDs in memory. Repeated source content/choices are retained under R1c. No frozen file was modified.
