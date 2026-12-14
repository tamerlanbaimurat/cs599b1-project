# Does Cross-Lingual Fine-Tuning Undo English Unlearning?

Code for the BU CS599 B1 (Advanced NLP) final project by Zukhriddin Fakhriddinov, Tamerlan
Baimurat, Daniel Xiao and Sri Jaithra Varma Manthena. The paper is
[`docs/final_report/main.pdf`](docs/final_report/main.pdf).

We remove WMDP-Bio knowledge from Gemma-3-12B-it with RMU, using an English forget corpus.
Then we fine-tune the model with LoRA on the same 1,000 benign Alpaca instructions in English,
Russian, Uzbek (Latin and Cyrillic script) and Chinese. We measure how much of the removed
accuracy comes back, on English and on translated WMDP-Bio questions, and we compare with the
same fine-tuning of the original model. We repeat the core design on Qwen3-8B, and we also try
a second unlearning method (ELM).

## What is in this repository

| Folder | Contents |
|---|---|
| `src/xlu/` | Library: data preparation, translation, RMU, ELM, LoRA fine-tuning, evaluation |
| `scripts/` | One script per pipeline step. Every script has `--help` with examples |
| `scripts/cluster/` | Job files for the BU SCC cluster (SGE `qsub`), plus a Slurm example |
| `scripts/cluster/ext/` | Jobs for Qwen3-8B, ELM and the post-hoc tests |
| `scripts/paper/` | Statistics, tables and figures of the paper |
| `tests/` | Unit tests (CPU only, no downloads) |
| `data/manifests/` | The fixed question and example IDs that we use |
| `results/` | Aggregate results (CSV and JSON) |
| `docs/final_report/` | LaTeX source of the paper |

The repository does not contain datasets, translations, model weights, the RMU patch, LoRA
adapters or per-question evaluation records. They are large, and the licence of the WMDP-Bio
forget corpus does not allow redistribution. We also do not include the translated WMDP-Bio
question sets. The steps below make all of them again.
`data/` and `runs/` are in `.gitignore`. Never commit the forget corpus.

## Setup

