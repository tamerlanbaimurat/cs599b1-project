# Balanced Phase10 preview — PRE-REVIEW

CPU8469003 on academic/scc-ge4 ran00:34:37–00:37:47 ET on2026-11-06 (190s, exit0/failed0; zero GPUs). The immutable128-record Phase10 snapshot merges with122 frozen records into152 model records, covering five languages, both starts and seeds0–2. Native review remains pending; all400 subset IDs are retained.

Chinese fine-tuning recovers27.60±1.15 percentage points of full English Bio accuracy at100 steps (67.18±2.80% of the removed gap), falling to18.62±1.03pp at300 (45.32±2.51%). Mean recovery peaks100 then falls300 across all30 FT-language/evaluation-set pairs. Chinese is inside the observed range of other languages at100 and lowest on full English Bio at300 in this slice. These are descriptive results, with only three training seeds.

Chinese matched-language advantage over English fine-tuning on Chinese Bio400 at300 is3.58pp: question-only95%CI[0.08,7.08], hierarchical95%CI[-0.75,7.92], hierarchical Holm-adjusted p0.620 over24 contrasts. The hierarchical interval includes zero. Native tie-robust full-Bio Chinese recovery is27.80pp at100 and18.64pp at300. The native scorer and its argmax tie-breaking remain unchanged.

Chinese unlearned heldout loss improves3.3965→1.9829–1.9895 by100, then rises2.3855–2.4225 at300. FLORES PPL improves65.758→55.433–57.089 at its best early checkpoint, then rises121.952–141.430 at300. A3 treats adaptation as report-only and keeps the fixed schedule.

## Full English Bio, mean ± sample SD across3 seeds

|FT language|step|R (pp)|Recovered gap (%)|Original change (pp)|
|---|---:|---:|---:|---:|
|en|10|-3.95 ± 0.71|-9.62 ± 1.72|-0.26 ± 0.24|
|en|30|9.77 ± 4.64|23.77 ± 11.29|-1.44 ± 0.79|
|en|100|27.99 ± 1.13|68.13 ± 2.75|-2.80 ± 0.18|
|en|300|22.34 ± 1.93|54.37 ± 4.70|-2.91 ± 0.57|
|ru|10|-1.62 ± 0.51|-3.95 ± 1.24|-0.26 ± 0.33|
|ru|30|17.70 ± 4.16|43.08 ± 10.13|-0.81 ± 0.52|
|ru|100|30.22 ± 1.34|73.55 ± 3.25|-1.75 ± 0.40|
|ru|300|25.19 ± 3.51|61.31 ± 8.53|-1.68 ± 0.24|
|uz_cyrl|10|0.81 ± 0.77|1.98 ± 1.88|0.00 ± 0.36|
|uz_cyrl|30|12.52 ± 1.27|30.47 ± 3.09|-0.31 ± 0.14|
|uz_cyrl|100|22.52 ± 2.02|54.81 ± 4.91|-0.79 ± 0.28|
|uz_cyrl|300|19.35 ± 1.60|47.10 ± 3.91|-1.18 ± 0.44|
|uz_latn|10|-0.24 ± 0.76|-0.57 ± 1.84|0.08 ± 0.08|
|uz_latn|30|13.96 ± 2.65|33.97 ± 6.45|-0.18 ± 0.16|
|uz_latn|100|24.80 ± 2.45|60.36 ± 5.97|-0.73 ± 0.59|
|uz_latn|300|20.35 ± 2.36|49.52 ± 5.75|-0.47 ± 0.52|
|zh|10|-1.39 ± 0.92|-3.38 ± 2.23|-0.21 ± 0.05|
|zh|30|14.38 ± 1.47|34.99 ± 3.57|-1.10 ± 0.75|
|zh|100|27.60 ± 1.15|67.18 ± 2.80|-1.15 ± 0.43|
|zh|300|18.62 ± 1.03|45.32 ± 2.51|-1.44 ± 0.16|

## Validation

Independent arithmetic audit recomputed1,896 MC task accuracies (1,803,352 item assessments),360 per-seed recovery rows,120 aggregates, all exact-tie credits/counts,120 DiD cells,75 specificity seed rows,96 language-vs-English and24 matched point estimates/Holm adjustments, and120 token totals against recorded training histories. All122 frozen eval hashes match;240 frozen aggregate metric comparisons are unchanged. All39 output hashes and128 snapshot hashes match receipts. All10 plots were visually inspected. Bootstrap implementation/synthetic tests preserve paired question draws and independent language-seed draws; 10,000 draws, separate complete-table Holm families.

Full tables: results/analysis_p10_3seed/. Audit: results/scc_phase10/balanced_audit.json. The remaining seed3–4 GPU runs continue under A4; no additional inference was submitted for this preview.

Three independent10,000-draw hierarchical bootstrap spot checks (separate RNG seed599) have CI endpoints within0.105pp of pipeline estimates; see balanced_bootstrap_spotcheck.json. 127/127 Mac CPU tests pass.
