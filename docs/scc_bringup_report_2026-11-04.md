# SCC bring-up report — 2026-11-04

Phase 0 setup is ready. Execution is waiting at the brief's required human HF-login step.
No model weights, forget corpus, or GPU workloads have been downloaded or run in this session.
No jobs were submitted; the job numbers printed by `qsub -w v` are validation identifiers,
not submitted workload IDs. Existing unrelated held jobs were left alone.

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
   explicit CUDA for model work, and `uv run --no-sync`. Phase jobs do not chain into later gates.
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

## Queues and provisional resource choice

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
| Phase 1 data / smoke | 2 h each | CPU / 24 GB | — |
| Phase 2 translation | 24 h | 24 GB | — |
| Phase 3 Gate A + agreement | 24 h | 48 GB | — |
| Phase 4 RMU sweep | 12 h/task | 48 GB | 2 |
| Phase 5 Gate C | 12 h/task | 48 GB | 2 |
| Phase 6+ matrix template (not authorized to run) | 8 h/task | 48 GB | 2 |

All walltimes are conservative placeholders, not measured throughput estimates.
Gate C uses smoke evaluations; extrapolating it alone cannot establish the time for a full
`final` suite. A full-suite timing sample or explicit task/token-cost estimate remains necessary
before finalizing the Phase 6+ walltime request.

## Gate status

| Gate | Required results | Status |
|---|---|---|
| A | en / ru / uz_latn / uz_cyrl WMDP-Bio400 accuracy | Not run; waiting for HF login and Phase 0–2 |
| Agreement | per-item agreement and accuracy difference on 2 tasks | Not run |
| B | 27 RMU configurations, utility drops, 2–3 candidates | Not run; bio-corpus access unverified |
| C | loss 0→10→30, relative English drop, FLORES, time/memory | Not run |

No GPU type, driver, CUDA availability, peak memory, or job walltime has been measured yet.
No scientific claims or RMU configuration choices follow from the setup checks.

## Required human step and resume

The executor brief says: “Never type passwords, Duo codes or HF tokens” and “Wait for them to
confirm.” The token was absent from the expected private-home path when checked. The human
must run this in their SCC terminal, enter their read token, and confirm completion:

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
Once login is confirmed, verify actual access and submit Phase 0 download / GPU-check jobs
from the workdir, then continue the brief's phase order. Check qstat at most every five minutes.
Do not pre-submit dependent work past a STOP or select an RMU patch.

## Review and analysis limitations

Native review is still needed for 50 questions in each translated language. Final baseline
and checkpoint evaluations must run **after** `apply_review.py`, in clean output roots:
`analyze.py` does not filter existing records to reviewed IDs, and `save_record` merges tasks
with pre-existing records. Also verify identical retained/truncated training IDs across
languages before the matrix; current tokenization can independently omit overlength prompts.
Cross-language seed-average analysis also needs explicit ID/seed coverage checks before use.

The local checkout remains the source of truth. Changes are on `scc-bringup`; no push is authorized.
