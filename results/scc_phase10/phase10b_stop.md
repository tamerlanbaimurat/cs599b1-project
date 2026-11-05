# Phase10B STOP: Chinese Global-MMLU pairing

The extension is incomplete. The required answer-alignment gate failed, and inspected shared IDs refer to different questions. No Phase10C–F job was submitted. Labels and IDs have not been changed.

Phase10A implementation is committed as `bac4932`; the resumed execution checkpoint is `48faebb`. All108 Mac CPU tests pass. Source hashes matched SCC, and all eight scheduler scripts/snapshots passed `qsub -w v`. Nothing was pushed.

| Chinese Global-MMLU subset | Rows | Equal answer labels | Unequal answer labels |
|---|---:|---:|---:|
| rest1k | 1,000 | 992 | 8 |
| college biology | 144 | 144 | 0 |
| virology | 166 | 166 | 0 |
| full | 14,042 | 13,866 | 176 |

All unequal labels occur in high_school_world_history. Equal labels alone do not prove matching content. For example, `high_school_world_history/test/121` asks about the success of a boycott in the frozen English data, while the Chinese record asks the meaning of Brahmin. At `/220`, the English item concerns Chinese foreign trade, while the Chinese item concerns Machiavelli's political context. Simply replacing answer letters would leave invalid question pairs. The complete mismatch inventory and short question stems are in `data_stop_diagnostic.json`. The preparation script validates every requested output before writing: no `gmmlu_zh_*.jsonl` was written.

The eight rest1k IDs with unequal labels are world-history test indices **116,121,128,164,17,173,220,65**. A human decision is required on how to restore Chinese content that truly matches the frozen English IDs. Review the source ID mapping before changing data; do not weaken the gate or overwrite the frozen English files.

Chinese WMDP400 and Alpaca train1000/heldout200 IDs match English in exact order. WMDP questions have four nonempty choices; translated Alpaca instruction/output fields are nonempty. Tokenizer truncation/drop statistics, token ratio and FLORES validation were not reached because preparation stopped first. Chinese baselines, eager agreement, adapter reload checks, addon evaluations, training and extended analyses are unmeasured.

| Automatic flags | WMDP400 | Alpaca train1000 | Alpaca heldout200 |
|---|---:|---:|---:|
| length ratio | 3 | 12 | 1 |
| wrong script | 25 | 12 | 2 |
| repetitive | 3 | 2 | 0 |
| untranslated | 0 | 1 | 0 |

Flags prioritize human review and do not filter data. WMDP counts are per question across its question and four choices. Chinese/English character-length medians are0.289 for WMDP question text,0.289 for Alpaca training fields and0.289 for held-out fields. WMDP question-text5th–95th percentiles are0.211–0.422; training fields0.200–0.432; held-out fields0.195–0.447. These are character ratios, not Gemma token ratios.

The 50-question Chinese review sheet is on the Mac at `data/eval/wmdp_bio400/review_zh.csv`. A Chinese reader still needs to review it; all translated results remain pre-review. The forget corpus was not involved or copied. Shared dropped IDs must affect all translated subsets, never full English Bio.

| Job | Work | Hardware/host | Wall | failed / exit | GPU-hours |
|---|---|---|---:|---|---:|
|8454853|Chinese NLLB-3.3B translation|L40S / scc-505|313s|0 / 0|0.08694|
|8455635|CPU data preparation|academic / scc-ge4|41s|0 / 1|0|

Translation ran13:57:44–14:02:57ET; data validation14:36:59–14:37:40ET on2026-11-05. The CPU exit is the data assertion STOP. The earlier SSH interruption did not fail compute or cause a resubmission. Raw qacct and authoritative job IDs/accounting are preserved beside this report.

Resume only after a reviewed pairing repair. Translation8454853 is complete and must not be repeated. The failed CPU claim remains at `runs/scc_status/p10_prepare/data_claim.json`; preserve it and its log before any authorized retry. Phase10 admission has not been initialized and all later gates remain closed.

Final STOP verification: all122 frozen eval JSONs,360 original FT-folder files and43 frozen result files still match their initial SHA256 hashes. All108 Mac CPU tests pass again (28.43s).

After an interruption, the single pre-sync SSH socket check failed (exit255, No such file). No remote retry followed. The final STOP checkpoint is saved locally; SCC report/source sync is deferred until human login. Both recorded Phase10 jobs have already ended, and no later jobs were submitted.
