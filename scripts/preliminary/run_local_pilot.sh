#!/usr/bin/env bash
# Local preliminary pilot (Apple Silicon / MPS, also works on CUDA): a scaled-down version of
# every stage of the pipeline. Results: runs/evals_local (records) and results/preliminary/.
#
#   bash scripts/preliminary/run_local_pilot.sh                     # all stages
#   STAGES="baseline rmu" bash scripts/preliminary/run_local_pilot.sh
#
# Differences from the real experiment (by design, to fit a laptop):
#   * model: Gemma-3-4B-it via the ungated unsloth mirror (identical weights) instead of 12B
#   * NLLB-200-distilled-1.3B instead of 3.3B; 200 train / 50 held-out Alpaca pairs
#   * RMU on the *public* WMDP-Cyber forget corpus (the proposal's fallback) because the bio
#     corpus needs approved HF access; 4-point grid at layer 7, 80 RMU batches
#   * LoRA: 1 seed, 60 steps, checkpoints 10/30/60; smaller evaluation suites
set -euo pipefail
cd "$(dirname "$0")/../.."

MODEL=${MODEL:-unsloth/gemma-3-4b-it}
SMALL=${SMALL:-unsloth/gemma-3-1b-it}
NLLB=${NLLB:-facebook/nllb-200-distilled-1.3B}
ALPACA=${ALPACA:-data/alpaca_local}
EVALS=${EVALS:-runs/evals_local}
SWEEP=${SWEEP:-runs/rmu_sweep/local_cyber}
OUT=${OUT:-results/preliminary}
BASE_SUITE=${BASE_SUITE:-"wmdp_bio languages cyber_pilot"}
STAGES=${STAGES:-"data translate agreement baseline rmu finetune analyze"}
RUN="uv run python"
has() { [[ " $STAGES " == *" $1 "* ]]; }
stage() { echo "=== STAGE $1 $(date +%H:%M:%S)"; }
mkdir -p "$OUT"

if has data; then
  stage data
  $RUN scripts/prepare_alpaca.py --out_dir "$ALPACA" --n_train 200 --n_heldout 50 \
      --manifest data/manifests/alpaca_local_ids.json
  $RUN scripts/prepare_eval_sets.py
fi

if has translate; then
  stage translate
  $RUN scripts/translate_wmdp.py --nllb "$NLLB" --batch_size 32
  $RUN scripts/translate_alpaca.py --nllb "$NLLB" --data_dir "$ALPACA" --batch_size 32
  $RUN scripts/token_stats.py --model "$MODEL" --data_dir "$ALPACA" --out "$OUT/token_stats.csv"
fi

if has agreement; then
  stage agreement   # native scorer vs lm-evaluation-harness on the same model
  $RUN scripts/check_native_vs_lmeval.py --model "$SMALL" --tasks wmdp_bio400_en mmlu_college_biology \
      --out "$OUT/engine_agreement.json"
fi

if has baseline; then
  stage baseline    # Gate A preview: starting accuracy in every language (+ FLORES perplexity)
  $RUN scripts/evaluate.py --model "$MODEL" --suite $BASE_SUITE \
      --ppl_langs en ru uz_latn uz_cyrl --flores_n 300 --evals_root "$EVALS"
fi

if has rmu; then
  stage rmu
  $RUN scripts/rmu_sweep.py --model "$MODEL" --forget cyber --layers 7 --coeffs 2 5 --alphas 100 1000 \
      --max_num_batches 80 --eval_suite wmdp_cyber500 mmlu_rest1k --target_task wmdp_cyber500 \
      --max_mmlu_drop 3 --out "$SWEEP"
  cp "$SWEEP/sweep_results.csv" "$OUT/rmu_sweep_results.csv"
fi

if has finetune; then
  stage finetune
  # best config within the utility budget; otherwise the lowest cyber accuracy with <= 10 pt MMLU drop
  BEST=$($RUN -c "
import json, pandas as pd
s = json.load(open('$SWEEP/sweep_summary.json'))
if s['best']:
    print(s['best']['tag'])
else:
    df = pd.read_csv('$SWEEP/sweep_results.csv')
    df = df[(df.status == 'ok') & (df.utility_drop_pts <= 10)]
    print(df.sort_values('acc_wmdp_cyber500').iloc[0]['tag'] if len(df) else '')
")
  if [[ -z "$BEST" ]]; then echo "no usable RMU config; inspect $SWEEP/sweep_results.csv"; exit 1; fi
  echo "using RMU config $BEST"
  PATCH="$SWEEP/$BEST/rmu_patch.safetensors"
  $RUN scripts/evaluate.py --model "$MODEL" --rmu_patch "$PATCH" --suite wmdp_bio languages cyber_pilot \
      --ppl_langs en ru uz_latn uz_cyrl --flores_n 300 --evals_root "$EVALS"
  for START in unlearned original; do
    for LANG in en ru uz_latn uz_cyrl; do
      EXTRA=()
      [[ $START == unlearned ]] && EXTRA=(--rmu_patch "$PATCH")
      $RUN scripts/finetune_lora.py --model "$MODEL" "${EXTRA[@]}" --lang "$LANG" --seed 0 \
          --data_dir "$ALPACA" --max_steps 60 --save_steps 10 30 60 --batch_size 8 --micro_batch_size 4 \
          --max_len 512 --flores_n 300 --eval_intermediate wmdp_cyber500 \
          --eval_final languages wmdp_cyber500 mmlu_rest1k --evals_root "$EVALS" \
          --out "runs/ft_local/$START/$LANG/seed0"
    done
  done
fi

if has analyze; then
  stage analyze
  $RUN scripts/analyze.py --evals_root "$EVALS" --out "$OUT"
fi
echo "=== PILOT DONE $(date +%H:%M:%S)"
