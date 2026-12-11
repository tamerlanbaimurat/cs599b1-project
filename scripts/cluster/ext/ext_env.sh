#!/bin/bash
# Extension (ELM / second-model) environment. Source from a job submitted from the
# *extension* checkout root ($SCC_USER_ROOT/cs599b1-ext). Contains no credentials.
#
# The frozen Phase 6–10 checkout ($SCC_USER_ROOT/cs599b1-project) is never written by the
# extension. Its Hugging Face cache is reused offline (models, gated corpus already cached);
# offline loading may create lock files inside that cache, which no frozen guard hashes.
set -euo pipefail
umask 077
export PATH="$HOME/.local/bin:$PATH"
export SCC_USER_ROOT="${SCC_USER_ROOT:-/projectnb/cs599b1/projects/${USER:?USER must be set}/xlu_private}"
cd "${SGE_O_WORKDIR:-$PWD}"
test -f scripts/cluster/ext/ext_env.sh || { echo 'Submit from the extension checkout root.' >&2; exit 1; }
root="$(cd "$SCC_USER_ROOT" && pwd -P)"
expected_checkout="$root/cs599b1-ext"
test "$(pwd -P)" = "$expected_checkout" || { echo "Extension checkout must be $expected_checkout" >&2; exit 1; }
export XLU_FROZEN_CHECKOUT="$root/cs599b1-project"
test -d "$XLU_FROZEN_CHECKOUT/data/hf/hub" || { echo "frozen HF cache missing" >&2; exit 1; }
export HF_HOME="$XLU_FROZEN_CHECKOUT/data/hf"
export HF_HUB_CACHE="$HF_HOME/hub" HF_DATASETS_CACHE="$HF_HOME/datasets"
export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export UV_CACHE_DIR="$SCC_USER_ROOT/uv-cache"
export UV_PYTHON_INSTALL_DIR="$SCC_USER_ROOT/uv-python"
export XDG_CACHE_HOME="$SCC_USER_ROOT/xdg-cache"
export TORCH_HOME="$SCC_USER_ROOT/torch-cache"
export TORCH_EXTENSIONS_DIR="$SCC_USER_ROOT/torch-extensions"
export TRITON_CACHE_DIR="$SCC_USER_ROOT/triton-cache"
export MPLCONFIGDIR="$SCC_USER_ROOT/matplotlib"
export UV_NO_SYNC=1 PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false
mkdir -p logs runs/ext data/ext
