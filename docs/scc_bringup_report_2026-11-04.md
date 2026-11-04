# SCC bring-up report — 2026-11-04

Execution resumed after the human confirmed HF login. Official Gemma-3-12B and NLLB payload
access checks pass. Bio-corpus access was initially denied, then approved after the human request;
the subsequent protected-payload HEAD passes. Phase 0 GPU check and Phase 1 data verification
passed. CPU model pre-download **8431164** and replacement 1B smoke **8431313** completed.
Scientific gates remain pending.
The remaining pilot was submitted at 10:35 ET: translation 8431676 → Gate A/agreement
8431677 → RMU layer array 8431678 (3 tasks) → Gate C array 8431679 (4 tasks).
Existing unrelated held jobs were left alone. Earlier `qsub -w v` identifiers were validation
identifiers, not submitted workloads.

Smoke job 8431223 was cancelled after an attempted wall-time-only `qalter -l` replaced its
GPU resource list. It was recreated as 8431313 with the entire request explicitly supplied
(30 min, one GPU, capability >=8.0, memory >=24 GB). No usable smoke results were produced
by the cancelled submission. Future resource edits must supply the complete resource list.

## Environment and storage

- SSH: existing ControlMaster verified with `ssh -O check scc`; BatchMode remote commands work.
- Project / ACL: `cs599b1`, user `zfmsai` is included.
- Workdir: `/projectnb/cs599b1/projects/zfmsai/xlu_private/cs599b1-project`.
  The brief's `/projectnb/cs599b1/zfmsai` cannot be created because the class root is read-only.
  The new `xlu_private` parent has mode 2700 (inherited setgid, owner-only access).
  Existing projects and their permissions were not changed.
- `HF_HOME`, Hub downloads, and datasets cache all live in workdir `data/hf/`.
  This deliberately differs from the brief's separate HF directory: both raw and prepared
  forget-corpus files must remain under private `data/`. `HF_TOKEN_PATH` stays
  `$HOME/.cache/huggingface/token`; installed huggingface-hub also derives its stored-token
  path from this home directory. No credential is stored in the scripts.
- `uv 0.12.23`; Python 3.12.15; `uv sync --extra eval --extra quant` succeeded on SCC.
  Installed torch 2.15.0, transformers 5.22.1, peft 0.21.2, datasets 5.1.0,
  lm-eval 0.4.13, bitsandbytes 0.50.2. No CUDA extras selected yet: driver compatibility
  must be measured on an allocated GPU before selecting another torch build.
- Local and SCC CPU tests both pass **67/67** after the source-sync repair.
  All Phase 0–5 CLI help commands and shell syntax checks pass. `qsub -w v` finds a
  suitable queue for the 48 GB, capability >=8.0 GPU-check request without submitting it.

## Corrections made

1. macOS openrsync interpreted the brief's unanchored `data/*` exclusion broadly enough to
   omit `src/xlu/data/*`. SCC tests caught missing-module errors. The root-anchored
   `scripts/cluster/scc_sync.sh` restores those source files while preserving excluded
   remote data, runs, results, and logs. It uses BatchMode SSH and never delete-excluded.
2. All jobs use the actual project, `-cwd`, a pre-existing `logs/`, a shared environment,
   explicit CUDA for model work, and `uv run --no-sync`. Dependent pilot jobs check validated
   prerequisites before model loading. Phase 2/3 atomic completion markers are written only
   after all commands and output validation succeed; the existing smoke artifact is checked
   directly. Markers establish artifact completeness, not scheduler exit status (qacct checked
   separately), and do not enforce scientific thresholds or select an RMU patch.
3. Phase 1 snapshots canonical manifests before regeneration, compares the actual ID lists
   and expected counts, exits nonzero on mismatch, and restores snapshots even on failure.
   Mocked matching/mismatching runs both restored manifests byte-for-byte.
4. Requested evaluation tasks now fail on missing data. Uzbek Cyrillic Alpaca QA is recorded.
5. Gate C now records synchronized train-only seconds, seconds/step, checkpoint evaluation
   and save times, full CLI wall time, GPU name, and peak allocated/reserved CUDA memory.
   GPU measurements remain unverified until a real run. Preprocessing records truncated/dropped IDs.
6. Gated access is checked by HEADing a payload file, rather than trusting public repository
   metadata. This checks permissions without downloading or printing corpus text.
   The GPU-check job also loads all four FLORES devtest sets from the actual public Meta
   tarball used by evaluation; the separate HF FLORES permission probe is not a substitute.
7. Native evaluations now record synchronized per-task time and aggregate input-token counts
   for the throughput estimate. A CPU-only report job can collect all gate artifacts after
   the final adaptation array; it reports missing/incomplete outputs explicitly.

## Queues and provisional resource choice

Measured GPU check (job 8431166): `rp6k@scc-701`, NVIDIA RTX PRO 6000 Blackwell Server Edition,
95 GiB visible memory, driver 610.57.04, torch 2.15.0+cu132 / CUDA 13.2, capability 12.0,
bf16 supported. Exit 0, 80-second walltime. No alternative CUDA wheel is needed for this host.
Actual public FLORES-200 loads successfully (1,012 devtest sentences in each of four variants).