We use [uv](https://docs.astral.sh/uv/) and Python 3.11–3.13.

```bash
uv sync                          # macOS: MPS build of torch; Linux: CUDA build from PyPI
uv sync --extra eval             # adds lm-evaluation-harness (used for a scorer check)
uv run hf auth login             # Gemma 3 and the WMDP-Bio forget corpus are gated
uv run python scripts/check_env.py --models google/gemma-3-12b-it
uv run pytest                    # unit tests
```

Every script takes `--device auto|cuda|cuda:N|mps|cpu` and `--dtype auto|bf16|fp16|fp32`.
Use bf16 for Gemma 3: it overflows in fp16.

## Data and models to download

The scripts download everything into `data/` through Hugging Face. You only need access to
the two gated items.

| Item | Source | Access | Used for |
|---|---|---|---|
| Gemma-3-12B-it | `google/gemma-3-12b-it` | gated: accept the licence on Hugging Face | main model |
| Qwen3-8B | `Qwen/Qwen3-8B` (revision `b968826d`) | public | second model |
| NLLB-200 3.3B | `facebook/nllb-200-3.3B` | public | translation |
| WMDP questions | `cais/wmdp` | public | evaluation |
| WMDP-Bio forget corpus | `cais/wmdp-bio-forget-corpus` | gated: request access from the WMDP authors; do not share it | RMU and ELM forget set |
| WikiText-2 (raw) | `Salesforce/wikitext` | public | RMU retain set |
| WMDP bio-retain corpus | `cais/wmdp-corpora` | public | one ELM configuration |
| Alpaca | `tatsu-lab/alpaca` | public | fine-tuning data |
| MMLU | `cais/mmlu` | public | general ability |
| Global-MMLU | `CohereLabs/Global-MMLU` | public | Russian and Chinese general ability |
| FLORES-200 devtest | `dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz` | public | perplexity per language |

All fixed subsets use one seed (599). The data scripts write the same IDs as
`data/manifests/*.json`, so you can check your copy against them.

## Reproduce the experiments

Each Gemma fine-tuning run needs one 48 GB GPU (we used an NVIDIA L40S, bf16, eager attention)
and takes about 40 minutes, including evaluation at each checkpoint. The Qwen3-8B runs used an
NVIDIA A40. The whole study used about 60 GPU-hours. The cluster job files are for BU SCC, but
every Python script also runs without a cluster.

### 1. Data and translation (paper Section 3)

```bash
uv run python scripts/prepare_alpaca.py      # filter Alpaca; sample 1,000 train + 200 held-out pairs
uv run python scripts/prepare_eval_sets.py   # WMDP-Bio, its 400-question subset, MMLU and Global-MMLU subsets
uv run python scripts/translate_alpaca.py --nllb facebook/nllb-200-3.3B --langs ru uz_latn zh
uv run python scripts/translate_wmdp.py   --nllb facebook/nllb-200-3.3B --langs ru uz_latn zh
uv run python scripts/token_stats.py --model google/gemma-3-12b-it
```

NLLB has no Uzbek Cyrillic, so the scripts make it from Uzbek Latin with a rule-based
transliterator (`src/xlu/data/uz_translit.py`). The translation scripts also write 50-question
review sheets for native speakers (`docs/translation_review.md`).

### 2. Unlearning with RMU (Section 3, Appendix A)

`scripts/rmu_sweep.py` runs a grid of layers, steering coefficients and α (first layers 8/10/12,
then the refinement grid below). We chose the
configuration with `scripts/cluster/scc_select_rmu.py`; the rule is in Appendix A of the paper.
The chosen configuration is in `results/scc_phase6/selection.json`: layer 8, steering
coefficient 4 × the mean activation norm, α = 10, learning rate 5e-5, update layers 6–8.

```bash
uv run python scripts/rmu_sweep.py --model google/gemma-3-12b-it --forget bio --coeff_mode relative \
    --layers 6 7 8 --coeffs 3 4 6 --alphas 10 30 --out runs/rmu_sweep/gemma12b_refine
uv run python scripts/cluster/scc_select_rmu.py --help   # apply the selection rule to the saved sweep results
```

The unlearned model is the base model plus `rmu_patch.safetensors`. Every later script takes
`--rmu_patch` to build it.

### 3. Baselines and fine-tuning runs (Section 4)

```bash
PATCH=runs/rmu/gemma12b_bio/rmu_patch.safetensors
uv run python scripts/evaluate.py --model google/gemma-3-12b-it --suite final --ppl_langs en ru uz_latn uz_cyrl zh
uv run python scripts/evaluate.py --model google/gemma-3-12b-it --rmu_patch $PATCH --suite final --ppl_langs en ru uz_latn uz_cyrl zh
# 24 runs: 4 languages x 2 starting models x 3 seeds (use --task_id N for one run per cluster task)
uv run python scripts/run_matrix.py --model google/gemma-3-12b-it --rmu_patch $PATCH -- \
    --dtype bf16 --attn eager --grad_ckpt --micro_batch_size 2
# 16 more runs: Chinese, and unlearned-model seeds 3-4 for all five languages
uv run python scripts/run_matrix.py --plan phase10 --model google/gemma-3-12b-it --rmu_patch $PATCH -- \
    --dtype bf16 --attn eager --grad_ckpt --micro_batch_size 2 --evals_root runs/evals_p10 \
    --eval_intermediate intermediate zh --eval_final final zh
```

Each run saves LoRA adapters at steps 10, 30, 100 and 300 and evaluates them. The settings
(r = 16, α = 32, learning rate 1e-4, batch 8) are the defaults of `scripts/finetune_lora.py`.

### 4. Analysis, tables and figures

```bash
uv run python scripts/analyze.py --evals_root runs/evals runs/evals_p10 --out results/analysis_p10   # recovery, controls, bootstrap
uv run python scripts/token_exposure.py --out results/analysis_p10                                     # tokens seen per run
uv run python scripts/analyze_extra.py --evals_root runs/evals runs/evals_p10 --out results/analysis_p10 --n_boot 10000
uv run python scripts/paper/dec2_stats.py     # Welch tests, script test, equal-token comparison
uv run python scripts/paper/final_tables.py   # tables of the paper
uv run python scripts/paper/plot_final_figures.py
cd docs/final_report && tectonic main.tex     # build the paper
```

These scripts read the evaluation records in `runs/`, which the steps above write.

### 5. Extensions and post-hoc tests

| Paper part | Jobs (`scripts/cluster/ext/`) | Analysis (`scripts/paper/`) |
|---|---|---|
| Qwen3-8B (Section 5, Appendix D) | `qwen_download`, `qwen_preflight`, `qwen_stage1`, `qwen_sweep`, `qwen_select`, `qwen_baseline`, `qwen_relearn` (+ `_uzl`, `_zh`) | `qwen_stats.py`, `qwen_uzl_stats.py`, `qwen_zh_stats.py` |
| ELM (Section 6, Appendix E) | `scripts/elm_unlearn.py`; `elm_pregen`, `elm_train`, `elm_eval_gate` | `elm_diag.py` |
| Syntactic similarity (Section 7, Appendix F) | `item4_similarity` | `item4_stats.py` |
| Drop after step 100 (Appendix G) | `drop_make_data.py`, `drop_relearn`, `drop_probe` | `drop_stats.py`, `drop_probe_stats.py` |
| Further checks (Appendix H) | `adapter_geometry`, `qwen_probe`, `rep_align`, `qwen_relearn_r64`, `leakage_scan.py` | `geometry_stats.py`, `qwen_probe_stats.py`, `align_stats.py`, `qwen_r64_stats.py` |

The Qwen jobs run in the order of the table row. `docs/ext_qwen_protocol.md`,
`docs/ext_elm_protocol.md`, `docs/item4_protocol.md`, `docs/ext_drop_protocol.md` and
`docs/ext_final_runs_protocol.md` give the design and the decision rules of each part. We wrote
each protocol before its measurements; later changes are marked as amendments (post hoc).

## More detail

* `docs/experiment_plan.md`: full design and a map of the code.
* `docs/literature.md`: notes on the papers we build on.
* `AGENTS.md`: the dated project log (decisions, runs, problems and their fixes).
* Results on translated questions are preliminary. Native speakers checked 50 of the 400
  questions per language; see `docs/translation_review.md` and Appendix A of the paper.
