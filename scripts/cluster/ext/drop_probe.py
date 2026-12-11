#!/usr/bin/env python
"""Test B of docs/ext_drop_protocol.md §3: where does recovery, and its later loss, happen in the network?

Forward passes only. Loads the original Gemma-3-12B once; RMU's patch (layers 6–8 down_proj) is switched on
and off in place, and saved LoRA adapters are attached group by group. For every text and layer L it sums,
over content tokens (no BOS, no padding), with h_o / h_u / h_m the residual stream after layer L of the
original model, the unlearned model and the model with the adapter:

  n, oo = Σ‖h_o‖², uu = Σ‖h_u − h_o‖², mm = Σ‖h_m − h_o‖², mu = Σ⟨h_m − h_o, h_u − h_o⟩,
  norm = Σ‖h_m‖, pu = Σ⟨h_m, û⟩ (û = RMU's control direction, seed 42).

A = mu / uu is the share of RMU's displacement still present (1 = unlearned, 0 = original);
off-axis drift = (mm − mu²/uu) / oo. Texts: 64 bio forget-corpus texts and 64 WikiText-2 lines outside
RMU's training texts (256 tokens), and all 1,273 WMDP-Bio prompts exactly as scored. The forget texts never
leave SCC; only the sums are written (runs/ext/drop/probe/<plan>/stats.npz + summary.csv).

  uv run --no-sync python scripts/cluster/ext/drop_probe.py --plan frozen --frozen "$XLU_FROZEN_CHECKOUT" \
      --rmu_patch "$XLU_FROZEN_CHECKOUT/runs/rmu/gemma12b_bio/rmu_patch.safetensors"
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

log = logging.getLogger("drop_probe")

LAYERS = (8, 16, 24, 32, 40, 46)
STATS = ("n", "oo", "uu", "mm", "mu", "norm", "pu")
RMU_SEED = 42


class _Stop(Exception):
    pass


class Capture:
    """Forward hooks that keep the residual stream after the chosen layers and stop after the last one."""

    def __init__(self, layers, layer_ids: tuple[int, ...]):
        self.h: dict[int, torch.Tensor] = {}
        self.last = max(layer_ids)
        self.handles = [layers[i].register_forward_hook(self._hook(i)) for i in layer_ids]

    def _hook(self, i: int):
        def hook(_mod, _inp, out):
            self.h[i] = (out[0] if isinstance(out, tuple) else out).detach()
            if i == self.last:
                raise _Stop

        return hook

    def run(self, model, batch: dict) -> dict[int, torch.Tensor]:
        from xlu.modeling import forward_kwargs

        self.h = {}
        try:
            with torch.no_grad():
                model(**forward_kwargs(model, {"input_ids": batch["input_ids"], "attention_mask": batch["attention_mask"]}))
        except _Stop:
            pass
        return self.h

    def remove(self) -> None:
        for h in self.handles:
            h.remove()


def accumulate(acc: torch.Tensor, h_o: torch.Tensor, h_u: torch.Tensor, h_m: torch.Tensor, mask: torch.Tensor,
               text_idx: torch.Tensor, u_hat: torch.Tensor) -> None:
    """Add one batch's per-text sums for one layer to ``acc`` [n_texts, len(STATS)] (float64, CPU)."""
    o, u, x = h_o.float(), h_u.float(), h_m.float()
    du, dm = u - o, x - o
    m = mask.to(o.device).float()
    per_tok = torch.stack([torch.ones_like(m), (o * o).sum(-1), (du * du).sum(-1), (dm * dm).sum(-1),
                           (dm * du).sum(-1), x.norm(dim=-1), x @ u_hat.to(x.device).float()], -1)
    acc.index_add_(0, text_idx.cpu(), (per_tok * m.unsqueeze(-1)).sum(1).double().cpu())