CPU data verification (8431190): `scc-tf1`, exit 0, walltime 64 seconds. All canonical ID lists
match (Alpaca 1,000 train + 200 held-out, WMDP 400, MMLU-rest 1,000), Alpaca kept 31,325,
WMDP total/eligible 1,273/1,113, and Global-MMLU-ru answer alignment 1,000/1,000.

Pre-download (8431164): `scc-pi4`, exit 0, walltime 586 seconds. Cache footprint 42 GB on
project storage (about 3.8 TB free on the project filesystem). Torch/Triton/XDG/Matplotlib
runtime caches also use the private project directory rather than home.

Smoke (8431313): `l40s@scc-510`, exit 0, walltime 71 seconds. The 1B bf16 model scored
19/50 on each of WMDP-Bio400-en and MMLU-rest; native scoring took 3.2 seconds. These small
smoke results are not Gate A or a 12B baseline.

The `qgpus -v` snapshot lists A100 40/80 GB, A40 48 GB, A6000 48 GB, H200 144 GB,
L40/L40S 48 GB, RTX6000 Ada 48 GB, and RTX PRO 6000 96 GB among the hardware.
Listing a GPU does not establish usable queue access or CUDA-wheel compatibility.

The unrestricted shared queues include A40, A100 80 GB, L40S, H200, and RTX PRO 6000.
Their advertised maximum h_rt is 48 hours; resource-quota rules limit each user to two GPUs
and 16 CPU slots across these queues. The public buy-in GPU quota is four, but checked public
queues advertise h_rt 00:01:00; an `ece-pub` 30-minute request fails `qsub -w v`.
Therefore arrays currently use **`-tc 2`**. Three RMU layer tasks can be submitted together,
but at most two will run simultaneously on the usable shared queues.

Provisional recommendation: **bf16 LoRA**, one GPU with `gpu_c=8.0`, `gpu_memory=48G`,
`-pe omp 4`, `-P cs599b1`, `-cwd`, `-j y`, `-o logs/`. This avoids introducing quantization
before the baseline pilot; actual feasibility still requires measured peak memory.
Do not submit the main matrix or adopt QLoRA without the scientific gates and Gate Q if needed.

| Prepared job | h_rt | GPU memory | Array cap |
|---|---:|---:|---:|
| Phase 0 pre-download | 6 h | CPU | — |
| Phase 0 GPU check | 30 min | 48 GB | — |
| Phase 1 data / smoke | 2 h / 30 min | CPU / 24 GB | — |
| Phase 2 translation | 4 h | 24 GB | — |
| Phase 3 Gate A + agreement | 4 h | 48 GB | — |
| Phase 4 RMU sweep | 12 h/task | 48 GB | 2 |
| Phase 5 Gate C | 4 h/task | 48 GB | 2 |
| Phase 6+ matrix template (not authorized to run) | 8 h/task | 48 GB | 2 |

All walltimes are conservative placeholders, not measured throughput estimates.
Gate C uses smoke evaluations; extrapolating it alone cannot establish the time for a full
`final` suite. A full-suite timing sample or explicit task/token-cost estimate remains necessary
before finalizing the Phase 6+ walltime request.

## Gate status

| Gate | Required results | Status |
|---|---|---|
| A | en / ru / uz_latn / uz_cyrl WMDP-Bio400 accuracy | Not run; Phase 0–2 in progress |
| Agreement | per-item agreement and accuracy difference on 2 tasks | Not run |
| B | 27 RMU configurations, utility drops, 2–3 candidates | Not run; bio-corpus access now approved |
| C | loss 0→10→30, relative English drop, FLORES, time/memory | Not run |

GPU/driver/CUDA and check walltimes are measured above. Training peak memory and throughput
are pending. No scientific claims or RMU configuration choices follow from the setup checks.

## Required human step and resume

The human completed the following required login step and confirmed completion. The executor
brief says: “Never type passwords, Duo codes or HF tokens” and “Wait for them to confirm.”
Credentials were never read or printed by the executor:

```bash
cd /projectnb/cs599b1/projects/zfmsai/xlu_private/cs599b1-project
source scripts/cluster/scc_env.sh
mkdir -p "$HOME/.cache/huggingface"
chmod 700 "$HOME/.cache/huggingface"
uv run --no-sync hf auth login
```

Decline Git credential storage. Do not paste the token into chat. Licence acceptance and
bio-corpus access requests belong to the human. The official Gemma ID is the default;
the brief permits the unsloth 12B mirror for pilot phases if official access is unavailable.
Actual official Gemma / NLLB access is now verified and Phase 0 jobs are submitted.
Continue the remaining phases from the workdir. Check qstat at most every five minutes.
Do not pre-submit dependent work past a STOP or select an RMU patch.

## Review and analysis limitations

Native review is still needed for 50 questions in each translated language. Final baseline
and checkpoint evaluations must run **after** `apply_review.py`, in clean output roots:
`analyze.py` does not filter existing records to reviewed IDs, and `save_record` merges tasks
with pre-existing records. Also verify identical retained/truncated training IDs across
languages before the matrix; current tokenization can independently omit overlength prompts.
Cross-language seed-average analysis also needs explicit ID/seed coverage checks before use.

The local checkout remains the source of truth. Changes are on `scc-bringup`; no push is authorized.
