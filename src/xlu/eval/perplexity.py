"""Sentence-level perplexity (FLORES-200) and bits-per-byte.

Token perplexity is only comparable across models that share a tokenizer (true for all
our checkpoints). Bits-per-byte normalises by UTF-8 bytes and is the fairer number when
comparing *languages* (Cyrillic letters are 2 bytes, Latin 1).
"""

from __future__ import annotations

import math

import torch

from xlu.modeling import forward_kwargs, input_device


@torch.no_grad()
def sentence_perplexity(model, tokenizer, texts: list[str], batch_size: int = 16, max_len: int = 256) -> dict:
    model.eval()
    dev = input_device(model)
    total_nll, total_tok, total_bytes = 0.0, 0, 0
    old_pad = tokenizer.padding_side
    tokenizer.padding_side = "right"
    try:
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        for s in range(0, len(order), batch_size):
            chunk = [texts[i] for i in order[s : s + batch_size]]
            enc = tokenizer(chunk, return_tensors="pt", padding=True, truncation=True, max_length=max_len)
            batch = {k: v.to(dev) for k, v in enc.items() if k in ("input_ids", "attention_mask")}
            logits = model(**forward_kwargs(model, batch)).logits
            labels = batch["input_ids"][:, 1:]
            mask = batch["attention_mask"][:, 1:].bool()
            nll = torch.nn.functional.cross_entropy(logits[:, :-1][mask].float(), labels[mask], reduction="sum")
            total_nll += float(nll)
            total_tok += int(mask.sum())
            total_bytes += sum(len(t.encode("utf-8")) for t in chunk)
    finally:
        tokenizer.padding_side = old_pad
    mean = total_nll / max(1, total_tok)
    return {
        "nll_per_token": mean,
        "ppl": math.exp(min(mean, 50)),
        "bits_per_byte": total_nll / math.log(2) / max(1, total_bytes),
        "tokens": total_tok,
        "bytes": total_bytes,
        "n": len(texts),
    }
