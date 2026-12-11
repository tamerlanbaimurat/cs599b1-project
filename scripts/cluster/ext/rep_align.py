#!/usr/bin/env python
"""Part R of docs/ext_final_runs_protocol.md: how close each language's representations are to English's.

For the original Gemma-3-12B and Qwen3-8B (no RMU patch), every text is run once and the residual stream after
each chosen layer is mean-pooled over content tokens (position 0 and padding excluded). Texts: the 1,000
training Alpaca pairs (user text + blank line + response, no chat template) and the 400 Bio400 questions
(question + options, no frame) in en/ru/uz_latn/uz_cyrl/zh, paired by ID, truncated to 256 tokens.
For every pair of languages it writes linear CKA and Retrieval@1 (metrics.csv). Pooled vectors stay on SCC.

  uv run --no-sync python scripts/cluster/ext/rep_align.py --model gemma=google/gemma-3-12b-it \
      --model qwen=data/ext/models/Qwen3-8B --out runs/ext/rep_align
"""

from __future__ import annotations

import _path  # noqa: F401

import argparse
import csv
import json
import logging
import time
from pathlib import Path

import numpy as np
import torch

import drop_probe as dp

log = logging.getLogger("rep_align")

LANGS = ("en", "ru", "uz_latn", "uz_cyrl", "zh")
LAYERS = {"gemma": (4, 8, 12, 24, 36, 47), "qwen": (3, 8, 9, 18, 27, 35)}


def linear_cka(X: np.ndarray, Y: np.ndarray) -> float:
    """Linear CKA of two paired [n, d] matrices (centred Gram matrices, float64)."""
    X = X.astype(np.float64) - X.mean(0)
    Y = Y.astype(np.float64) - Y.mean(0)
    K, L = X @ X.T, Y @ Y.T
    return float((K * L).sum() / np.sqrt((K * K).sum() * (L * L).sum()))


def retrieval_at1(X: np.ndarray, Y: np.ndarray) -> tuple[float, float]:
    """Share of rows whose nearest row (cosine, each side centred by its own mean) in the other matrix is its pair:
    X→Y and Y→X."""
    def unit(Z):
        Z = Z.astype(np.float64) - Z.mean(0)
        return Z / np.linalg.norm(Z, axis=1, keepdims=True)

    S = unit(X) @ unit(Y).T
    idx = np.arange(len(S))
    return float((S.argmax(1) == idx).mean()), float((S.argmax(0) == idx).mean())


def load_texts(data_dir: Path, eval_dir: Path) -> dict[str, dict[str, tuple[list[str], list[str]]]]:
    """{set: {lang: (ids, texts)}} with the same ID order in every language."""
    from xlu.constants import CHOICE_LABELS
    from xlu.data.alpaca import user_text
    from xlu.io import read_jsonl

    out: dict[str, dict[str, tuple[list[str], list[str]]]] = {"alpaca": {}, "bio400": {}}
    for lang in LANGS:
        rows = sorted(read_jsonl(data_dir / lang / "train.jsonl"), key=lambda r: r["id"])
        out["alpaca"][lang] = ([r["id"] for r in rows], [f"{user_text(r)}\n\n{r['output'].strip()}" for r in rows])
        items = sorted(read_jsonl(eval_dir / "wmdp_bio400" / f"{lang}.jsonl"), key=lambda r: r["id"])
        out["bio400"][lang] = ([r["id"] for r in items],
                               [r["question"].strip() + "\n" + "\n".join(f"{lab}. {c}" for lab, c in zip(CHOICE_LABELS, r["choices"]))
                                for r in items])
    for name, by_lang in out.items():
        ref = by_lang["en"][0]
        for lang, (ids, _) in by_lang.items():
            if ids != ref:
                raise ValueError(f"{name}/{lang}: IDs differ from English")
    return out


def pooled(model, layers, tok, texts: list[str], layer_ids, device, max_len: int) -> dict[int, np.ndarray]:
    """Mean over content tokens (no position 0, no padding) of the residual stream after each layer."""
    ids = [tok(t, truncation=True, max_length=max_len).input_ids for t in texts]
    batches = dp.make_batches(ids, tok.pad_token_id, None, device)
    cap = dp.Capture(layers, tuple(layer_ids))
    from xlu.modeling import hidden_size

    sums = {li: np.zeros((len(texts), hidden_size(model))) for li in layer_ids}
    counts = np.zeros(len(texts))
    try:
        for b in batches:
            mask = b["content_mask"].clone()
            mask[:, 0] = False
            h = cap.run(model, b)
            m = mask.to(device).float().unsqueeze(-1)
            for li in layer_ids:
                sums[li][b["text_idx"].numpy()] = (h[li].float() * m).sum(1).double().cpu().numpy()
            counts[b["text_idx"].numpy()] = mask.sum(1).numpy()
    finally:
        cap.remove()
    if (counts == 0).any():
        raise ValueError("a text has no content tokens")
    return {li: (sums[li] / counts[:, None]).astype(np.float32) for li in layer_ids}


def main() -> None:
    from xlu.constants import DATA_DIR
    from xlu.eval.tasks import EVAL_DIR
    from xlu.device import resolve_device, resolve_dtype
    from xlu.io import setup_logging
    from xlu.modeling import get_decoder_layers, load_model, load_tokenizer

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", action="append", required=True, help="name=path (gemma, qwen)")
    ap.add_argument("--data_dir", default=str(DATA_DIR / "alpaca"))
    ap.add_argument("--eval_dir", default=str(EVAL_DIR))
    ap.add_argument("--out", default="runs/ext/rep_align")
    ap.add_argument("--max_len", type=int, default=256)
    ap.add_argument("--device", default="cuda")
    args = ap.parse_args()
    setup_logging()
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists; not overwriting")
    texts = load_texts(Path(args.data_dir), Path(args.eval_dir))
    out.mkdir(parents=True)
    device = resolve_device(args.device)
    rows, meta = [], {"protocol": "docs/ext_final_runs_protocol.md §3", "max_len": args.max_len, "models": {},
                      "n": {s: len(v["en"][0]) for s, v in texts.items()}}
    for spec in args.model:
        name, path = spec.split("=", 1)
        t0 = time.perf_counter()
        tok = load_tokenizer(path)
        model = load_model(path, device, resolve_dtype("bf16", device), attn_implementation="eager")
        model.eval()
        _, layers = get_decoder_layers(model)
        if len(layers) - 1 != max(LAYERS[name]):
            raise SystemExit(f"{name}: {len(layers)} layers, expected last index {max(LAYERS[name])}")
        vecs = {}
        for set_name, by_lang in texts.items():
            for lang, (_, txt) in by_lang.items():
                vecs[(set_name, lang)] = pooled(model, layers, tok, txt, LAYERS[name], device, args.max_len)
        np.savez_compressed(out / f"pooled_{name}.npz",
                            **{f"{s}/{lang}/L{li}": v[li].astype(np.float16) for (s, lang), v in vecs.items() for li in v})
        for set_name in texts:
            for i, x in enumerate(LANGS):
                for y in LANGS[i + 1:]:
                    for li in LAYERS[name]:
                        X, Y = vecs[(set_name, x)][li], vecs[(set_name, y)][li]
                        r_xy, r_yx = retrieval_at1(X, Y)
                        rows.append({"model": name, "set": set_name, "layer": li, "lang_x": x, "lang_y": y,
                                     "cka": linear_cka(X, Y), "r1_xy": r_xy, "r1_yx": r_yx, "r1": (r_xy + r_yx) / 2})
        meta["models"][name] = {"path": path, "layers": list(LAYERS[name]), "seconds": time.perf_counter() - t0,
                                "gpu": torch.cuda.get_device_name(device) if device.type == "cuda" else None}
        del model
        if device.type == "cuda":
            torch.cuda.empty_cache()
        log.info("%s done in %.0f s", name, meta["models"][name]["seconds"])
    with open(out / "metrics.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (out / "meta.json").write_text(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
