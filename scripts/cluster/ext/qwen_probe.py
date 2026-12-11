#!/usr/bin/env python
"""Part P of docs/ext_final_runs_protocol.md: the layer probe of drop_probe.py, ported to Qwen3-8B.

Same sums as the Gemma probe (n, oo, uu, mm, mu, norm, pu per text and layer; see drop_probe.py), with three
Qwen changes: layers 8/12/18/24/30/35; position 0 is excluded from every sum (Qwen has no BOS token and a very
large activation at position 0); and the MMLU virology and college-biology prompts are probed beside the forget,
WikiText and WMDP-Bio texts. Models: base original/unlearned, the 60 unlearned-start adapters (5 languages ×
seeds 0–2 × steps 10/30/100/300) and the 10 original-start adapters (seed 0, steps 100/300). Only sums leave
SCC (runs/ext/qwen_probe/stats.npz, summary.csv, meta.json).

  uv run --no-sync python scripts/cluster/ext/qwen_probe.py --model data/ext/models/Qwen3-8B \
      --rmu_patch runs/ext/qwen/rmu/rmu_patch.safetensors
"""

from __future__ import annotations

import _path  # noqa: F401

import argparse
import csv
import json
import logging
import random
import time
from pathlib import Path

import numpy as np
import torch

import drop_probe as dp

log = logging.getLogger("qwen_probe")

LAYERS = (8, 12, 18, 24, 30, 35)
LANGS = ("en", "ru", "uz_latn", "uz_cyrl", "zh")
TASKS = ("wmdp_bio", "mmlu_virology", "mmlu_college_biology")


def qwen_plan(ft_root: Path) -> list[tuple[str, list[tuple[str, str]]]]:
    groups = [("unlearned", [(f"unlearned/{lang}/seed{k}/step{s}", str(ft_root / f"unlearned/{lang}/seed{k}/checkpoint-{s}"))
                             for k in (0, 1, 2) for s in (10, 30, 100, 300)]) for lang in LANGS]
    groups.append(("original", [(f"original/{lang}/seed0/step{s}", str(ft_root / f"original/{lang}/seed0/checkpoint-{s}"))
                                for lang in LANGS for s in (100, 300)]))
    return groups


def texts(tok, n_corpus: int, max_len: int) -> tuple[list[list[int]], list[str], list[str]]:
    """Forget and WikiText samples as in the Gemma probe, then the scored prompts of TASKS."""
    from xlu.constants import CHOICE_LABELS
    from xlu.data.wmdp import load_forget_corpus, load_retain_corpus
    from xlu.eval.mcq import encode_pair
    from xlu.eval.tasks import resolve_tasks

    ids, sets, names = [], [], []
    for name, corpus, start in (("forget", load_forget_corpus("bio"), 1000), ("retain", load_retain_corpus("wikitext"), 1500)):
        pool = [i for i in range(start, len(corpus)) if len(corpus[i]) > 200]
        for i in sorted(random.Random(599).sample(pool, n_corpus)):
            ids.append(tok(corpus[i], truncation=True, max_length=max_len).input_ids)
            sets.append(name)
            names.append(f"{name}-{i}")
    for task in resolve_tasks(list(TASKS), strict=True):
        for item in task.items:
            ids.append(encode_pair(tok, task.prompt(item), " " + CHOICE_LABELS[0])[0])
            sets.append(task.name)
            names.append(item["id"])
    return ids, sets, names


def make_batches(ids: list[list[int]], pad_id: int, device, max_tokens: int = 8192, max_batch: int = 32) -> list[dict]:
    """Right-padded batches; the content mask drops padding and position 0 of every text."""
    batches = dp.make_batches(ids, pad_id, None, device, max_tokens, max_batch)
    for b in batches:
        b["content_mask"] = b["content_mask"].clone()
        b["content_mask"][:, 0] = False
    return batches


