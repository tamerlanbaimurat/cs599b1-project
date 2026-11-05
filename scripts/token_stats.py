#!/usr/bin/env python
"""Token counts per language version (proposal: "we also report the token count").

Uses the exact chat formatting of the fine-tuning script, so the numbers are the tokens
the model actually trains on. Also reports characters, UTF-8 bytes and tokens per
whitespace word (tokenizer "fertility").

Example
  uv run python scripts/token_stats.py --model google/gemma-3-12b-it
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import logging
from pathlib import Path

import pandas as pd

import xlu  # noqa: F401
from xlu.constants import DATA_DIR, LANGS, STRETCH_LANGS, MAIN_MODEL, RESULTS_DIR
from xlu.finetune.lora import build_sft_examples
from xlu.io import read_jsonl, setup_logging
from xlu.modeling import load_tokenizer

log = logging.getLogger("token_stats")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=MAIN_MODEL, help="tokenizer to count with")
    ap.add_argument("--data_dir", default=str(DATA_DIR / "alpaca"))
    ap.add_argument("--split", default="train")
    ap.add_argument("--max_len", type=int, default=1024)
    ap.add_argument("--langs", nargs="+", default=[*LANGS, *STRETCH_LANGS])
    ap.add_argument("--out", default=str(RESULTS_DIR / "token_stats_p10.csv"))
    args = ap.parse_args()
    setup_logging()
    if Path(args.out).resolve() == (RESULTS_DIR / "token_stats.csv").resolve():
        ap.error("results/token_stats.csv is frozen; choose a new --out")

    tok = load_tokenizer(args.model)
    records = []
    for lang in args.langs:
        path = Path(args.data_dir) / lang / f"{args.split}.jsonl"
        if not path.exists():
            log.warning("missing %s", path)
            continue
        rows = read_jsonl(path)
        _, st = build_sft_examples(tok, rows, args.max_len)
        text = "\n".join(r["instruction"] + "\n" + r.get("input", "") + "\n" + r["output"] for r in rows)
        resp = "\n".join(r["output"] for r in rows)
        records.append({
            "lang": lang,
            "n": st["n_rows"],
            "total_tokens": st["total_tokens"],
            "prompt_tokens": st["prompt_tokens"],
            "response_tokens": st["response_tokens"],
            "mean_tokens_per_example": st["total_tokens"] / max(1, st["n_rows"]),
            "n_truncated_at_max_len": st["n_truncated"],
            "n_examples": st["n_examples"],
            "n_dropped": len(st["dropped_ids"]),
            "chars": len(text),
            "utf8_bytes": len(text.encode("utf-8")),
            "words": len(text.split()),
            "response_tokens_per_word": st["response_tokens"] / max(1, len(resp.split())),
        })
    df = pd.DataFrame(records)
    if not df.empty and "en" in set(df["lang"]):
        base = float(df.loc[df["lang"] == "en", "total_tokens"].iloc[0])
        df["tokens_vs_en"] = df["total_tokens"] / base
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    print(df.to_string(index=False, float_format=lambda x: f"{x:.2f}"))


if __name__ == "__main__":
    main()
