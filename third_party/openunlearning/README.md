# Running RMU through OpenUnlearning (optional path)

The proposal says RMU is run through [OpenUnlearning](https://github.com/locuslab/open-unlearning)
(Dorna et al., 2025). The repo also contains an in-repo RMU (`src/xlu/unlearn/rmu.py`) that is a
faithful port of the original WMDP code and runs on CUDA **and** MPS; use it for the pilot sweep.
This folder lets you reproduce the chosen configuration inside OpenUnlearning for the paper.

OpenUnlearning pins its own stack (checked 2026-11: `transformers==5.5.4`, `torch==2.9.1`,
`datasets==3.0.1`, `deepspeed==0.15.4`, `lm-eval==0.4.11`, Python >= 3.11, CUDA + flash-attn),
so give it **its own environment** — it does not run on macOS (deepspeed).

```bash
# 1. clone next to this folder (pin the commit you used in the paper)
git clone https://github.com/locuslab/open-unlearning third_party/open-unlearning
cd third_party/open-unlearning
uv venv --python 3.11 && uv pip install -e ".[lm-eval]"   # separate venv from the project
# 2. our configs
cp -r ../openunlearning/configs/* configs/
# 3. corpora (bio forget corpus needs HF access; never commit it)
cd ../.. && uv run python scripts/export_rmu_corpora.py --forget bio --out third_party/open-unlearning/data/wmdp/wmdp-corpora
# 4. run (fill the PLACEHOLDER values from runs/rmu_sweep/*/sweep_summary.json first)
cd third_party/open-unlearning
python src/train.py --config-name=unlearn.yaml experiment=unlearn/wmdp_bio_gemma3/default task_name=gemma12b_rmu_bio
```

Things to double-check in OpenUnlearning's RMU (`src/trainer/unlearn/rmu.py`):

* The control vector is `torch.rand(1, 1, d)` normalised and scaled by `steering_coeff` (same as the
  reference); `steering_coeff` is absolute, so convert our sweep's "x norm" multiple using
  `runs/rmu_sweep/*/activation_norms.json`.
* The activation loss is a per-sample masked mean over non-padding tokens (BOS included).
* Its stock `trainer/RMU.yaml` trains **all** parameters (`trainable_params_regex: .*`); our
  experiment config restricts it to the three `down_proj` matrices like the original.
