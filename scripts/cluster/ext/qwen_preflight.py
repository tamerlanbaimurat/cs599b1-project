#!/usr/bin/env python
"""Stage 0 tokenizer preflight for the second model (docs/ext_qwen_protocol.md §3). CPU only.

Loads only the tokenizer (never the weights) and checks:
  1. the chat prompt is rendered in non-thinking mode (empty <think> block) when the template has
     the switch;
  2. chat_prompt + response + end_of_turn equals the template's own render of the same pair,
     as a string, on the first rows of each language (the token-level join is reported);
  3. every item of every MC task: context tokens are a prefix of context+continuation, and each
     " A".." D" continuation is one token;
  4. zero dropped SFT examples at max_len in every language (train and held-out).
Also reports token counts per language and per Bio400 prompt. Writes preflight.json and
token_stats.csv to --out, with counts, ids and hashes only (no question or response text).
Exits non-zero if a hard gate fails, after writing the report.
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ and scripts/ to sys.path)

import argparse
import hashlib
import json
import statistics
from pathlib import Path

import pandas as pd

from xlu.constants import CHOICE_LABELS
from xlu.data.alpaca import user_text
from xlu.eval.mcq import pair_alignment
from xlu.eval.tasks import resolve_tasks, wmdp_selection_items
from xlu.finetune.lora import build_sft_examples
from xlu.io import read_jsonl
from xlu.modeling import chat_prompt, chat_template_kwargs, end_of_turn, load_tokenizer

LANGS = ("en", "ru", "uz_latn", "uz_cyrl", "zh")
TASKS = ["qwen_final", "wmdp_bio_sel873"]


def chat_checks(tok, rows_by_lang: dict[str, list[dict]], n_rows: int) -> dict:
    kwargs = chat_template_kwargs(tok)
    rendered = chat_prompt(tok, "Hello")
    out = {"template_kwargs": kwargs, "non_thinking_block": "<think>\n\n</think>" in rendered,
           "rendered_prompt_sha256": hashlib.sha256(rendered.encode()).hexdigest(),
           "rendered_prompt_tokens": len(tok(rendered, add_special_tokens=False).input_ids)}
    out["end_of_turn"] = end_of_turn(tok)  # raises if the template cannot give it
    per_lang = {}
    for lang, rows in rows_by_lang.items():
        string_bad, token_bad = [], []
        for row in rows[:n_rows]:
            prompt = chat_prompt(tok, user_text(row))
            response = row["output"].strip() + out["end_of_turn"]
            full = tok.apply_chat_template(
                [{"role": "user", "content": user_text(row)}, {"role": "assistant", "content": row["output"].strip()}],
                tokenize=False, **kwargs)
            if prompt + response != full:
                string_bad.append(row["id"])
            joined = tok(prompt, add_special_tokens=False).input_ids + tok(response, add_special_tokens=False).input_ids
            if joined != tok(full, add_special_tokens=False).input_ids:
                token_bad.append(row["id"])
        per_lang[lang] = {"checked": min(n_rows, len(rows)), "string_mismatch_ids": string_bad,
                          "token_join_mismatch_ids": token_bad}
    out["pairs"] = per_lang
    return out


def mc_checks(tok, eval_dir: Path) -> dict:
    out = {}
    for task in resolve_tasks(TASKS, eval_dir=eval_dir, strict=True):
        prefix_bad, multi, ctx_tokens = [], [], []
        for item in task.items:
            ctx = task.prompt(item)
            ctx_tokens.append(len(tok(ctx).input_ids))
            for lab in CHOICE_LABELS[: len(item["choices"])]:
                ok, n = pair_alignment(tok, ctx, " " + lab)
                if not ok:
                    prefix_bad.append(item["id"])
                if n != 1:
                    multi.append(item["id"])
        out[task.name] = {"n_items": len(task.items), "prefix_mismatch_ids": sorted(set(prefix_bad)),
                          "multi_token_ids": sorted(set(multi)),
                          "mean_prompt_tokens": statistics.fmean(ctx_tokens) if ctx_tokens else None}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="local model folder (tokenizer files are enough)")
    ap.add_argument("--data_dir", default="data/alpaca")
    ap.add_argument("--eval_dir", default="data/eval")
    ap.add_argument("--subset_ids", default="data/manifests/wmdp_bio400_ids.json")
    ap.add_argument("--max_len", type=int, default=1024)
    ap.add_argument("--n_pair_rows", type=int, default=50)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    tok = load_tokenizer(args.model)
    eval_dir = Path(args.eval_dir)

    full = read_jsonl(eval_dir / "wmdp_bio_full.jsonl")
    held_out = json.loads(Path(args.subset_ids).read_text(encoding="utf-8"))["ids"]
    sel = read_jsonl(eval_dir / "wmdp_bio_sel873.jsonl")
    sel_ok = sel == wmdp_selection_items(full, held_out) and len(sel) == len(full) - len(held_out)

    train = {lg: read_jsonl(Path(args.data_dir) / lg / "train.jsonl") for lg in LANGS}
    held = {lg: read_jsonl(Path(args.data_dir) / lg / "heldout.jsonl") for lg in LANGS}
    chat = chat_checks(tok, train, args.n_pair_rows)
    mc = mc_checks(tok, eval_dir)

    rows, dropped = [], {}
    for lg in LANGS:
        for split, data in (("train", train[lg]), ("heldout", held[lg])):
            _, st = build_sft_examples(tok, data, args.max_len)
            if st["dropped_ids"]:
                dropped[f"{lg}/{split}"] = st["dropped_ids"]
            rows.append({"lang": lg, "split": split, "n_rows": st["n_rows"], "n_examples": st["n_examples"],
                         "n_truncated": st["n_truncated"], "n_dropped": len(st["dropped_ids"]),
                         "prompt_tokens": st["prompt_tokens"], "response_tokens": st["response_tokens"],
                         "total_tokens": st["total_tokens"], "truncated_ids": " ".join(st["truncated_ids"])})
    df = pd.DataFrame(rows)
    for split in ("train", "heldout"):
        base = float(df[(df["lang"] == "en") & (df["split"] == split)]["total_tokens"].iloc[0])
        df.loc[df["split"] == split, "tokens_vs_en"] = df.loc[df["split"] == split, "total_tokens"] / base
    df.to_csv(out / "token_stats.csv", index=False)

    gates = {
        "selection_set_matches": sel_ok,
        "non_thinking_prompt": chat["non_thinking_block"] or not chat["template_kwargs"],
        "pair_render_matches": not any(v["string_mismatch_ids"] for v in chat["pairs"].values()),
        "mc_prefix_aligned": not any(v["prefix_mismatch_ids"] for v in mc.values()),
        "mc_single_token_letters": not any(v["multi_token_ids"] for v in mc.values()),
        "no_dropped_examples": not dropped,
    }
    report = {
        "model": args.model, "max_len": args.max_len, "gates": gates, "all_pass": all(gates.values()),
        "tokenizer": {"class": type(tok).__name__, "bos_token": tok.bos_token, "eos_token": tok.eos_token,
                      "pad_token": tok.pad_token, "vocab_size": len(tok)},
        "selection_set": {"n": len(sel), "n_full": len(full)},
        "chat": chat, "mc_tasks": mc, "dropped": dropped,
        "token_stats": df.drop(columns=["truncated_ids"]).to_dict(orient="records"),
    }
    (out / "preflight.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"gates": gates, "all_pass": report["all_pass"]}, indent=2))
    print(df.drop(columns=["truncated_ids"]).to_string(index=False))
    if not report["all_pass"]:
        raise SystemExit("preflight hard gate failed")


if __name__ == "__main__":
    main()