def main() -> None:
    from safetensors.torch import load_file

    from xlu.device import resolve_device, resolve_dtype
    from xlu.io import setup_logging
    from xlu.modeling import get_decoder_layers, hidden_size, load_model, load_tokenizer
    from xlu.unlearn.rmu import control_vector

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--rmu_patch", required=True)
    ap.add_argument("--ft_root", default="runs/ext/qwen/ft")
    ap.add_argument("--out", default="runs/ext/qwen_probe")
    ap.add_argument("--n_corpus", type=int, default=64)
    ap.add_argument("--max_len", type=int, default=256)
    ap.add_argument("--device", default="cuda")
    args = ap.parse_args()
    setup_logging()
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists; not overwriting")
    groups = qwen_plan(Path(args.ft_root))
    for _, adapters in groups:
        for _, path in adapters:
            if not (Path(path) / "adapter_model.safetensors").is_file():
                raise SystemExit(f"missing adapter {path}")
    out.mkdir(parents=True)

    device = resolve_device(args.device)
    tok = load_tokenizer(args.model)
    if tok.bos_token_id is not None and tok.bos_token_id == tok("x").input_ids[0]:
        raise SystemExit("tokenizer adds a BOS token; this probe assumes Qwen's no-BOS tokenizer")
    ids, text_set, text_id = texts(tok, args.n_corpus, args.max_len)
    batches = make_batches(ids, tok.pad_token_id, device)
    log.info("%d texts (%s), %d batches, %d tokens", len(ids), {s: text_set.count(s) for s in sorted(set(text_set))},
             len(batches), sum(len(x) for x in ids))

    model = load_model(args.model, device, resolve_dtype("bf16", device), attn_implementation="eager")
    model.eval()
    _, layers = get_decoder_layers(model)
    patch = load_file(args.rmu_patch)
    params, orig, unl = {}, {}, {}
    for key, value in patch.items():
        _, idx, pname = key.split(".", 2)
        params[key] = layers[int(idx)].get_parameter(pname)
        orig[key] = params[key].detach().clone()
        unl[key] = value.to(device=params[key].device, dtype=params[key].dtype)

    def set_patch(on: bool) -> None:
        with torch.no_grad():
            for key, p in params.items():
                p.copy_(unl[key] if on else orig[key])

    u_hat = control_vector(hidden_size(model), 1.0, dp.RMU_SEED).flatten().to(device)
    meta = {"protocol": "docs/ext_final_runs_protocol.md §2", "model": args.model, "layers": list(LAYERS),
            "stats": list(dp.STATS), "rmu_patch": args.rmu_patch, "mask": "padding and position 0 excluded",
            "groups": [[s, [a[0] for a in ad]] for s, ad in groups], "n_texts": len(ids), "max_len": args.max_len}

    def save(stats: dict[str, np.ndarray]) -> None:
        labels = list(stats)
        np.savez_compressed(out / "stats.npz", stats=np.stack([stats[k] for k in labels]), labels=np.array(labels),
                            text_set=np.array(text_set), text_id=np.array(text_id), layers=np.array(LAYERS),
                            stat_names=np.array(dp.STATS))
        rows = dp.summarize(stats, text_set, LAYERS)
        with open(out / "summary.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    t0 = time.perf_counter()
    stats = dp.probe(model, layers, batches, groups, LAYERS, u_hat, set_patch, len(ids), on_group=save)
    meta["seconds"] = time.perf_counter() - t0
    meta["gpu"] = torch.cuda.get_device_name(device) if device.type == "cuda" else None
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    s = {r["model"]: r for r in dp.summarize(stats, text_set, LAYERS) if r["set"] == "forget" and r["layer"] == 8}
    log.info("sanity (forget, layer 8): mean proj on u original %.1f, unlearned %.1f; mean norm %.0f / %.0f",
             s["base/original"]["mean_proj_u"], s["base/unlearned"]["mean_proj_u"],
             s["base/original"]["mean_norm"], s["base/unlearned"]["mean_norm"])


if __name__ == "__main__":
    main()
