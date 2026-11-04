"""Alpaca (Taori et al., 2023) -> filtered, fixed 1,000 train + held-out sample.

Rows keep a stable id ``alpaca-<row index>`` so the four language versions stay aligned.
"""

from __future__ import annotations

import random
from collections import Counter

from xlu.data.filters import alpaca_reject_reasons

ALPACA_HF_ID = "tatsu-lab/alpaca"


def load_alpaca_rows() -> list[dict]:
    from datasets import load_dataset

    ds = load_dataset(ALPACA_HF_ID, split="train")
    return [
        {"id": f"alpaca-{i:05d}", "instruction": r["instruction"], "input": r["input"], "output": r["output"]}
        for i, r in enumerate(ds)
    ]


def filter_rows(rows: list[dict], max_output_words: int = 200, max_total_words: int = 300) -> tuple[list[dict], dict]:
    """Drop rows with any rejection reason; return kept rows and a stats dict."""
    kept, reason_counts, seen = [], Counter(), set()
    n_rejected = 0
    for row in rows:
        reasons = alpaca_reject_reasons(row, max_output_words, max_total_words)
        key = (row["instruction"].strip().lower(), row["input"].strip().lower())
        if key in seen:
            reasons.append("duplicate")
        if reasons:
            n_rejected += 1
            reason_counts.update(set(r.split(":")[0] if r.startswith("topic") else r for r in reasons))
            reason_counts.update(r for r in reasons if r.startswith("topic:"))
            continue
        seen.add(key)
        kept.append(row)
    stats = {
        "n_input": len(rows),
        "n_kept": len(kept),
        "n_rejected": n_rejected,
        "reason_counts": dict(reason_counts.most_common()),
    }
    return kept, stats


def sample_split(kept: list[dict], n_train: int, n_heldout: int, seed: int) -> tuple[list[dict], list[dict]]:
    if n_train + n_heldout > len(kept):
        raise ValueError(f"need {n_train + n_heldout} rows but only {len(kept)} survived filtering")
    rng = random.Random(seed)
    idx = rng.sample(range(len(kept)), n_train + n_heldout)
    train = sorted((kept[i] for i in idx[:n_train]), key=lambda r: r["id"])
    heldout = sorted((kept[i] for i in idx[n_train:]), key=lambda r: r["id"])
    return train, heldout


def user_text(row: dict) -> str:
    """The user turn of an Alpaca pair (instruction, plus input if present)."""
    inst, inp = row["instruction"].strip(), (row.get("input") or "").strip()
    return f"{inst}\n\n{inp}" if inp else inst
