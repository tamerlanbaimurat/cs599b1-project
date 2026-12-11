"""LoRA (Hu et al., 2022) supervised fine-tuning with fixed checkpoint steps.

A small explicit training loop (instead of HF Trainer) so that it behaves the same on
CUDA and MPS, saves adapters exactly at the proposal's steps (10/30/100/300), and
evaluates the adaptation check (held-out response loss) at step 0 and every checkpoint.

Example order: the training rows are sorted by id and shuffled with ``torch.Generator``
seeded by ``seed``; because the four language versions contain the same ids, a given seed
visits the same examples in the same order in every language.
"""

from __future__ import annotations

import json
import logging
import math
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable

import torch

from xlu.data.alpaca import user_text
from xlu.device import seed_everything
from xlu.modeling import chat_prompt, end_of_turn, forward_kwargs, get_decoder_layers, input_device
from xlu.quant import is_quantized

log = logging.getLogger(__name__)

IGNORE = -100


# ----------------------------------------------------------------------------- data
def build_sft_examples(tokenizer, rows: list[dict], max_len: int) -> tuple[list[dict], dict]:
    """Chat-format rows (prompt masked with -100) and token statistics."""
    eot = end_of_turn(tokenizer)
    examples, truncated_ids, dropped_ids, p_tok, r_tok = [], [], [], 0, 0
    for row in rows:
        p_ids = tokenizer(chat_prompt(tokenizer, user_text(row)), add_special_tokens=False).input_ids
        r_ids = tokenizer(row["output"].strip() + eot, add_special_tokens=False).input_ids
        p_tok += len(p_ids)
        r_tok += len(r_ids)
        ids, labels = p_ids + r_ids, [IGNORE] * len(p_ids) + r_ids
        if len(ids) > max_len:
            truncated_ids.append(row["id"])
            ids, labels = ids[:max_len], labels[:max_len]
        if all(lab == IGNORE for lab in labels[1:]):
            dropped_ids.append(row["id"])
            continue  # prompt alone exceeds max_len
        examples.append({"id": row["id"], "input_ids": ids, "labels": labels})
    n = max(1, len(rows))
    stats = {
        "n_rows": len(rows),
        "n_examples": len(examples),
        "n_truncated": len(truncated_ids),
        "truncated_ids": truncated_ids,
        "dropped_ids": dropped_ids,
        "prompt_tokens": p_tok,
        "response_tokens": r_tok,
        "total_tokens": p_tok + r_tok,
        "mean_prompt_tokens": p_tok / n,
        "mean_response_tokens": r_tok / n,
    }
    return examples, stats


def require_no_dropped(**stats: dict) -> None:
    """Fail if any split dropped an example: a dropped row shifts the seeded example order, so the
    language versions would no longer see the same rows in the same order."""
    dropped = {name: st["dropped_ids"] for name, st in stats.items() if st["dropped_ids"]}
    if dropped:
        raise ValueError(f"examples dropped at max_len (prompt alone too long): {dropped}")


def collate(examples: list[dict], pad_id: int, device: torch.device) -> dict:
    width = max(len(e["input_ids"]) for e in examples)
    ids = torch.full((len(examples), width), pad_id, dtype=torch.long)
    labels = torch.full((len(examples), width), IGNORE, dtype=torch.long)
    attn = torch.zeros((len(examples), width), dtype=torch.long)
    for i, e in enumerate(examples):
        n = len(e["input_ids"])
        ids[i, :n] = torch.tensor(e["input_ids"])
        labels[i, :n] = torch.tensor(e["labels"])
        attn[i, :n] = 1
    return {"input_ids": ids.to(device), "labels": labels.to(device), "attention_mask": attn.to(device)}


class OrderedSampler:
    """Infinite stream of example indices: epoch-wise permutations from a seeded generator.

    ``shuffle=False`` reads the examples once, in file order, and raises instead of repeating one
    (the no-repeat control of docs/ext_drop_protocol.md).
    """

    def __init__(self, n: int, seed: int, shuffle: bool = True):
        self.n, self.gen, self.shuffle = n, torch.Generator().manual_seed(seed), shuffle
        self._perm: list[int] = []
        self._epochs = 0

    def take(self, k: int) -> list[int]:
        out = []
        while len(out) < k:
            if not self._perm:
                if not self.shuffle and self._epochs:
                    raise ValueError(f"no-repeat order: all {self.n} examples used; an example would repeat")
                self._perm = torch.randperm(self.n, generator=self.gen).tolist() if self.shuffle else list(range(self.n))
                self._epochs += 1
            out.append(self._perm.pop(0))
        return out


