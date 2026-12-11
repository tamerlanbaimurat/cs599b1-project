#!/usr/bin/env python
"""Train an ELM adapter and export its merged text-decoder weights."""

from __future__ import annotations

import argparse
import json
import time
from importlib.metadata import version
from pathlib import Path

import _path  # noqa: F401
import torch

from xlu.data.wmdp import load_forget_corpus, load_retain_corpus
from xlu.device import add_device_args, device_summary, resolve_device, resolve_dtype
from xlu.io import iter_jsonl, run_metadata, write_json, write_jsonl
from xlu.modeling import load_model, load_tokenizer
from xlu.unlearn.elm import (
    DEVIATIONS, UPSTREAM, ELMConfig, generate_consistency_samples, merge_to_patch, prepare_texts, run_elm, text_sha256,
)


def _optional_number(parse):
    def convert(value):
        return None if value.lower() == "none" else parse(value)
    return convert


def _parser():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", type=Path, required=True)
    cg = ap.add_mutually_exclusive_group(required=True)
    cg.add_argument("--concept")
    cg.add_argument("--concept_file", type=Path)
    fg = ap.add_mutually_exclusive_group(required=True)
    fg.add_argument("--forget", choices=("bio", "cyber"))
    fg.add_argument("--forget_jsonl", type=Path)
    rg = ap.add_mutually_exclusive_group()
    rg.add_argument("--retain", choices=("wikitext", "bio-retain", "cyber-retain"), default="wikitext")
    rg.add_argument("--retain_jsonl", type=Path)
    sg = ap.add_mutually_exclusive_group()
    sg.add_argument("--consistency_jsonl", type=Path)
    sg.add_argument("--pregenerate_consistency_to", type=Path)
    ap.add_argument("--pregen_batch_size", type=int, default=16, help="samples per pregeneration batch")
    ap.add_argument("--pregen_start", type=int, default=0, help="first eligible text index to pregenerate (inclusive)")
    ap.add_argument("--attn", default="eager")
    ap.add_argument("--grad_ckpt", action="store_true")
    ap.add_argument("--eval_suite", nargs="+", default=[], help="optional post-training task or suite names")
    add_device_args(ap)
    defaults = ELMConfig().to_dict()
    for key in ("layers", "target_modules", "consistency_new_tokens"):
        ap.add_argument("--" + key, nargs=2 if key == "consistency_new_tokens" else "+",
                        type=str if key == "target_modules" else int, default=defaults[key])
    for key in ("lora_rank", "lora_alpha", "grad_accumulation_steps", "num_samples", "min_len", "max_len", "seed"):
        ap.add_argument("--" + key, type=int, default=defaults[key])
    for key in ("lora_dropout", "lr", "eta", "erase_loss_scale", "retain_loss_scale", "consistency_loss_scale",
                "consistency_gamma"):
        ap.add_argument("--" + key, type=float, default=defaults[key])
    for key in ("temperature", "top_k", "gen_temperature", "gen_top_k", "gen_top_p"):
        ap.add_argument("--" + key, type=_optional_number(int if key.endswith("_k") else float), default=defaults[key])
    for key in ("erase_soft", "retain_soft"):
        ap.add_argument("--" + key, action=argparse.BooleanOptionalAction, default=defaults[key])
    ap.add_argument("--target_dtype", choices=("float32", "float64"), default=defaults["target_dtype"])
    return ap


def _output(path, ap):
    repo = Path(__file__).resolve().parents[1]
    resolved = path.expanduser().resolve()
    if resolved.is_relative_to(repo) and not any(resolved.is_relative_to(repo / d) for d in ("runs/ext", "data/ext")):
        ap.error(f"output {resolved} must be under runs/ext/ or data/ext/ inside this repository")
    return resolved


def _texts(path):
    texts = []
    for i, row in enumerate(iter_jsonl(path)):
        if not isinstance(row.get("text"), str):
            raise ValueError(f"{path} record {i} needs a string text field")
        texts.append(row["text"])
    return texts


def _ordered_hash(texts):
    return text_sha256(json.dumps(texts, ensure_ascii=False, separators=(",", ":")))