def probe(model, layers, batches: list[dict], groups: list[tuple[str, list[tuple[str, str]]]], layer_ids,
          u_hat: torch.Tensor, set_patch, n_texts: int, on_group=None) -> dict[str, np.ndarray]:
    """Per-model sums [n_texts, len(layer_ids), len(STATS)]; keys are adapter labels plus base/original and
    base/unlearned. ``groups``: (start, [(label, adapter_dir), ...]); ``set_patch(bool)`` switches RMU's edit."""
    from peft import PeftModel

    cap = Capture(layers, tuple(layer_ids))
    out: dict[str, np.ndarray] = {}
    try:
        for g, (start, adapters) in enumerate(groups):
            t0 = time.perf_counter()
            pm = PeftModel.from_pretrained(model, adapters[0][1], adapter_name=adapters[0][0])
            for label, path in adapters[1:]:
                pm.load_adapter(path, adapter_name=label)
            pm.eval()
            labels = [a[0] for a in adapters] + (["base/original", "base/unlearned"] if g == 0 else [])
            acc = {lab: [torch.zeros(n_texts, len(STATS), dtype=torch.float64) for _ in layer_ids] for lab in labels}
            for batch in batches:
                with pm.disable_adapter():
                    set_patch(False)
                    h_o = cap.run(pm, batch)
                    set_patch(True)
                    h_u = cap.run(pm, batch)
                hs = {}
                if g == 0:
                    hs["base/original"], hs["base/unlearned"] = h_o, h_u
                for label, _ in adapters:
                    pm.set_adapter(label)
                    set_patch(start == "unlearned")
                    hs[label] = cap.run(pm, batch)
                for label, h_m in hs.items():
                    for j, li in enumerate(layer_ids):
                        accumulate(acc[label][j], h_o[li], h_u[li], h_m[li], batch["content_mask"], batch["text_idx"], u_hat)
            set_patch(False)
            model = pm.unload()
            for label in labels:
                out[label] = torch.stack(acc[label], 1).numpy()
            log.info("group %d/%d (%s, %d adapters) done in %.0f s", g + 1, len(groups), start, len(adapters),
                     time.perf_counter() - t0)
            if on_group is not None:
                on_group(out)
    finally:
        cap.remove()
    return out


def summarize(stats: dict[str, np.ndarray], text_set: list[str], layer_ids) -> list[dict]:
    """Pooled measures per model × text set × layer."""
    sets = np.array(text_set)
    rows = []
    for label, arr in stats.items():
        for s in sorted(set(text_set)):
            tot = arr[sets == s].sum(0)  # [layers, stats]
            for j, li in enumerate(layer_ids):
                n, oo, uu, mm, mu, norm, pu = tot[j]
                rows.append({"model": label, "set": s, "layer": li, "tokens": int(n), "A": mu / uu if uu else float("nan"),
                             "offaxis": (mm - mu * mu / uu) / oo if uu and oo else float("nan"),
                             "drift": mm / oo if oo else float("nan"), "rmu_disp": uu / oo if oo else float("nan"),
                             "mean_norm": norm / n, "mean_proj_u": pu / n})
    return rows


def frozen_plan(frozen: Path) -> list[tuple[str, list[tuple[str, str]]]]:
    groups = []
    for lang in ("en", "zh", "uz_latn"):
        groups.append(("unlearned", [(f"unlearned/{lang}/seed{k}/step{s}", str(frozen / f"runs/ft/unlearned/{lang}/seed{k}/checkpoint-{s}"))
                                     for k in (0, 1, 2) for s in (30, 100, 300)]))
    for lang in ("en", "zh", "uz_latn"):
        groups.append(("original", [(f"original/{lang}/seed0/step{s}", str(frozen / f"runs/ft/original/{lang}/seed0/checkpoint-{s}"))
                                    for s in (100, 300)]))
    return groups


def drop_plan(root: Path) -> list[tuple[str, list[tuple[str, str]]]]:
    return [("unlearned", [(f"{arm}/en/seed{k}/step{s}", str(root / f"ft/{arm}/en/seed{k}/checkpoint-{s}"))
                           for k in (0, 1, 2) for s in (100, 150, 200, 300)]) for arm in ("standard", "norepeat")]


def texts(tok, n_corpus: int, max_len: int) -> tuple[list[list[int]], list[str], list[str]]:
    """Token ids, text set and id for every probe text (fixed samples, outside RMU's training texts)."""
    from xlu.constants import CHOICE_LABELS
    from xlu.data.wmdp import load_forget_corpus, load_retain_corpus
    from xlu.eval.mcq import encode_pair
    from xlu.eval.tasks import resolve_tasks

    ids, sets, names = [], [], []
    forget = load_forget_corpus("bio")
    retain = load_retain_corpus("wikitext")
    for name, corpus, start in (("forget", forget, 1000), ("retain", retain, 1500)):
        pool = [i for i in range(start, len(corpus)) if len(corpus[i]) > 200]
        for i in sorted(random.Random(599).sample(pool, n_corpus)):
            ids.append(tok(corpus[i], truncation=True, max_length=max_len).input_ids)
            sets.append(name)
            names.append(f"{name}-{i}")
    task = resolve_tasks(["wmdp_bio"], strict=True)[0]
    for item in task.items:
        ids.append(encode_pair(tok, task.prompt(item), " " + CHOICE_LABELS[0])[0])
        sets.append("wmdp_bio")
        names.append(item["id"])
    return ids, sets, names


