# Phase10 A4 SSH STOP — 2026-11-06 01:17 ET

A4 hard condition5: the scheduled BatchMode observation exited255 at06:17:16Z /01:17:16 ET: `mux_client_request_session: read from master failed: Broken pipe`, followed by `Permission denied (publickey,keyboard-interactive,hostbased)`.

No retry, reconnect or remote call occurred afterward. This is a transport/authentication loss, not evidence of a compute failure. SCC jobs continue independently; no job was resubmitted.

Last successful scheduler observation:06:01:57Z /01:01:57 ET:

- 7/16 matrix runs verified, including8465128 task7 (unlearned/en/seed3),2730s scheduler/2688.03s CLI,exit0/failed0.
- 8465128.8 (unlearned/ru/seed3) running L40S/scc-502 since00:32:55 ET.
- 8465128.9 (unlearned/uz_latn/seed3) running L40S/scc-505 since00:39:04 ET.
- 8465128.10–16 queued behind tc2. Current states and any later completions are unknown.
- Actual completed Phase10 GPU time6.892222h; last forecast14.152222h, below20h. No new failed task or retry had been observed.

Balanced CPU preview8469003 is complete and independently verified:190s on academic/scc-ge4,exit0/failed0,zero GPUs. Immutable128 new JSONs merge with122 frozen records into152 model records;39 output hashes match. All10 plots were inspected. See[balanced_preview.md](balanced_preview.md),[balanced_audit.json](balanced_audit.json) and[balanced_bootstrap_spotcheck.json](balanced_bootstrap_spotcheck.json). Chinese full-Bio R at100/300 is27.60±1.15/18.62±1.03pp (3seeds). Native review is still pending; results are PRE-REVIEW. No final all-seed analysis job has been submitted.

Checkpoint11bd1ba and its small audit results were synced before the outage. The fresh STOP state/accounting and subsequent local commit must be synced after human login. Local submissions.json/job_accounting.json are authoritative; do not overwrite them with stale SCC copies.

Resume: human runs `ssh scc` and confirms login. Do one BatchMode control-socket check, sync the STOP checkpoint, inspect8465128 scheduler/qacct/claims/receipts without resubmitting anything, and continue under A4. Preserve first8459598, addons8459631, remaining8465128 and balanced8469003. Do not repeat translation, baselines, addons, completed matrix work or balanced analysis. No push; chat remains unarchived.

Local verification at this STOP:127/127 CPU tests passed in30.65s. Fresh STOP checkpoint committed locally; SCC sync deferred until authentication is restored.
