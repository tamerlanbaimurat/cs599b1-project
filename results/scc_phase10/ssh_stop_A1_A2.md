# SSH STOP after approved A1/A2 resume

Authentication failure was recorded2026-11-05 18:43ET after one scheduled BatchMode SSH call exited255:
`Permission denied (publickey,keyboard-interactive,hostbased)`.
No retry, reconnect, repeat socket check, or subsequent remote call was made.
This is an access failure; it does not imply an SCC compute failure.

## Last confirmed work

- **8459598**, Phase10E task1 only, unlearned/zh/seed0: running on L40S/scc-510 since2026-11-05 18:16:54ET; observed18:19:42ET. Model weights loaded; first run folder exists. No completion had been observed.
- **8459631.1–2**, Phase10D addon: queued at18:19:42ET. Each evaluates48 frozen adapters on the four Chinese tasks.
- Both use the audited L40S/bf16/eager scripts, omp4,2h,tc2,excluding501. Jobs continue independently of this chat's SSH access.
- **No tasks2–16 or Phase10 analysis job has been submitted.** Do not repeat first/addon jobs on resume; inspect scheduler, qacct and existing claims/receipts first.

## A1/A2 work completed before access loss

- A1 accepts the original failed fixed thresholds as a documented deviation: eager agreement96.00% en/94.25% zh; accuracy gaps0.75/1.25pp; planner McNemar p0.51/0.27. The native scorer, precision and tie-breaking are unchanged.
- A2 parser-only repair plus U+0085/U+2028/U+2029 regression cases passed. Admission migration changes exactly the guard hash5a01733d→d8b9ad5a, retaining128 other input hashes. Original receipt9eac8147 is archived byte-for-byte; migrated receipt isd87fecfd.
- All122 frozen evals,360 FT-folder files,43 results,12 final data inputs and the selected patch were reverified. `a2_migration_receipt.json` contains the complete diff/hashes.
- Preserved8458354.3 outputs were validated post hoc under A2, without rerunning inference. Its original exit1/668s remain in accounting. `gate_c_A1_A2.json` explicitly preserves the failed fixed thresholds while authorizing the A1 exception.
- CPU-only tie sensitivity and A2-aware analysis sidecars are committed/synced outside admitted inference-source paths, with their own hashes to bind in analysis receipts. They compute1/k exact-top-tie credit, tie counts, and headline R/fractions using corresponding robust base gaps. The original admitted analysis cannot accept task3's failed scheduler exit; the sidecar accepts only that explicitly labelled, migration-bound exception.
-120/120 Mac tests passed before commit054f97b. Earlier repair commits662c0d2 and37a83a2 are also synced. Nothing was pushed. Guarded inputs matched after sidecar sync; CPU qsub validation passed.
- Completed Phase10 accounting remains0.483611111 GPU-h. Current running/addon costs are unknown until accounting is retrieved. Do not treat completed-only usage as the final total.

## Resume

Human must run `ssh scc` and complete authentication. After confirmation, check the socket once with BatchMode, inspect8459598/8459631 and their receipts/accounting, and resume the latest actual phase. Never resubmit due to access loss.

Before remaining tasks2–16, verify the first task's four checkpoints, five eval records, summary/info, zero truncation/drop, falling heldout loss and FLORES-zh PPL, scheduler and CLI wall≤90min; then measure disk with16 runs and approve-first. Continue15-minute monitoring, budget/queue STOP rules, balanced/final immutable CPU analyses and tie sensitivity. Human native review is still pending.

Latest STOP updates are local; syncing them is deferred until access is restored. The chat remains unarchived. The old Phases6–9 heartbeat was already removed; no new job-tracking automation was created.

Final local STOP verification:120/120 CPU tests passed in39.88s. All122 local frozen eval hashes and43 frozen result hashes match; latest complete SCC adapter/data/patch audit was during A2 migration. This final STOP checkpoint is committed locally; private SCC sync is deferred until human login.

## Access restored; later adaptation STOP

Human login restored access; a single BatchMode check succeeded(master12374). Checkpoint1b5b1c2 was synced before inspection. Existing8459598 and8459631.1–2 all ended exit0 without resubmission. The first run then failed the required step300 FLORES-zh adaptation gate; see `phase10e_first_stop.md`. No remaining tasks were submitted.
