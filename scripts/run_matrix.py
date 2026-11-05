#!/usr/bin/env python
"""Run (or print) the core design: 4 languages x 2 starting models x 3 seeds = 24 LoRA runs.

Each run is scripts/finetune_lora.py with identical hyperparameters. Use --task_id with a
cluster job array (one run per array task, ids 0..23), or run everything sequentially.

With --quant 4bit every run is QLoRA; the original-model runs automatically get
--keep_bf16_from <rmu_patch> so both starting models keep the same layers unquantised, and
outputs go to runs/ft_q4 + runs/evals_q4 (never mixed with bf16 results).

Examples
  uv run python scripts/run_matrix.py --model google/gemma-3-12b-it \
      --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors --dry_run
  uv run python scripts/run_matrix.py ... --task_id $SGE_TASK_ID_ZERO_BASED -- --grad_ckpt
  uv run python scripts/run_matrix.py ... --quant 4bit -- --grad_ckpt           # QLoRA
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import itertools
import shlex
import subprocess
import sys
from pathlib import Path

from xlu.constants import LANGS, RUNS_DIR, SEEDS
from xlu.quant import QUANT_CHOICES, normalize_quant, variant_suffix
from xlu.phase10 import phase10_runs

SCRIPT = Path(__file__).resolve().parent / "finetune_lora.py"


def matrix(starts, langs, seeds) -> list[tuple[str, str, int]]:
    return [(start, lang, seed) for seed, start, lang in itertools.product(seeds, starts, langs)]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--rmu_patch", required=True)
    ap.add_argument("--starts", nargs="+", default=["unlearned", "original"])
    ap.add_argument("--langs", nargs="+", default=list(LANGS))
    ap.add_argument("--seeds", type=int, nargs="+", default=list(SEEDS))
    ap.add_argument("--plan", choices=("default", "phase10"), default="default",
                    help="phase10 uses the fixed authorized 16-run order")
    ap.add_argument("--task_id", type=int, default=None, help="run only this index of the matrix (job arrays)")
    ap.add_argument("--skip_done", action="store_true", help="skip runs whose train_summary.json exists")
    ap.add_argument("--dry_run", action="store_true")
    ap.add_argument("--quant", default="none", choices=list(QUANT_CHOICES), help="4bit = QLoRA for every run (CUDA)")
    ap.add_argument("extra", nargs=argparse.REMAINDER, help="args after -- are passed to finetune_lora.py")
    args = ap.parse_args()
    extra = [a for a in args.extra if a != "--"]
    quant = normalize_quant(args.quant)

    runs = phase10_runs() if args.plan == "phase10" else matrix(args.starts, args.langs, args.seeds)
    if args.task_id is not None:
        runs = [runs[args.task_id]]
    for start, lang, seed in runs:
        out = RUNS_DIR / f"ft{variant_suffix(quant)}" / start / lang / f"seed{seed}"
        if args.skip_done and (out / "train_summary.json").exists():
            print(f"skip {start}/{lang}/seed{seed} (done)")
            continue
        cmd = [sys.executable, str(SCRIPT), "--model", args.model, "--lang", lang, "--seed", str(seed), "--out", str(out)]
        if start == "unlearned":
            cmd += ["--rmu_patch", args.rmu_patch]
        if quant:
            cmd += ["--quant", quant]
            if start == "original":
                cmd += ["--keep_bf16_from", args.rmu_patch]
        cmd += extra
        print(shlex.join(cmd), flush=True)
        if not args.dry_run:
            subprocess.run(cmd, check=True)
    if args.task_id is None:
        print(f"{len(runs)} runs")


if __name__ == "__main__":
    main()