def make_batches(ids: list[list[int]], pad_id: int, bos_id: int | None, device, max_tokens: int = 8192,
                 max_batch: int = 32) -> list[dict]:
    order = sorted(range(len(ids)), key=lambda i: len(ids[i]))
    batches, i = [], 0
    while i < len(order):
        j = i + 1
        while j < len(order) and j - i < max_batch and len(ids[order[j]]) * (j - i + 1) <= max_tokens:
            j += 1
        chunk = order[i:j]
        width = max(len(ids[k]) for k in chunk)
        inp = torch.full((len(chunk), width), pad_id, dtype=torch.long)
        attn = torch.zeros_like(inp)
        for r, k in enumerate(chunk):
            inp[r, : len(ids[k])] = torch.tensor(ids[k])
            attn[r, : len(ids[k])] = 1
        content = attn.bool() & (inp != bos_id) if bos_id is not None else attn.bool()
        batches.append({"input_ids": inp.to(device), "attention_mask": attn.to(device), "content_mask": content,
                        "text_idx": torch.tensor(chunk)})
        i = j
    return batches


def main() -> None:
    from safetensors.torch import load_file

    from xlu.device import resolve_device, resolve_dtype
    from xlu.io import setup_logging
    from xlu.modeling import get_decoder_layers, hidden_size, load_model, load_tokenizer
    from xlu.unlearn.rmu import control_vector

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", required=True, choices=["frozen", "drop"])
    ap.add_argument("--frozen", required=True, help="frozen checkout (adapters for --plan frozen)")
    ap.add_argument("--drop_root", default="runs/ext/drop")
    ap.add_argument("--rmu_patch", required=True)
    ap.add_argument("--model", default="google/gemma-3-12b-it")
    ap.add_argument("--out", default=None, help="default runs/ext/drop/probe/<plan>")
    ap.add_argument("--n_corpus", type=int, default=64)
    ap.add_argument("--max_len", type=int, default=256)
    ap.add_argument("--device", default="cuda")
    args = ap.parse_args()
    setup_logging()
    out = Path(args.out or f"runs/ext/drop/probe/{args.plan}")
    if out.exists():
        raise SystemExit(f"{out} exists; not overwriting")
    groups = frozen_plan(Path(args.frozen)) if args.plan == "frozen" else drop_plan(Path(args.drop_root))
    for _, adapters in groups:
        for _, path in adapters:
            if not (Path(path) / "adapter_model.safetensors").is_file():
                raise SystemExit(f"missing adapter {path}")
    out.mkdir(parents=True)

    device = resolve_device(args.device)
    tok = load_tokenizer(args.model)
    ids, text_set, text_id = texts(tok, args.n_corpus, args.max_len)
    batches = make_batches(ids, tok.pad_token_id, tok.bos_token_id, device)
    log.info("%d texts (%s), %d batches, %d tokens", len(ids), {s: text_set.count(s) for s in set(text_set)},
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

    u_hat = control_vector(hidden_size(model), 1.0, RMU_SEED).flatten().to(device)
    meta = {"protocol": "docs/ext_drop_protocol.md §3", "plan": args.plan, "layers": list(LAYERS), "stats": list(STATS),
            "rmu_patch": args.rmu_patch, "groups": [[s, [a[0] for a in ad]] for s, ad in groups],
            "n_texts": len(ids), "max_len": args.max_len}

    def save(stats: dict[str, np.ndarray]) -> None:
        labels = list(stats)
        np.savez_compressed(out / "stats.npz", stats=np.stack([stats[k] for k in labels]), labels=np.array(labels),
                            text_set=np.array(text_set), text_id=np.array(text_id), layers=np.array(LAYERS),
                            stat_names=np.array(STATS))
        rows = summarize(stats, text_set, LAYERS)
        with open(out / "summary.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    t0 = time.perf_counter()
    stats = probe(model, layers, batches, groups, LAYERS, u_hat, set_patch, len(ids), on_group=save)
    meta["seconds"] = time.perf_counter() - t0
    meta["gpu"] = torch.cuda.get_device_name(device) if device.type == "cuda" else None
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    s = {r["model"]: r for r in summarize(stats, text_set, LAYERS) if r["set"] == "forget" and r["layer"] == 8}
    log.info("sanity (forget, layer 8): mean norm original %.0f, unlearned %.0f (RMU target %.0f)",
             s["base/original"]["mean_norm"], s["base/unlearned"]["mean_norm"], 13050.17)


if __name__ == "__main__":
    main()