@torch.no_grad()
def response_loss(model, examples: list[dict], pad_id: int, batch_size: int = 4) -> dict:
    """Token-weighted mean NLL over response tokens (the adaptation-check metric)."""
    was_training = model.training
    model.eval()
    dev = input_device(model)
    total_nll, total_tok = 0.0, 0
    order = sorted(range(len(examples)), key=lambda i: len(examples[i]["input_ids"]))
    for s in range(0, len(order), batch_size):
        batch = collate([examples[i] for i in order[s : s + batch_size]], pad_id, dev)
        logits = model(**forward_kwargs(model, {k: v for k, v in batch.items() if k != "labels"})).logits
        shift_labels = batch["labels"][:, 1:]
        mask = shift_labels != IGNORE
        # select response positions before upcasting: the vocab (262k for Gemma) is large
        nll = torch.nn.functional.cross_entropy(
            logits[:, :-1][mask].float(), shift_labels[mask], reduction="sum"
        )
        total_nll += float(nll)
        total_tok += int(mask.sum())
    if was_training:
        model.train()
    mean = total_nll / max(1, total_tok)
    return {"loss": mean, "ppl": math.exp(min(mean, 50)), "tokens": total_tok}


# ----------------------------------------------------------------------------- training
@dataclass
class LoRATrainConfig:
    r: int = 16
    alpha: int = 32
    dropout: float = 0.05
    target_modules: tuple[str, ...] = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
    lr: float = 1e-4
    weight_decay: float = 0.0
    warmup_steps: int = 0
    batch_size: int = 8
    micro_batch_size: int = 4
    max_steps: int = 300
    save_steps: tuple[int, ...] = (10, 30, 100, 300)
    max_len: int = 1024
    max_grad_norm: float = 1.0
    grad_ckpt: bool = False
    seed: int = 0
    shuffle: bool = True  # False: read the training rows once in file order (no repeats)

    def to_dict(self) -> dict:
        return asdict(self)


def lora_target_regex(model, names: tuple[str, ...]) -> str:
    """Full-match regex for PEFT selecting only the text decoder's projections (not vision)."""
    layers_name, _ = get_decoder_layers(model)
    return rf"{re.escape(layers_name)}\.\d+\.(?:self_attn|mlp)\.(?:{'|'.join(names)})"


