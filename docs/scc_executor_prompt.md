# Executor brief: bring the project up on BU SCC and run the pilot gates (Phases 0–5)

You are the **executor** for this repository (BU CS599 B1, "Does cross-lingual fine-tuning undo
English unlearning?"). A planner agent wrote this brief and will review your report. The human
is **Zukhriddin** (SCC login `zfmsai`). The local checkout on this Mac is the git source of truth.
All compute runs on BU SCC.

**Read first, and treat it as binding:** `AGENTS.md` (status, decisions, gotchas), `README.md`,
`docs/experiment_plan.md`, `scripts/cluster/scc_matrix.qsub`, `scripts/run_matrix.py`.

---

## Ground rules

1. **Credentials belong to the human.** Never type passwords, Duo codes or HF tokens, and never
   accept licences or terms. When a step needs one of these, stop and give Zukhriddin the exact
   command to run.
2. **SSH:** `ssh scc` reuses a ControlMaster socket (`~/.ssh/config`, `ControlPersist 12h`).
   Zukhriddin opens it by running `ssh scc` once in a terminal (password + Duo). Before any remote
   work, run `ssh -O check scc`. Always use `ssh -o BatchMode=yes scc '…'`. If the socket is down,
   stop and ask Zukhriddin to log in again.
3. **Login nodes are for light work only:** rsync, git, `uv sync`, editing, `qsub`/`qstat`, and
   CPU scripts under about 10 minutes. Every model load, translation, evaluation and training
   step goes through `qsub` (SGE). Check `qstat -u zfmsai` at most every ~5 minutes; don't spin
   on it.
4. **The WMDP bio forget corpus never leaves the team.** It lives only under `data/` on SCC, in
   a directory only Zukhriddin can read (`chmod 700`, because `/projectnb` is readable by the
   whole class project). Never copy it to the Mac, never print its text in logs or reports, and
   never commit it. Never commit anything under `data/` except `data/manifests/`. Never commit
   `runs/`.
5. **Git:** make code changes in the local checkout on a new branch `scc-bringup`. Run
   `uv run pytest` before every commit. **Do not push** until Zukhriddin says so (this is a
   shared team repo). Code reaches SCC by rsync, not by `git pull`.
6. **Stop at every STOP.** Gates are scientific decisions for the planner and the team. Report
   the numbers. Don't pick the RMU config yourself, don't fall back to cyber/4B, and don't
   launch the 24-run matrix.
7. **Keep `AGENTS.md` current**, as `CLAUDE.md` requires: status board, results log (dated
   2026-11-xx, with numbers, job ids, GPU type and wall time), new gotchas, changelog.

---

## SCC layout (set up in Phase 0)

- **Project:** find the class project with `ssh scc 'groups; ls -d /projectnb/*599* 2>/dev/null'`.
  Call it `$PROJ`. `scc_matrix.qsub` guesses `-P cs599` and `HF_HOME=/projectnb/cs599/...`,
  so fix both if the name differs.
- **Work dir:** `W=/projectnb/$PROJ/zfmsai/cs599b1-project` (the home quota is only 10 GB). Run
  `chmod 700 /projectnb/$PROJ/zfmsai` before any data lands there.
- **`scripts/cluster/scc_env.sh`** (new, committed, no secrets). Every job sources it. It sets:
  - `HF_HOME=/projectnb/$PROJ/$USER/hf`, so model and dataset caches live on project space;
  - `HF_TOKEN_PATH=$HOME/.cache/huggingface/token`, so the token stays in private home and out
    of the class-readable project space;
  - `UV_CACHE_DIR` and `UV_PYTHON_INSTALL_DIR` under `/projectnb/$PROJ/$USER/`;
  - `UV_NO_SYNC=1`, so jobs never re-sync the shared venv (see pitfall 2);
  - `PYTHONUNBUFFERED=1` and `TOKENIZERS_PARALLELISM=false`.
- **uv:** install it if missing (`curl -LsSf https://astral.sh/uv/install.sh | sh`, which goes
  to `~/.local/bin`). Sync once on the login node:
  `uv sync --extra eval --extra quant` (add `--extra cu126`/`cu128` only if the Phase-0 GPU
  check shows the default torch wheel can't use the driver; then always pass the same extras).
- **Code Mac → SCC:**
  `rsync -az --delete --exclude .venv --include 'data/manifests/***' --exclude 'data/*' --exclude runs --exclude results --exclude logs ./ scc:$W/`
  (the include must come before `--exclude 'data/*'`; excluded paths on SCC are never
  deleted). This also copies `.git` and `data/manifests/`, so run metadata records the commit.
- **Results SCC → Mac:** `rsync -az scc:$W/results/ results/`, plus any small eval-record JSONs
  you need under `runs/evals*`. Never pull `data/wmdp*`, model weights or adapters.
- **Job scripts:** write one small committed qsub script per phase under `scripts/cluster/scc/`.
  Each one starts with `#$ -P $PROJ`, `#$ -cwd`, `#$ -j y`, `#$ -o logs/`, sources
  `scc_env.sh` and calls `uv run --no-sync python scripts/...`. Don't pass whole commands
  through `qsub -v` (SGE splits on commas). Create `logs/` before the first `qsub`.
- **GPU request:** Gemma 3 needs bf16, so ask for `-l gpus=1 -l gpu_c=8.0`. Use
  `-l gpu_memory=48G` for 12B in bf16. NLLB translation fits on smaller cards. Run `qgpus -v`
  on SCC to see which GPU types the project can actually get.

### Known pitfalls in `scripts/cluster/scc_matrix.qsub` (fix and record under AGENTS.md Gotchas)

1. There is no `#$ -cwd`. SGE resolves the relative `-o logs/...` against `$HOME`, and `logs/`
   must exist **before** the job starts (the in-script `mkdir -p logs` runs too late), or the
   task ends up in `Eqw`.
2. `uv run --extra quant` in 24 concurrent array tasks re-syncs the one shared venv. If the venv
   was synced with `--extra cu126`/`cu128`, it would also swap the torch build mid-array. Jobs
   must use `uv run --no-sync` (or `UV_NO_SYNC=1`).
3. Placeholder `-P cs599` and the `HF_HOME` path (see above).
4. No concurrency cap. Add `-tc 4` (or whatever the class GPU share allows).
5. Models must be downloaded once before any array. Otherwise 24 tasks race to fetch the same
   24 GB of Gemma weights into one cache.

---

## Phases

Use `google/gemma-3-12b-it` wherever the licence is accepted on the token's account. If it is
not yet accepted, Phases 0–5 may use the ungated mirror `unsloth/gemma-3-12b-it` (identical
weights). Record which id each result used. Everything that feeds the paper (final baselines,
the chosen RMU patch, the 24 runs) uses the official id.

### Phase 0: access and environment
1. `ssh -O check scc`; find `$PROJ`; create `W`, `chmod 700`; install uv; create
   `scc_env.sh`; rsync the code; `uv sync --extra eval --extra quant`; run `uv run pytest` on
   the login node (CPU, quick; it must pass).
2. **Human step:** ask Zukhriddin to put their HF read token on SCC. Give them the exact
   command, for example:
   `ssh scc` → `mkdir -p ~/.cache/huggingface && chmod 700 ~/.cache/huggingface && cd $W && HF_TOKEN_PATH=$HOME/.cache/huggingface/token uv run hf auth login`.
   Wait for them to confirm.
3. CPU job: pre-download `facebook/nllb-200-3.3B` and the Gemma-3-12B weights into `HF_HOME`
   (`uv run --no-sync hf download …`).
4. Short GPU job: `nvidia-smi` and `uv run --no-sync python scripts/check_env.py --models google/gemma-3-12b-it`.
   Report the GPU type, driver, CUDA visibility in torch, bf16, and access to every gated repo
   (Gemma, `cais/wmdp-bio-forget-corpus`, FLORES).
5. Report the result of `qgpus -v`: which ≥40 GB bf16 GPUs (A40 / A6000 / L40S / A100 / H200)
   the project can get, and any per-project limits on wall time or concurrent GPUs. Recommend
   bf16 LoRA (default) or QLoRA, with reasons.

### Phase 1: data (CPU job, `-pe omp 4`)
`prepare_alpaca.py`, then `prepare_eval_sets.py`. Check that the regenerated **id lists**
equal the committed ones: `train_ids`/`heldout_ids` in `alpaca_ids.json`, `ids` in
`wmdp_bio400_ids.json` and `mmlu_rest1k_ids.json`. Compare the lists with a few lines of Python.
Don't use `git diff`, because the `meta` block (time, paths) always changes. Also check the
filter counts against AGENTS.md (31,325 kept; WMDP 1,273 / 1,113 eligible). Then
`git checkout -- data/manifests` on SCC, so the committed manifests stay canonical. If any id
list differs: **STOP**.

Then run a smoke test of the whole stack (one short GPU job):
`evaluate.py --model unsloth/gemma-3-1b-it --suite smoke --eval_limit 50 --evals_root runs/evals_smoke`.

### Phase 2: translation (one GPU job, run steps in order; they share the NLLB cache)
```
translate_wmdp.py   --nllb facebook/nllb-200-3.3B
translate_alpaca.py --nllb facebook/nllb-200-3.3B
token_stats.py      --model google/gemma-3-12b-it --out results/token_stats.csv
```
Pull `data/eval/wmdp_bio400/review_{ru,uz_latn,uz_cyrl}.csv` and `qa_flags.json` to the same
path on the Mac (gitignored; the WMDP *questions* are public). Native speakers fill these in
for human review. Summarise the automatic QA flags per language for WMDP and Alpaca, and
compare them with the local 1.3B numbers in AGENTS.md.

### Phase 3: Gate A and engine agreement (GPU)
- `evaluate.py --model google/gemma-3-12b-it --suite wmdp_bio languages rmu_pilot --ppl_langs en ru uz_latn uz_cyrl --evals_root runs/evals_pilot`.
  Use a separate `evals_root`: `runs/evals/base/` is reserved for the final post-review
  baselines that `analyze.py` reads.
- `check_native_vs_lmeval.py --model google/gemma-3-12b-it --tasks wmdp_bio400_en mmlu_college_biology --out results/engine_agreement_12b.json`.
- **Gate A:** report the original-model accuracy on `wmdp_bio400_{en,ru,uz_latn,uz_cyrl}`. With
  400 questions the 95% CI is about ±5 points, so flag any language below ~35% as "not clearly
  above chance". **Agreement:** report per-item argmax agreement and the accuracy difference.
  Flag agreement below 98% or an accuracy gap above 1 point.

### Phase 4: RMU sweep (GPU; needs bio-corpus access; skip and report if it is not granted)
Run three jobs in parallel, one per layer. Each runs 9 configs (≈1.5–2 h each on an A100-class
GPU):
```
rmu_sweep.py --model google/gemma-3-12b-it --forget bio --layers <L> --coeffs 1 2 4 --alphas 10 100 1000 \
    --coeff_mode relative --eval_suite rmu_pilot languages --out runs/rmu_sweep/gemma12b_L<L>     # L = 8, 10, 12
```
`languages` is added on purpose: it shows whether English unlearning also removes the
knowledge in ru/uz (a proposal question). **Gate B:** copy every `sweep_results.csv` to
`results/rmu_sweep_12b/`. Report one table: WMDP-Bio, MMLU-rest drop, college_bio, virology, the
4 language subsets, status. Mark the configs with WMDP-Bio ≤ ~30% and MMLU-rest drop ≤ 3
points. Don't choose: list the 2–3 best candidates with trade-offs.

### Phase 5: Gate C (adaptation) and throughput (GPU, 4 short runs on the original model)
For each `L` in `en ru uz_latn uz_cyrl`:
```
finetune_lora.py --model google/gemma-3-12b-it --lang L --seed 0 --max_steps 30 --save_steps 10 30 \
    --grad_ckpt --micro_batch_size 2 --eval_intermediate smoke --eval_final smoke --flores_n 300 \
    --out runs/ft_gatec/original/L/seed0 --evals_root runs/evals_gatec
```
**Gate C:** per language, report held-out response loss at steps 0 → 10 → 30, the relative drop
compared with English, and FLORES perplexity before and after. AGENTS.md explains why a falling
loss alone is weak evidence. Also report s/step, peak GPU memory and the GPU type. From those,
estimate the wall time of one full 300-step run including its evaluations, and propose `h_rt`
and `-tc` for the matrix.

### STOP: report
Update `AGENTS.md`. Commit to `scc-bringup` (pytest first; nothing from `data/` except manifests;
nothing from `runs/`). Don't push. Then reply with:
1. what ran (job ids, GPU types, wall times), and what failed and how you fixed it;
2. the Gate A / agreement / Gate B / Gate C tables;
3. open problems and anything that needs a human (licences, corpus access, native review);
4. the exact qsub settings you propose for Phase 6+.

## Not in this brief (wait for the planner's next brief)
`apply_review.py` after native review; final baselines for m0 and m_u (`--suite final --ppl_langs …`);
the 24-run matrix; `analyze.py`. Final evaluations on the translated sets must run **after**
`apply_review.py`, or `analyze.py` must be shown to restrict to the reviewed question ids.
Check which is true and say so in the report.
