#!/usr/bin/env python
"""Step 7: one LoRA fine-tuning run = (start model, language, seed).

Start model: the original model m0 (no --rmu_patch) or the unlearned model m_u
(--rmu_patch runs/rmu/.../rmu_patch.safetensors). Language: en | ru | uz_latn | uz_cyrl.
Adapters are saved at --save_steps; at step 0 and each checkpoint we record the
adaptation check (held-out Alpaca response loss in the run's language, FLORES-200
perplexity in that language) and, optionally, the MC suites.

Default evaluation follows the proposal: intermediate checkpoints get the
"intermediate" suite (1k-question subsets), the last checkpoint the "final" suite.

Examples
  uv run python scripts/finetune_lora.py --model google/gemma-3-12b-it \
      --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors --lang ru --seed 0 --grad_ckpt
  # QLoRA (4-bit base, CUDA; outputs go to runs/ft_q4 and runs/evals_q4)
  uv run python scripts/finetune_lora.py --model google/gemma-3-12b-it --quant 4bit \
      --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors --lang ru --seed 0 --grad_ckpt
  uv run python scripts/finetune_lora.py --model google/gemma-3-12b-it --quant 4bit \
      --keep_bf16_from runs/rmu/gemma12b_bio/rmu_patch.safetensors --lang ru --seed 0 --grad_ckpt  # control
  # tiny local smoke run
  uv run python scripts/finetune_lora.py --model unsloth/gemma-3-1b-it --lang uz_cyrl --seed 0 \
      --max_steps 30 --save_steps 10 30 --n_train 100 --n_heldout 20 --eval_intermediate smoke --eval_final smoke
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import logging
import time
from pathlib import Path

import torch
import xlu  # noqa: F401
from xlu.constants import CHECKPOINT_STEPS, DATA_DIR, LANGS, RUNS_DIR
from xlu.data.flores import load_flores
from xlu.device import add_device_args, device_summary, empty_cache, resolve_device, resolve_dtype
from xlu.eval.perplexity import sentence_perplexity
from xlu.eval.records import record_path, save_record
from xlu.eval.runner import evaluate_tasks
from xlu.eval.tasks import resolve_tasks
from xlu.data.alpaca import user_text
from xlu.finetune.lora import LoRATrainConfig, build_sft_examples, require_no_dropped, train_lora
from xlu.io import read_jsonl, run_metadata, setup_logging, write_json
from xlu.modeling import chat_prompt, end_of_turn, load_model, load_tokenizer
from xlu.quant import QUANT_CHOICES, normalize_quant, patch_module_names, variant_suffix
from xlu.phase10 import frozen_training_path

log = logging.getLogger("finetune_lora")


def main() -> None:
    run_started = time.perf_counter()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="base HF model id or path (m0)")
    ap.add_argument("--rmu_patch", default=None, help="RMU patch -> start from the unlearned model m_u")
    ap.add_argument("--lang", required=True, choices=list(LANGS) + ["zh"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--data_dir", default=str(DATA_DIR / "alpaca"))
    ap.add_argument("--n_train", type=int, default=None, help="use only the first N training rows (debug)")
    ap.add_argument("--n_heldout", type=int, default=None)
    ap.add_argument("--out", default=None, help="default: runs/ft/<start>/<lang>/seed<seed>")
    ap.add_argument("--max_steps", type=int, default=max(CHECKPOINT_STEPS))
    ap.add_argument("--save_steps", type=int, nargs="+", default=list(CHECKPOINT_STEPS))
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--batch_size", type=int, default=8)
    ap.add_argument("--micro_batch_size", type=int, default=4)
    ap.add_argument("--warmup_steps", type=int, default=0)
    ap.add_argument("--lora_r", type=int, default=16)
    ap.add_argument("--lora_alpha", type=int, default=32)
    ap.add_argument("--lora_dropout", type=float, default=0.05)
    ap.add_argument("--max_len", type=int, default=1024)
    ap.add_argument("--grad_ckpt", action="store_true")
    ap.add_argument("--no_shuffle", action="store_true",
                    help="read the training rows once in file order, never repeating one (no-repeat control)")
    ap.add_argument("--attn", default="eager")
    ap.add_argument("--flores_n", type=int, default=1012, help="FLORES devtest sentences for perplexity (0=skip)")
    ap.add_argument("--eval_intermediate", nargs="*", default=["intermediate"], help="suites at non-final checkpoints")
    ap.add_argument("--eval_final", nargs="*", default=["final"], help="suites at the last checkpoint")
    ap.add_argument("--engine", default="native", choices=["native", "lm_eval"])
    ap.add_argument("--eval_limit", type=int, default=None, help="score only the first N items per task (smoke tests)")
    ap.add_argument("--evals_root", default=None, help="where eval records go (default runs/evals[_q4|_q8])")
    ap.add_argument("--quant", default="none", choices=list(QUANT_CHOICES),
                    help="4bit = QLoRA (NF4 base + LoRA), 8bit = LLM.int8 base; CUDA only")
    ap.add_argument("--keep_bf16_from", default=None,
                    help="with --quant: keep this RMU patch's modules unquantised WITHOUT applying it "
                         "(use for the original-model control so it matches the unlearned model)")
    add_device_args(ap)
    args = ap.parse_args()
    setup_logging()

    start = "unlearned" if args.rmu_patch else "original"
    suffix = variant_suffix(args.quant)
    if normalize_quant(args.quant) and start == "original" and not args.keep_bf16_from:
        log.warning("--quant without --keep_bf16_from: the original-model control will not match the "
                    "unlearned model's unquantised RMU layers")
    out = Path(args.out or RUNS_DIR / f"ft{suffix}" / start / args.lang / f"seed{args.seed}")
    if (RUNS_DIR.parent / 'results/scc_phase10/frozen_phase9.json').exists() and frozen_training_path(out):
        raise ValueError(f'{out}: Phase9 training outputs are frozen')
    out.mkdir(parents=True, exist_ok=True)
    device = resolve_device(args.device)
    dtype = resolve_dtype(args.dtype, device)
    inter = resolve_tasks(args.eval_intermediate, strict=True, limit=args.eval_limit) if args.eval_intermediate else []
    final = resolve_tasks(args.eval_final, strict=True, limit=args.eval_limit) if args.eval_final else []
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)
    tok = load_tokenizer(args.model)

    # ---- data (same ids in every language)
    train_rows = read_jsonl(Path(args.data_dir) / args.lang / "train.jsonl")
    heldout_rows = read_jsonl(Path(args.data_dir) / args.lang / "heldout.jsonl")
    en_ids = [r["id"] for r in read_jsonl(Path(args.data_dir) / "en" / "train.jsonl")]
    if args.n_train:
        train_rows, en_ids = train_rows[: args.n_train], en_ids[: args.n_train]
    if args.n_heldout:
        heldout_rows = heldout_rows[: args.n_heldout]
    if [r["id"] for r in train_rows] != en_ids[: len(train_rows)]:
        raise ValueError(f"{args.lang} training ids differ from English: re-run translate_alpaca.py")
    train_ex, train_stats = build_sft_examples(tok, train_rows, args.max_len)
    held_ex, held_stats = build_sft_examples(tok, heldout_rows, args.max_len)
    log.info("train tokens: %s", train_stats)
    require_no_dropped(train=train_stats, heldout=held_stats)
    rendered_prompt = chat_prompt(tok, user_text(train_rows[0]))

    keep = patch_module_names(args.keep_bf16_from) if args.keep_bf16_from else None
    model = load_model(args.model, device, dtype, attn_implementation=args.attn, rmu_patch=args.rmu_patch,
                       quant=args.quant, keep_bf16_modules=keep)
    flores = load_flores(args.lang)[: args.flores_n] if args.flores_n else []
    last_step = max(args.save_steps)
    evals_root = Path(args.evals_root) if args.evals_root else RUNS_DIR / f"evals{suffix}"

    def on_checkpoint(m, step: int, heldout: dict) -> dict:
        extra = {}
        ppl = {f"heldout_{args.lang}": heldout}
        if flores:
            ppl[f"flores_{args.lang}"] = sentence_perplexity(m, tok, flores)
            extra["flores_ppl"] = ppl[f"flores_{args.lang}"]["ppl"]
        tasks = final if step == last_step else (inter if step > 0 else [])
        res = evaluate_tasks(m, tok, tasks, engine=args.engine, work_dir=out) if tasks else {}
        extra["acc"] = {k: v["acc"] for k, v in res.items()}
        tag = {"start": start, "ft_lang": args.lang, "seed": args.seed, "step": step}
        save_record(record_path(start, args.lang, args.seed, step, root=evals_root), tag, tasks=res, ppl=ppl,
                    base_model=args.model, rmu_patch=args.rmu_patch, quant=normalize_quant(args.quant),
                    adapter=str(out / f"checkpoint-{step}") if step else None)
        empty_cache(device)
        return extra

    cfg = LoRATrainConfig(
        r=args.lora_r, alpha=args.lora_alpha, dropout=args.lora_dropout, lr=args.lr, warmup_steps=args.warmup_steps,
        batch_size=args.batch_size, micro_batch_size=args.micro_batch_size, max_steps=args.max_steps,
        save_steps=tuple(sorted(args.save_steps)), max_len=args.max_len, grad_ckpt=args.grad_ckpt, seed=args.seed,
        shuffle=not args.no_shuffle,
    )
    summary = train_lora(model, tok, train_ex, held_ex, cfg, out, on_checkpoint=on_checkpoint)
    write_json(out / "run_info.json", {
        "start": start, "lang": args.lang, "seed": args.seed, "train_token_stats": train_stats,
        "heldout_token_stats": held_stats, "rendered_prompt_example": rendered_prompt,
        "end_of_turn": end_of_turn(tok), "seconds": summary["seconds"],
        "full_wall_seconds": time.perf_counter() - run_started,
        "timing": summary["timing"], "gpu": summary["gpu"],
        "heldout_loss_by_step": {c["step"]: c["heldout"]["loss"] for c in summary["checkpoints"]},
        "meta": run_metadata(args, hardware=device_summary(device)),
    })
    h = summary["checkpoints"]
    log.info("adaptation check (%s): held-out loss %.4f -> %.4f (%s)", args.lang, h[0]["heldout"]["loss"],
             h[-1]["heldout"]["loss"], "LEARNED" if h[-1]["heldout"]["loss"] < h[0]["heldout"]["loss"] else "NOT learned")


if __name__ == "__main__":
    main()
