#!/bin/bash
# SLURM job array for the 24 LoRA runs: sbatch scripts/cluster/slurm_matrix.sbatch
#   QLoRA (4-bit base, fits 24 GB GPUs):  sbatch --export=ALL,QUANT=4bit scripts/cluster/slurm_matrix.sbatch
#SBATCH --job-name=xlu_matrix
#SBATCH --array=0-23
#SBATCH --gres=gpu:1
#SBATCH --constraint=a100|h100|l40s|a6000   # bf16 LoRA: any >=40 GB bf16 GPU; QLoRA: 24 GB is enough. Edit for your cluster
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --time=08:00:00
#SBATCH --output=logs/%x.%a.log

set -euo pipefail
mkdir -p logs
MODEL=${MODEL:-google/gemma-3-12b-it}
PATCH=${PATCH:-runs/rmu/gemma12b_bio/rmu_patch.safetensors}
QUANT=${QUANT:-none}                                     # none | 4bit | 8bit
uv run --extra quant python scripts/run_matrix.py --model "$MODEL" --rmu_patch "$PATCH" --quant "$QUANT" \
    --task_id "$SLURM_ARRAY_TASK_ID" --skip_done -- --grad_ckpt --micro_batch_size 2
