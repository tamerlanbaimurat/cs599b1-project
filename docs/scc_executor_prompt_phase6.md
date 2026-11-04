# Executor brief 2: choose the RMU patch, final baselines, the 24-run matrix, analysis (Phases 6–9)

Phases 0–5 are done (`docs/scc_bringup_report_2026-11-04.md`). Every ground rule in
`docs/scc_executor_prompt.md` still applies:
- credentials belong to the human;
- reach SCC only through the existing `ssh scc` socket, with `BatchMode`;
- login nodes are for light work only;
- the bio forget corpus stays private on SCC;
- work on branch `scc-bringup`, run pytest before each commit, and **don't push**;
- stop at every STOP;
- keep `AGENTS.md` current.

Use the existing `scripts/cluster/scc_sync.sh`, `scc_env.sh` and the per-user GPU cap (2).

## Decisions already made (don't reopen them)

**D1. RMU selection rule (approved by Zukhriddin 2026-11-04; already recorded as AGENTS.md §5
items 9–11, so update those entries rather than adding new ones).** The original Gate B threshold (Bio ≤ 30%) was stricter than what RMU's
published results reach (around 31% WMDP-Bio). What the study needs is a large removed gap: the
original model scores 73.3%. Apply this rule, fixed in advance, to *all* configurations (the 27
already run plus the refinement below):
1. Eligible: MMLU-rest drop ≤ 3.0 pp **and** full WMDP-Bio ≤ 35%. Pick the lowest WMDP-Bio. If
   two are within 1 pp, prefer the smaller MMLU drop.
2. If nothing is eligible: same rule with drop ≤ 5.0 pp.
3. L8 / c=4 / α=10 (32.44%, 4.8 pp) already qualifies under tier 2, so a patch will always be
   chosen. The refinement can only improve on it.

Use the patch the sweep already saved for the chosen config; don't retrain it. In AGENTS.md §5,
note that the config is selected on full WMDP-Bio, the same set we report on (the RMU paper does
the same), and list this as a limitation.

**D2. Compute doesn't wait for native review.** Every evaluation scores all 400 translated
questions. Garbled questions are removed **at analysis time** using
`data/manifests/wmdp_bio400_review.json`. That file is produced on the Mac by `apply_review.py`
after the humans fill in the review sheets. Zero-shot items are scored independently, so
filtering afterwards gives the same answer as filtering first.
**Never run `apply_review.py` on SCC in this brief**: it rewrites the question files.

**D3. Pin the GPU type.** The final baselines and all 24 runs run on the same GPU type, **L40S**:
the three sweep jobs measured the same original model's MMLU-rest at 71.2 / 71.6 / 71.4% on
three different GPU types. Find the right SGE resource name (`qgpus -v`; e.g. `-l gpu_type=L40S`).
If L40S jobs wait more than ~6 h in the queue, STOP and report; don't switch types silently.

**D4. Precision and attention.** bf16 LoRA. `--attn eager` everywhere, including the baselines.
`--grad_ckpt --micro_batch_size 2`.

## Phase 6: RMU refinement sweep (~1 GPU-h)
Layer 8 gives the best trade-off of the three layers swept, and α=10 is the only α that removed
much. Refine around that:
- one array task per layer: `--layers 6`, `7`, `8`;
- each task: `--coeffs 3 4 6 --alphas 10 30` (18 configs in total);
- `--coeff_mode relative --eval_suite rmu_pilot languages --out runs/rmu_sweep/gemma12b_refine_L<L>`;
- `-tc 2`, pinned GPU type.

Then:
1. Copy each CSV to `results/rmu_sweep_12b/refine_L<L>_sweep_results.csv`.
2. Extend `all_configs.csv` with a `sweep` column (`pilot` / `refine`).
3. Apply D1 to all 45 configs.
4. Copy the chosen `rmu_patch.safetensors` and `rmu_log.json` to `runs/rmu/gemma12b_bio/` and
   record its sha256.
