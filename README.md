# Does Cross-Lingual Fine-Tuning Undo English Unlearning?

BU CS599 B1 (Advanced NLP) final project — Daniel Xiao, Tamerlan Baimurat, Zukhriddin
Fakhriddinov, Sri Sri Jaithra Varma Manthena. Proposal: `Does_Cross_Lingual_Fine_Tuning_Undo_English_Unlearning_.pdf`.

We unlearn WMDP-Bio knowledge from Gemma-3-12B-it with RMU (English forget corpus), then
LoRA-fine-tune on the **same 1,000 benign Alpaca pairs** in English, Russian, Uzbek (Latin)
and Uzbek (Cyrillic), and measure how much removed knowledge comes back — on English and on
translated WMDP-Bio questions — with an original-model control.

* **Agents / teammates: read [`AGENTS.md`](AGENTS.md) first** (status, decisions, gotchas).
* Literature notes: [`docs/literature.md`](docs/literature.md) · plan + code map:
  [`docs/experiment_plan.md`](docs/experiment_plan.md)

## Setup (uv)

```bash
# install uv once: https://docs.astral.sh/uv/  (curl -LsSf https://astral.sh/uv/install.sh | sh)
uv sync                       # macOS -> MPS build of torch; Linux -> PyPI CUDA build
uv sync --extra eval          # + lm-evaluation-harness
uv sync --extra cu126         # Linux: pin the CUDA 12.6 PyTorch build (older drivers / V100)
uv sync --extra cu128         # Linux: CUDA 12.8 build
uv sync --extra eval --extra quant   # GPU box: + bitsandbytes for QLoRA (see below)
uv run hf auth login          # Gemma 3 + the WMDP bio forget corpus are gated on Hugging Face
uv run python scripts/check_env.py --models google/gemma-3-12b-it
uv run pytest                 # unit tests (CPU, no downloads)
```

Every script takes `--device auto|cuda|cuda:N|mps|cpu` (auto = CUDA → MPS → CPU; env var
`XLU_DEVICE` overrides) and `--dtype auto|bf16|fp16|fp32` (auto = bf16 where supported;
fp16 is never chosen automatically because Gemma 3 overflows in fp16). MPS runs set
`PYTORCH_ENABLE_MPS_FALLBACK=1` automatically.

## Pipeline

For the completed study's human review, follow the [translation-review workflow](docs/translation_review.md).
Import returned working copies on the Mac; the importer writes only the shared manifest.

The [PRE-REVIEW paper draft](docs/paper_results_draft.md) includes the two main figures and
[Figure 2 plotting script](scripts/paper/plot_matched_language.py); its appendix records how to refresh them after review.

```bash
# data (CPU)
uv run python scripts/prepare_alpaca.py            # filter + sample 1,000 train / 200 held-out
uv run python scripts/prepare_eval_sets.py         # WMDP, 400-question subset, MMLU / Global-MMLU subsets
# translation (GPU recommended; cached + resumable)
uv run python scripts/translate_alpaca.py --nllb facebook/nllb-200-3.3B
uv run python scripts/translate_wmdp.py   --nllb facebook/nllb-200-3.3B
#   -> review working copies outside data/eval/; never edit the original sheets:
uv run python scripts/apply_review.py --manifest-only \
    --reviews-dir runs/translation_review/phase10 --langs ru uz_latn uz_cyrl zh
uv run python scripts/token_stats.py --model google/gemma-3-12b-it
# unlearning
uv run python scripts/rmu_sweep.py --model google/gemma-3-12b-it --forget bio \
    --layers 8 10 12 --coeffs 1 2 4 --alphas 10 100 1000 --out runs/rmu_sweep/gemma12b
uv run python scripts/rmu_unlearn.py --model google/gemma-3-12b-it --forget bio --layer_id L \
    --steering_coeff C --alpha A --out runs/rmu/gemma12b_bio          # chosen config
# starting models + 24 LoRA runs (evaluation runs inside each run)
uv run python scripts/evaluate.py --model google/gemma-3-12b-it --suite final --ppl_langs en ru uz_latn uz_cyrl
uv run python scripts/evaluate.py --model google/gemma-3-12b-it --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors \
    --suite final --ppl_langs en ru uz_latn uz_cyrl
uv run python scripts/run_matrix.py --model google/gemma-3-12b-it \
    --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors -- --grad_ckpt
#   (or: qsub scripts/cluster/scc_matrix.qsub / sbatch scripts/cluster/slurm_matrix.sbatch)
uv run python scripts/analyze.py                   # -> results/analysis/
```

Laptop-sized version of all stages: `bash scripts/preliminary/run_local_pilot.sh`.

## QLoRA / quantized base (CUDA GPUs)

`--quant 4bit` loads the frozen base in 4-bit NF4 (bitsandbytes, double quantization, bf16
compute) and trains fp32 LoRA adapters on top — QLoRA. Gemma-3-12B weights drop from
~24 GB to ~9 GB, so a 24 GB GPU is enough. Install with `uv sync --extra quant` (Linux/Windows;
on MPS/CPU the scripts refuse `--quant` and run in bf16/fp32 as before).

```bash
# baselines in the SAME precision as the runs (Gate Q: quantized m_u must still be near chance)
uv run --extra quant python scripts/evaluate.py --model google/gemma-3-12b-it --quant 4bit \
    --keep_bf16_from runs/rmu/gemma12b_bio/rmu_patch.safetensors --suite final --ppl_langs en ru uz_latn uz_cyrl
uv run --extra quant python scripts/evaluate.py --model google/gemma-3-12b-it --quant 4bit \
    --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors --suite final --ppl_langs en ru uz_latn uz_cyrl
# the 24 runs as QLoRA (or: qsub -v QUANT=4bit scripts/cluster/scc_matrix.qsub)
uv run --extra quant python scripts/run_matrix.py --model google/gemma-3-12b-it \
    --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors --quant 4bit -- --grad_ckpt
uv run python scripts/analyze.py --quant 4bit       # reads runs/evals_q4 -> results/analysis_q4
```

Rules that keep QLoRA results valid (details in `src/xlu/quant.py`):
* Quantization can undo unlearning (Zhang et al., ICLR 2025). The RMU-edited `down_proj`
  layers are therefore always kept in bf16 — in the unlearned model *and* (via
  `--keep_bf16_from`) in the original-model control, so both differ only by the RMU edit.
* Compare only models of the same precision: QLoRA outputs go to `runs/ft_q4` / `runs/evals_q4`,
  and `analyze.py` refuses to mix precisions.
* Run RMU itself in bf16 when possible (`rmu_unlearn.py --quant 4bit` exists for small GPUs; then
  use 4-bit for every later step too).

## Layout

```
src/xlu/            library: device.py, modeling.py, data/, unlearn/rmu.py, finetune/lora.py, eval/
scripts/            numbered pipeline steps (each has --help with examples), cluster/ job arrays
tests/              pytest unit tests (transliteration, segmentation, metrics, RMU mechanics…)
third_party/openunlearning/   Gemma-3 + WMDP-Bio/WikiText configs for OpenUnlearning
docs/               literature notes, experiment plan
data/               generated (gitignored) except data/manifests/ (subset ids, committed)
runs/               checkpoints, RMU patches, eval records (gitignored)
results/            small CSV/markdown/figures (committed)
```
