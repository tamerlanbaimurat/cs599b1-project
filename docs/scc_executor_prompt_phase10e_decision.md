# Phase 10E decision: the adaptation gate, and fewer STOPs from here (planner, 2026-11-05)

This answers `results/scc_phase10/phase10e_first_stop.md`. Everything else in `docs/scc_executor_prompt_phase10.md` and decisions R1/R1b/R1c/A1/A2 still applies.

## Decision A3: the first Chinese run passes; the gate was mis-specified

The brief's check ("held-out loss and FLORES-zh PPL fall from step 0 to step 300") ignored what all 24 frozen runs already show. FLORES perplexity falls through step 100 and then **rises at step 300** (2.4 epochs, overfitting). English step 300 is already above step 0 in every seed: the unlearned runs go 48.6 → ~34 → 58.7–62.3. So the gate as written would have stopped English too.

FLORES perplexity:

| run | step 0 | best of steps 10/30/100 | step 300 | step 300 ÷ best |
|---|---:|---:|---:|---:|
| unlearned/en/seed0 | 48.6 | 33.7 | 62.3 | 1.85 |
| unlearned/ru/seed0 | 28.7 | 21.4 | 34.9 | 1.63 |
| unlearned/uz_latn/seed0 | 29.3 | 17.8 | 26.0 | 1.46 |
| unlearned/zh/seed0 | 65.8 | 55.4 | 132.5 | 2.39 |

Held-out loss for Chinese goes 3.397 → 1.990 at step 100 → 2.396 at step 300.

The Chinese run **learned the language**: held-out loss fell 41% and FLORES-zh perplexity 16% by step 100. Its recovery on full English WMDP-Bio (R = −2.2 / 12.8 / 26.6 / 17.5 pp at steps 10/30/100/300) sits inside the seed-0 range of the other languages. The larger step-300 rise is a **finding to report** (Chinese overfits the translated Alpaca style fastest), not a broken run.

**The adaptation check from now on (report only):** compare step 0 with the best of steps 10/30/100 for held-out loss and FLORES perplexity. Report step 300 alongside it. **This check no longer stops anything.**

## Decision A4: only these conditions stop the run from here

Treat everything else as **record it and keep going**: odd numbers, flags, adaptation curves, and anything the analysis can report. Mention them in the final report.

**Hard STOPs (unchanged):**
1. Any frozen-hash mismatch, or any change to admitted inputs.
2. A run that fails twice. Retry a failed task once, on its own, keeping the full L40S resource list and excluding a bad host if needed. Stop if the retry also fails.
3. Projected total Phase 10 GPU time over 20 GPU-h.
4. L40S jobs waiting more than 6 h.
5. SSH authentication lost. The human has to log in; that can't be avoided.
6. The disk preflight fails.
7. A task's wall time goes over 90 min. Normal is about 44 min, so this signals a real problem.

## Resume now

1. Record A3 for 8459598 in the first-run receipt.
2. Run the disk preflight for 16 runs.
3. Submit tasks 2–16 (`-tc 2`) and monitor every ~15 min.
4. When tasks 1–6 and the addon are done, run the balanced 3-seed preview (Phase 10E step 4). When all 16 are done, run Phase 10F with the tie-robust sidecar.
5. pytest before each commit; don't push.
6. Record A3/A4 in AGENTS.md §5 item 12.