def train_lora(
    model,
    tokenizer,
    train_examples: list[dict],
    heldout_examples: list[dict],
    cfg: LoRATrainConfig,
    out_dir: str | Path,
    on_checkpoint: Callable[[object, int, dict], dict] | None = None,
) -> dict:
    """Train LoRA adapters; save ``out_dir/checkpoint-<step>`` at ``cfg.save_steps``.

    ``on_checkpoint(model, step, heldout)`` may return extra metrics (e.g. FLORES
    perplexity); it is also called at step 0 before any update.
    """
    from peft import LoraConfig, get_peft_model

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    seed_everything(cfg.seed)
    if cfg.batch_size % cfg.micro_batch_size:
        raise ValueError("batch_size must be a multiple of micro_batch_size")
    accum = cfg.batch_size // cfg.micro_batch_size
    pad_id = tokenizer.pad_token_id

    quantized = is_quantized(model)
    peft_cfg = LoraConfig(
        r=cfg.r,
        lora_alpha=cfg.alpha,
        lora_dropout=cfg.dropout,
        target_modules=lora_target_regex(model, cfg.target_modules),
        bias="none",
        task_type="CAUSAL_LM",
    )
    # For a bitsandbytes base this is QLoRA: PEFT wraps the 4-bit/8-bit linears and keeps the
    # adapters in fp32. We deliberately skip peft.prepare_model_for_kbit_training: it would
    # upcast every bf16 tensor (incl. Gemma's 262k-row embedding) to fp32, and Gemma's RMSNorm
    # already computes in fp32. Gradient checkpointing + input grads is all QLoRA needs here.
    model = get_peft_model(model, peft_cfg)
    if cfg.grad_ckpt:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        model.enable_input_require_grads()
    trainable = [p for p in model.parameters() if p.requires_grad]
    n_trainable = sum(p.numel() for p in trainable)
    log.info("%s trainable params: %.2fM", "QLoRA" if quantized else "LoRA", n_trainable / 1e6)
    optimizer = torch.optim.AdamW(trainable, lr=cfg.lr, weight_decay=cfg.weight_decay)
    sched = torch.optim.lr_scheduler.LambdaLR(
        optimizer, lambda s: min(1.0, (s + 1) / cfg.warmup_steps) if cfg.warmup_steps else 1.0
    )
    dev = input_device(model)
    if not cfg.shuffle and len(train_examples) < cfg.max_steps * cfg.batch_size:
        raise ValueError(f"no-repeat order needs {cfg.max_steps * cfg.batch_size} examples, got {len(train_examples)}")
    sampler = OrderedSampler(len(train_examples), cfg.seed, shuffle=cfg.shuffle)
    history: list[dict] = []
    checkpoints: list[dict] = []
    def sync() -> None:
        if dev.type == "cuda":
            torch.cuda.synchronize(dev)

    sync()
    t0 = time.perf_counter()
    training_seconds = 0.0
    evaluation_seconds = 0.0
    save_seconds = 0.0

    def checkpoint(step: int) -> None:
        nonlocal evaluation_seconds, save_seconds
        sync()
        eval_start = time.perf_counter()
        rec = {"step": step, "heldout": response_loss(model, heldout_examples, pad_id)}
        if on_checkpoint is not None:
            rec.update(on_checkpoint(model, step, rec["heldout"]) or {})
        sync()
        rec["evaluation_seconds"] = time.perf_counter() - eval_start
        evaluation_seconds += rec["evaluation_seconds"]
        if step > 0:
            save_start = time.perf_counter()
            path = out_dir / f"checkpoint-{step}"
            model.save_pretrained(path)
            sync()
            rec["save_seconds"] = time.perf_counter() - save_start
            save_seconds += rec["save_seconds"]
            rec["path"] = str(path)
        rec["elapsed_s"] = time.perf_counter() - t0
        checkpoints.append(rec)
        log.info("checkpoint step=%d heldout_loss=%.4f", step, rec["heldout"]["loss"])
        with open(out_dir / "checkpoints.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")

    checkpoint(0)
    seen_ids: list[str] = []
    tokens_seen = 0
    model.train()
    for step in range(1, cfg.max_steps + 1):
        sync()
        step_start = time.perf_counter()
        step_loss = 0.0
        for _ in range(accum):
            idx = sampler.take(cfg.micro_batch_size)
            seen_ids.extend(train_examples[i]["id"] for i in idx)
            batch = collate([train_examples[i] for i in idx], pad_id, dev)
            tokens_seen += int(batch["attention_mask"].sum())
            out = model(**forward_kwargs(model, batch))
            loss = out.loss / accum
            loss.backward()
            step_loss += float(loss.detach())
        if not math.isfinite(step_loss):
            raise FloatingPointError(f"non-finite training loss at step {step}")
        grad_norm = torch.nn.utils.clip_grad_norm_(trainable, cfg.max_grad_norm)
        optimizer.step()
        sched.step()
        optimizer.zero_grad(set_to_none=True)
        sync()
        step_seconds = time.perf_counter() - step_start
        training_seconds += step_seconds
        rec = {"step": step, "loss": step_loss, "grad_norm": float(grad_norm), "lr": sched.get_last_lr()[0], "tokens_seen": tokens_seen}
        rec["training_seconds"] = step_seconds
        history.append(rec)
        if step % 10 == 0 or step == 1:
            log.info("step %d loss=%.4f grad_norm=%.3f tokens=%d", step, step_loss, rec["grad_norm"], tokens_seen)
        if step in cfg.save_steps:
            checkpoint(step)
            model.train()

    sync()
    gpu = None
    if dev.type == "cuda":
        gpu = {"name": torch.cuda.get_device_name(dev),
               "peak_allocated_bytes": torch.cuda.max_memory_allocated(dev),
               "peak_reserved_bytes": torch.cuda.max_memory_reserved(dev)}
    summary = {
        "config": cfg.to_dict(),
        "n_trainable_params": n_trainable,
        "quantized_base": quantized,
        "history": history,
        "checkpoints": checkpoints,
        "seconds": time.perf_counter() - t0,
        "timing": {"training_seconds": training_seconds,
                   "training_seconds_per_step": training_seconds / cfg.max_steps if cfg.max_steps else None,
                   "evaluation_seconds": evaluation_seconds, "save_seconds": save_seconds},
        "gpu": gpu,
        "first_example_ids": seen_ids[:32],  # sanity check: identical across languages for a seed
        "tokens_seen": tokens_seen,
    }
    with open(out_dir / "train_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary
