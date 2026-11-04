#!/bin/bash
# Source from a job submitted from the checkout root. Contains no credentials.
set -euo pipefail
umask 077
export PATH="$HOME/.local/bin:$PATH"
export SCC_USER_ROOT="${SCC_USER_ROOT:-/projectnb/cs599b1/projects/${USER:?USER must be set}/xlu_private}"
mkdir -p "$SCC_USER_ROOT"
chmod 700 "$SCC_USER_ROOT"
cd "${SGE_O_WORKDIR:-$PWD}"
test -f scripts/cluster/scc_env.sh || { echo 'Submit from the project checkout root.' >&2; exit 1; }
expected_checkout="$(cd "$SCC_USER_ROOT" && pwd -P)/cs599b1-project"
test "$(pwd -P)" = "$expected_checkout" || { echo "Checkout must be $expected_checkout" >&2; exit 1; }
# Keep both Hub downloads and prepared datasets inside private data/; this includes the gated corpus.
export HF_HOME="$expected_checkout/data/hf"
export HF_HUB_CACHE="$HF_HOME/hub" HF_DATASETS_CACHE="$HF_HOME/datasets"
export HF_TOKEN_PATH="$HOME/.cache/huggingface/token"
export UV_CACHE_DIR="$SCC_USER_ROOT/uv-cache"
export UV_PYTHON_INSTALL_DIR="$SCC_USER_ROOT/uv-python"
export XDG_CACHE_HOME="$SCC_USER_ROOT/xdg-cache"
export TORCH_HOME="$SCC_USER_ROOT/torch-cache"
export TORCH_EXTENSIONS_DIR="$SCC_USER_ROOT/torch-extensions"
export TRITON_CACHE_DIR="$SCC_USER_ROOT/triton-cache"
export MPLCONFIGDIR="$SCC_USER_ROOT/matplotlib"
export UV_NO_SYNC=1 PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false
mkdir -p "$HF_HOME" "$UV_CACHE_DIR" "$UV_PYTHON_INSTALL_DIR" "$XDG_CACHE_HOME" \
    "$TORCH_HOME" "$TORCH_EXTENSIONS_DIR" "$TRITON_CACHE_DIR" "$MPLCONFIGDIR"
