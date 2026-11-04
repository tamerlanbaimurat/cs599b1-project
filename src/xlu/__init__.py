"""xlu: does cross-lingual fine-tuning undo English unlearning?

Package layout
--------------
xlu.device     CUDA / MPS / CPU selection, dtype policy, seeding
xlu.modeling   model + tokenizer loading, decoder-layer lookup, RMU weight patches
xlu.data       Alpaca filtering, NLLB translation, Uzbek transliteration, WMDP/MMLU/FLORES
xlu.unlearn    RMU (Li et al., 2024) re-implementation that runs on CUDA and MPS
xlu.finetune   LoRA fine-tuning loop with fixed checkpoint steps
xlu.eval       multiple-choice scoring (native + lm-eval), perplexity, recovery metrics
"""

import os

# Let MPS fall back to CPU for the rare op it lacks instead of crashing.
os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

__version__ = "0.1.0"