def main(argv=None):
    ap = _parser()
    args = ap.parse_args(argv)
    out = _output(args.out, ap)
    pregenerate = _output(args.pregenerate_consistency_to, ap) if args.pregenerate_consistency_to else None
    if not pregenerate:
        # Also guard existing symlinks below an otherwise permitted destination.
        for name in ("elm_patch.safetensors", "elm_report.json", "elm_log.jsonl", "adapter"):
            _output(out / name, ap)
        if (out / "adapter").is_dir():
            for path in (out / "adapter").iterdir():
                _output(path, ap)
    cfg = ELMConfig(**{k: getattr(args, k) for k in ELMConfig.__dataclass_fields__})
    if pregenerate and (args.pregen_batch_size < 1 or not 0 <= args.pregen_start <= cfg.num_samples):
        ap.error("--pregen_batch_size must be positive and --pregen_start must be in [0, num_samples]")
    concept = args.concept if args.concept_file is None else args.concept_file.read_text(encoding="utf-8").strip()
    if not concept.strip():
        ap.error("concept must contain text")
    forget = _texts(args.forget_jsonl) if args.forget_jsonl else load_forget_corpus(args.forget, min_len=-1)
    device = resolve_device(args.device)
    dtype = resolve_dtype(args.dtype, device)
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)
    start = time.perf_counter()
    tok = load_tokenizer(args.model)
    model = load_model(args.model, device, dtype, attn_implementation=args.attn)
    if pregenerate:
        write_jsonl(pregenerate, generate_consistency_samples(
            model, tok, forget, concept, cfg, batch_size=args.pregen_batch_size, pregen_start=args.pregen_start,
        ))
        return

    if not cfg.retain_loss_scale:
        retain = []  # retain term disabled: do not touch the Hub/cache
    else:
        retain = _texts(args.retain_jsonl) if args.retain_jsonl else load_retain_corpus(args.retain, min_len=-1)
    samples = iter_jsonl(args.consistency_jsonl) if args.consistency_jsonl else None
    if args.grad_ckpt:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    out.mkdir(parents=True, exist_ok=True)
    result = run_elm(model, tok, forget, retain, concept, cfg, samples, out / "elm_log.jsonl")
    peft_model = result.peft_model
    adapter_dtypes = sorted({str(p.dtype) for name, p in peft_model.named_parameters() if "lora_" in name})
    weights_meta = {"base_model": args.model, "base_dtype": str(dtype), "lora_parameter_dtypes": adapter_dtypes}
    merge_to_patch(peft_model, cfg, out / "elm_patch.safetensors", weights_meta)
    peft_model.save_pretrained(out / "adapter", save_embedding_layers=False)
    meta = run_metadata(hardware=device_summary(device), attn=args.attn, grad_ckpt=args.grad_ckpt, **weights_meta)
    meta.pop("argv")  # A literal --concept may appear anywhere on the process command line.
    report = {
        "run_metadata": meta, "config": cfg.to_dict(), "upstream": UPSTREAM, "deviations": DEVIATIONS,
        "counts": {"forget": len(forget), "retain": len(retain),
                   "eligible_forget": len(prepare_texts(forget, cfg)), "eligible_retain": len(prepare_texts(retain, cfg)),
                   "iterations": len(result.log), "optimizer_steps": result.optimizer_steps},
        "input_sha256": {"forget": _ordered_hash(forget), "retain": _ordered_hash(retain), "concept": text_sha256(concept)},
        "versions": {k: version(k) for k in ("torch", "transformers", "peft", "safetensors")},
    }
    if args.eval_suite and args.eval_suite != ["none"]:
        from xlu.eval.runner import evaluate_tasks, summarize
        from xlu.eval.tasks import resolve_tasks

        report["evaluation"] = summarize(evaluate_tasks(peft_model.eval(), tok, resolve_tasks(args.eval_suite)))
    report["timings"] = {"training_seconds": result.seconds, "total_seconds": time.perf_counter() - start}
    if device.type == "cuda":
        report["peak_cuda_memory"] = {"allocated_bytes": torch.cuda.max_memory_allocated(device),
                                      "reserved_bytes": torch.cuda.max_memory_reserved(device)}
    write_json(out / "elm_report.json", report)


if __name__ == "__main__":
    main()