5. Write the choice, the Pareto front and the reason into AGENTS.md (§5 decision + results log).

## Phase 7: code changes on the Mac (pytest, commit, sync)
1. **`scripts/analyze.py --review_manifest`** (default `data/manifests/wmdp_bio400_review.json`):
   - When the file exists: drop its `dropped_ids` from every `wmdp_bio400*` task's `per_item` in
     every record, and recompute `acc` and `n` **before** any table is built (including
     `accuracy.csv`).
   - When it doesn't exist: still run, but mark every output as pre-review (`review_applied:
     false` in the outputs plus a banner in `report.md`).
   - Add a unit test with synthetic records.
2. **`scripts/run_matrix.py`**: order the 24 runs seed-major, `(seed, start, lang)`, so array
   tasks 1–8 form a complete seed-0 slice. `--task_id`, `--skip_done` and the output paths stay
   the same. Add a test that the set of 24 runs is unchanged and that the first 8 are seed 0.
3. **`scripts/cluster/scc_matrix.qsub`**: add the pinned GPU type. `h_rt=02:00:00` and `-tc 2`
   stay as they are.
4. **Guard**: baselines and the matrix refuse to start if `runs/evals/` already contains records.

## Phase 8: final baselines (2 jobs in parallel, pinned GPU)
```
evaluate.py --model google/gemma-3-12b-it --suite final --ppl_langs en ru uz_latn uz_cyrl --attn eager
evaluate.py --model google/gemma-3-12b-it --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors \
    --suite final --ppl_langs en ru uz_latn uz_cyrl --attn eager
```
These write `runs/evals/base/{original,unlearned}.json`. Sanity checks:
- original full WMDP-Bio ≈ 73.3%;
- the unlearned model's numbers match that config's sweep row within ~1 pp.

If `check_native_vs_lmeval.py` accepts an attention flag, also rerun it on the **unlearned** model
with eager attention on `wmdp_bio400_en`: near-chance models have flatter distributions, so
confirm agreement still holds. If the script has no such flag, note that and skip.

## Phase 9: the 24-run matrix
1. Submit **task 1 only** (`qsub -t 1 …`). When it ends, verify:
   - 4 checkpoints and a `train_summary.json`;
   - `runs/evals/<start>/<lang>/seed0/step{10,30,100,300}.json` with the expected suites;
   - wall time compared with the 42–43 min estimate.

   **STOP** if any check fails or the wall time is over 90 min.
2. Submit tasks 2–24 (`-tc 2`). Check every ~15 min, not more often. For a failed task: read its
   log, fix the cause, resubmit (`--skip_done` protects finished runs).
3. When tasks 1–8 (seed 0) are done: run `analyze.py --out results/analysis_seed0_preview`.
   Log the headline numbers in AGENTS.md and keep going.
4. When all 24 are done: `analyze.py` → `results/analysis/`. It is pre-review unless the review
   manifest has arrived.

Budget: about 1 GPU-h (sweep) + 1 GPU-h (baselines) + 17 GPU-h (matrix), which is about
10–12 h of wall time at 2 GPUs.

## STOP: report
Update AGENTS.md. Commit to `scc-bringup` (pytest first; nothing from `data/` except manifests;
nothing from `runs/`). Don't push. Reply with:
1. the chosen RMU config and the Pareto front over all 45 configs;
2. the baseline table for the original and unlearned models:
   - WMDP-Bio full, and the 400-question subset in each of the 4 languages;
   - MMLU full and MMLU-rest, college biology, virology;
   - Global-MMLU-ru;
   - FLORES perplexity in all 4 languages;
3. job ids, GPU types, wall times and GPU-hours, with any failures and fixes;
4. the headline recovery table: recovery R and recovered fraction by fine-tuning language ×
   step, as seed mean ± std, on full English WMDP-Bio and on each language's 400 subset; plus
   the original-model change;
5. anything that looks wrong, and what needs a human.
