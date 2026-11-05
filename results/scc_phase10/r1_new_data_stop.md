# R1 retry: answer alignment passes; two Chinese options are missing

Approved R1 is implemented and committed as196a0ef. Its237-ID manifest records dataset revision0e619dbeb34206cd48705a1a0ea7fb21cae09993. The original failed8455635 claim/log/qacct are preserved under `runs/failed_attempts/8455635.p10_prepare/`. Translation8454853 was not repeated and its six output hashes match.

Read-only verification after R1: **13,805/13,805 retained answer labels match English**. All237 excluded IDs belong to high_school_world_history. The intended Chinese task counts remain988/144/166/13,805.

CPU-only retry8457337 exited1/failed0 on academic/scc-gf1 after39s (16:18:57–16:19:36ET,2026-11-05). Preparation stopped before writing any Chinese Global-MMLU file because two retained source rows have a whitespace-only choice D; both English choices are nonempty.

| ID | English D | Current Chinese D | Gold label | Proposed Chinese D for human approval |
|---|---|---|---|---|
|virology/test/4|months|one space|B|月|
|virology/test/102|Native Americans|one space|B|美洲原住民|

The proposal would restore only these two missing fields while retaining all IDs, gold labels, R1 exclusions and item counts. It has **not** been applied: R1 authorizes the world-history exclusion, and this additional data repair needs a reviewed decision. No other retained row has an empty question/choice field in the read-only scan. The dataset cache, English/Russian files and frozen eval records are untouched.

The retry claim/log remain in their original locations to prevent accidental resubmission. Tokenizer truncation/drop, token ratio and FLORES checks were not reached; no Phase10C–F job has been submitted. Phase10 GPU use remains0.08694h, entirely from completed translation8454853. Full diagnostic: `r1_empty_fields_stop.json`.

At this STOP, all111 Mac CPU tests pass (25.66s). All122 frozen eval records,360 original FT-folder files and43 frozen result files again match the initial SHA256 inventory. Both CPU attempts are ended; no Phase10C–F job was submitted.

Superseded by the human R1b decision: do not translate the missing choices. Both source IDs are excluded in a separate manifest group. The proposal above was never applied. R1b scanning then found further duplicate content/choice rows; see r1b_duplicate_stop.md.
