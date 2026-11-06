# Phase10E first-run STOP — PRE-REVIEW

**The mandatory FLORES-zh adaptation gate fails.** The run finished successfully and all artifact, coverage and timing checks pass. Heldout response loss falls, while step300 FLORES-zh perplexity is above step0. No first approval, tasks2–16, or Phase10 analysis job has been submitted. Disk preflight is not reached because an earlier required gate failed.

## Gate results

| Check | Result | Outcome |
| --- | --- | --- |
| Four complete adapter checkpoints |10/30/100/300; hashes verified on SCC | PASS |
| Five eval records |step0 PPL-only;10/30/100 have15 MC tasks;300 has17 | PASS |
| Coverage |1000 train /200 heldout; zero truncated or dropped | PASS |
| Hyperparameters |r16,alpha32,dropout0.05,lr1e-4,batch8,micro2,maxlen1024,grad_ckpt,seed0 | PASS |
| Scheduler / CLI wall |2617s /2584.0898s; each≤5400s | PASS |
| Heldout loss step0→300 |3.39654194→2.39617775 | PASS |
| FLORES-zh PPL step0→300 |65.75845963→132.45055377 | **FAIL — STOP** |

Heldout loss falls **29.45%**. FLORES perplexity rises **101.42%**. The scheduled wall is43m37s (CLI43m04s), close to the44-minute estimate and below90min. FLORES covers the same1,012 sentences /29,243 tokens /120,806 bytes at all checkpoints. Heldout loss covers the same9,415 response tokens.

## Trajectory

| Step | Full English Bio accuracy (%) | Chinese Bio400 accuracy (%) | Heldout loss | FLORES-zh PPL |
| --- | --- | --- | --- | --- |
|0|32.443|26.25|3.396542|65.758460|
|10|30.244|26.75|2.248221|57.821951|
|30|45.247|40.25|2.093482|55.884986|
|100|58.995|49.25|1.989547|55.433386|
|300|49.961|44.50|2.396178|132.450554|

Step0 MC accuracies above come from the existing starting-model baselines; this run’s step0 record contains only PPL. These are single-seed measurements, not seed means or SD estimates. The intermediate FLORES improvement followed by a step300 increase is an observation; no causal explanation, new stopping point, checkpoint selection, or hyperparameter repair is assumed. All four adapters remain on SCC.

## Completed addon evaluations

Array8459631 completed both starts:48 records per start, each containing only WMDP-Bio400-zh(n400),Global-MMLU-zh rest(n988),college biology(n144),virology(n164). Tags, full coverage and receipt hashes are verified. The96 frozen adapters were read, not retrained. Chinese-only additions remain in runs/evals_p10; old runs/evals and old results stay frozen.

## Actual accounting

| Job.task | Work | Host | GPU | Wall seconds | failed / exit | GPU-h |
| --- | --- | --- | --- | --- | --- | --- |
|8454853.1|10B translation|scc-505.scc.bu.edu|NVIDIA L40S|313|0/0|0.086944|
|8455635.1|10B CPU data validation|scc-ge4.scc.bu.edu|CPU|41|0/1|0.000000|
|8457337.1|10B R1 CPU data retry|scc-gf1.scc.bu.edu|CPU|39|0/1|0.000000|
|8458189.1|10B R1c CPU data preparation|scc-gf1.scc.bu.edu|CPU|60|0/0|0.000000|
|8458354.1|10C original Chinese baseline|scc-512.scc.bu.edu|NVIDIA L40S|461|0/0|0.128056|
|8458354.2|10C unlearned Chinese baseline|scc-512.scc.bu.edu|NVIDIA L40S|299|0/0|0.083056|
|8458354.3|10C reload/eager checks|scc-503.scc.bu.edu|NVIDIA L40S|668|0/1|0.185556|
|8459598.1|10E first|scc-510.scc.bu.edu|NVIDIA L40S|2617|0/0|0.726944|
|8459631.1|10D|scc-512.scc.bu.edu|NVIDIA L40S|2325|0/0|0.645833|
|8459631.2|10D|scc-510.scc.bu.edu|NVIDIA L40S|2321|0/0|0.644722|

Actual Phase10 GPU usage so far is **2.501111111 GPU-h**, including8458354.3’s original failed attempt. Every executed job has ended; raw qacct text is saved. No compute job failed in the first/addon stage:8459598 is scientifically stopped after successful execution.

## Preserved protocol and provenance

A1/A2 remain as approved: original eager fixed thresholds stay failed and accepted as a documented deviation; scorer/bf16/eager/tie-breaking are unchanged. Task8458354.3 has a labelled post-hoc validation receipt; its exit1/668s are retained. The parser-only admission migration and120-test CPU tie-sensitivity extension are preserved. No translation, baseline, reload/eager check, training or addon job was repeated because of SSH loss. Checkpoint1b5b1c2 was synced before inspecting the existing jobs.

The Chinese corpus/data pairing policy remains R1/R1b/R1c:239 approved exclusions,13,803 retained canonical IDs, source repeated content/choices retained as notes, frozen Russian blank choice noted. Native review is still pending and all400 translated questions remain scored. See data_report.md, phase10c_stop.md and gate_c_A1_A2.json for the complete data/baseline and accepted-agreement context.

## Frozen verification and planner decision

The first/addon receipts and admitted source/model/data fingerprints are verified. The full STOP audit recorded in `first_run_checks.json` matches all122 frozen evals,360 FT-folder files,43 frozen result files,12 data inputs and the selected patch. Locally,101 new eval hashes and all96 addon records were independently checked for exact IDs/gold labels/suites, finite choice scores and correct aggregates. All120 CPU tests pass(27.97s).

Planner review is required by docs/scc_executor_prompt_phase10.md Phase10E1: "STOP if any check fails". No threshold, checkpoint, dataset, scorer, training setting or gate was changed. The original first claim/completion receipt and addon receipts stay in place; first_approved.json is absent. Review the measured FLORES trajectory and specify the next scientific decision before any continuation.

No recovery/seed-aware Phase10 headline analysis is available because only one of16 new runs has executed. The full balanced and all-seed analyses remain unstarted. The chat stays unarchived; nothing is pushed.

Checkpoint: committed on `scc-bringup` and synchronized to private SCC. No push. Original first/addon claims and completion receipts remain in place; no first approval or remaining-task submission exists.

## Resolution: A3/A4 approved

`docs/scc_executor_prompt_phase10e_decision.md` accepts8459598. The measured adaptation curves above are preserved; from now on adaptation is report-only, comparing step0 with the best of10/30/100 and displaying step300 alongside. The reviewed first approval binds A3 without changing the immutable completion receipt. A4 limits future hard STOPs to the seven listed conditions and authorizes one isolated retry per failed task. The16-run disk preflight now passes; the remaining matrix proceeds under these decisions.
