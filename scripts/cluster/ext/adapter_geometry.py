#!/usr/bin/env python
"""Part G of docs/ext_final_runs_protocol.md: geometry of the saved LoRA updates (CPU, no model forward).

For every adapter, ΔW = (α/r)·B·A for each LoRA module. RMU's edit is D_l = W_unlearned − W_original on
mlp.down_proj at layers 6–8, and û is RMU's control direction (seed 42). Per adapter the job writes:

  norm2_all / norm2_d678   ‖ΔW‖² over all modules / over down_proj 6–8
  ipD_l                    ⟨ΔW_l, D_l⟩ for l = 6, 7, 8 (down_proj)
  ipu_l, uDW2_l            ⟨ûᵀΔW_l, ûᵀD_l⟩ and ‖ûᵀΔW_l‖²
  effrank_all / _d678      mean effective rank (exp entropy of σ²/Σσ²)

Per pair of languages (same model, start, seed and step) it writes ⟨ΔW_x, ΔW_y⟩ over all modules and over
down_proj 6–8, and per layer in pairs_by_layer.npz. Only numbers are written (runs/ext/geometry/).

  uv run --no-sync python scripts/cluster/ext/adapter_geometry.py --frozen "$XLU_FROZEN_CHECKOUT" \
      --qwen_model data/ext/models/Qwen3-8B --out runs/ext/geometry
"""

from __future__ import annotations

import _path  # noqa: F401

import argparse
import csv
import hashlib
import json
import logging
import re
import time
from pathlib import Path

import numpy as np
import torch

log = logging.getLogger("adapter_geometry")

LANGS = ("en", "ru", "uz_latn", "uz_cyrl", "zh")
STEPS = (10, 30, 100, 300)
RMU_LAYERS = (6, 7, 8)
RMU_SEED = 42
PATCH_SHA = {"gemma": "f775517a20ec0381a7dfb279893581bf9b044af4cd3535ddc133cfa07dc241f0",
             "qwen": "65eea1864b9626e7943d7aa6aff9b991d7624991c1123880a90ad4dbf4c370c2"}
_KEY = re.compile(r"layers\.(\d+)\.(self_attn|mlp)\.(\w+)\.lora_([AB])\.weight$")

Module = tuple[int, str]  # (layer, projection)


def lora_factors(path: Path) -> tuple[dict[Module, tuple[torch.Tensor, torch.Tensor]], float]:
    """{(layer, proj): (A [r, in], B [out, r])} in float32, and the scale α/r."""
    from safetensors.torch import load_file

    cfg = json.loads((path / "adapter_config.json").read_text())
    scale = float(cfg["lora_alpha"]) / float(cfg["r"])
    parts: dict[Module, dict[str, torch.Tensor]] = {}
    for key, value in load_file(str(path / "adapter_model.safetensors")).items():
        m = _KEY.search(key)
        if m is None or "vision" in key:
            raise ValueError(f"unexpected adapter key {key}")
        parts.setdefault((int(m.group(1)), m.group(3)), {})[m.group(4)] = value.float()
    return {mod: (p["A"], p["B"]) for mod, p in parts.items()}, scale


def module_norm2(A: torch.Tensor, B: torch.Tensor, s: float) -> float:
    """‖s·B·A‖_F² without forming the product."""
    return float(s * s * torch.trace((B.T @ B) @ (A @ A.T)))


def pair_ip(Ax, Bx, sx, Ay, By, sy) -> float:
    """⟨sx·Bx·Ax, sy·By·Ay⟩_F."""
    return float(sx * sy * torch.trace((By.T @ Bx) @ (Ax @ Ay.T)))


def singular_values(A: torch.Tensor, B: torch.Tensor, s: float) -> torch.Tensor:
    _, rb = torch.linalg.qr(B)
    _, ra = torch.linalg.qr(A.T)
    return torch.linalg.svdvals(s * rb @ ra.T)


def effective_rank(sv: torch.Tensor) -> float:
    p = sv.double() ** 2
    p = p[p > 0] / p.sum()
    return float(torch.exp(-(p * p.log()).sum())) if len(p) else 0.0


def dense_ip(A: torch.Tensor, B: torch.Tensor, s: float, D: torch.Tensor) -> float:
    """⟨s·B·A, D⟩_F = s·Σ (Bᵀ D) ⊙ A."""
    return float(s * ((B.T @ D) * A).sum())


def u_write(A: torch.Tensor, B: torch.Tensor, s: float, u: torch.Tensor, uD: torch.Tensor) -> tuple[float, float]:
    """(⟨ûᵀΔW, ûᵀD⟩, ‖ûᵀΔW‖²) with ûᵀΔW = s·(ûᵀB)·A."""
    row = s * (u @ B) @ A
    return float(row @ uD), float(row @ row)


def adapter_row(factors: dict, s: float, D: dict[int, torch.Tensor], u: torch.Tensor, uD: dict[int, torch.Tensor]) -> dict:
    row = {"norm2_all": 0.0, "norm2_d678": 0.0}
    ranks_all, ranks_d = [], []
    for (layer, proj), (A, B) in factors.items():
        n2 = module_norm2(A, B, s)
        row["norm2_all"] += n2
        er = effective_rank(singular_values(A, B, s))
        ranks_all.append(er)
        if proj == "down_proj" and layer in D:
            row["norm2_d678"] += n2
            ranks_d.append(er)
            row[f"ipD_{layer}"] = dense_ip(A, B, s, D[layer])
            row[f"ipu_{layer}"], row[f"uDW2_{layer}"] = u_write(A, B, s, u, uD[layer])
    missing = [l for l in D if f"ipD_{l}" not in row]
    if missing:
        raise ValueError(f"adapter has no down_proj LoRA at layers {missing}")
    row["effrank_all"] = float(np.mean(ranks_all))
    row["effrank_d678"] = float(np.mean(ranks_d))
    row["n_modules"] = len(factors)
    return row


def pair_row(fx: dict, sx: float, fy: dict, sy: float, n_layers: int) -> tuple[float, float, np.ndarray]:
    if fx.keys() != fy.keys():
        raise ValueError("adapters target different modules")
    by_layer = np.zeros(n_layers)
    d678 = 0.0
    for mod, (Ax, Bx) in fx.items():
        Ay, By = fy[mod]
        ip = pair_ip(Ax, Bx, sx, Ay, By, sy)
        by_layer[mod[0]] += ip
        if mod[1] == "down_proj" and mod[0] in RMU_LAYERS:
            d678 += ip
    return float(by_layer.sum()), d678, by_layer


def original_down_proj(model_dir: Path, layers=RMU_LAYERS) -> dict[int, torch.Tensor]:
    from safetensors import safe_open

    found: dict[int, torch.Tensor] = {}
    for shard in sorted(model_dir.glob("*.safetensors")):
        with safe_open(str(shard), framework="pt") as f:
            for key in f.keys():
                for li in layers:
                    if key.endswith(f"layers.{li}.mlp.down_proj.weight") and "vision" not in key:
                        if li in found:
                            raise ValueError(f"two weights for layer {li}: {key}")
                        found[li] = f.get_tensor(key).float()
    if sorted(found) != list(layers):
        raise ValueError(f"original down_proj not found for layers {set(layers) - set(found)} in {model_dir}")
    return found


def rmu_edit(model_dir: Path, patch: Path, model: str) -> dict[int, torch.Tensor]:
    from safetensors.torch import load_file

    sha = hashlib.sha256(patch.read_bytes()).hexdigest()
    if sha != PATCH_SHA[model]:
        raise SystemExit(f"{model} RMU patch hash {sha} != {PATCH_SHA[model]}")
    orig = original_down_proj(model_dir)
    unl = {int(k.split(".")[1]): v.float() for k, v in load_file(str(patch)).items()}
    if sorted(unl) != list(RMU_LAYERS):
        raise ValueError(f"patch layers {sorted(unl)}")
    return {li: unl[li] - orig[li] for li in RMU_LAYERS}


def plan(model: str, ft_root: Path) -> list[tuple[str, int, int, list[tuple[str, Path]]]]:
    """Groups (start, seed, step, [(lang, adapter dir)]) of adapters compared with each other."""
    seeds = {"gemma": {"unlearned": range(5), "original": range(3)}, "qwen": {"unlearned": range(3), "original": range(1)}}[model]
    return [(start, k, s, [(lang, ft_root / start / lang / f"seed{k}" / f"checkpoint-{s}") for lang in LANGS])
            for start in ("unlearned", "original") for k in seeds[start] for s in STEPS]


def main() -> None:
    from huggingface_hub import snapshot_download

    from xlu.io import setup_logging
    from xlu.unlearn.rmu import control_vector

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frozen", required=True, type=Path, help="frozen checkout (Gemma adapters and RMU patch)")
    ap.add_argument("--qwen_root", default="runs/ext/qwen", type=Path)
    ap.add_argument("--qwen_model", default="data/ext/models/Qwen3-8B", type=Path)
    ap.add_argument("--gemma_model", default="google/gemma-3-12b-it")
    ap.add_argument("--out", default="runs/ext/geometry", type=Path)
    ap.add_argument("--models", nargs="+", default=["gemma", "qwen"])
    args = ap.parse_args()
    setup_logging()
    torch.set_grad_enabled(False)
    if args.out.exists():
        raise SystemExit(f"{args.out} exists; not overwriting")
    setup = {
        "gemma": (Path(snapshot_download(args.gemma_model, local_files_only=True)),
                  args.frozen / "runs/rmu/gemma12b_bio/rmu_patch.safetensors", args.frozen / "runs/ft"),
        "qwen": (args.qwen_model, args.qwen_root / "rmu/rmu_patch.safetensors", args.qwen_root / "ft"),
    }
    plans = {m: plan(m, setup[m][2]) for m in args.models}
    for groups in plans.values():
        for _, _, _, members in groups:
            for _, path in members:
                for name in ("adapter_model.safetensors", "adapter_config.json"):
                    if not (path / name).is_file():
                        raise SystemExit(f"missing {path / name}")
    args.out.mkdir(parents=True)

    adapter_rows, pair_rows, layer_arrays, meta = [], [], {}, {"protocol": "docs/ext_final_runs_protocol.md §1", "models": {}}
    t0 = time.perf_counter()
    for model in args.models:
        model_dir, patch, _ = setup[model]
        D = rmu_edit(model_dir, patch, model)
        u = control_vector(next(iter(D.values())).shape[0], 1.0, RMU_SEED).flatten().float()
        uD = {li: u @ D[li] for li in RMU_LAYERS}
        meta["models"][model] = {"patch": str(patch), "D_norm2": {li: float((D[li] ** 2).sum()) for li in RMU_LAYERS},
                                 "uD_norm2": {li: float(uD[li] @ uD[li]) for li in RMU_LAYERS},
                                 "groups": len(plans[model])}
        n_layers = None
        for start, seed, step, members in plans[model]:
            tg = time.perf_counter()
            loaded = {}
            for lang, path in members:
                factors, s = lora_factors(path)
                n_layers = n_layers or 1 + max(mod[0] for mod in factors)
                loaded[lang] = (factors, s)
                row = {"model": model, "start": start, "lang": lang, "seed": seed, "step": step, "scale": s}
                row.update(adapter_row(factors, s, D, u, uD))
                adapter_rows.append(row)
            for i, x in enumerate(LANGS):
                for y in LANGS[i:]:
                    ip_all, ip_d, by_layer = pair_row(*loaded[x], *loaded[y], n_layers)
                    pair_rows.append({"model": model, "start": start, "seed": seed, "step": step, "lang_x": x, "lang_y": y,
                                      "ip_all": ip_all, "ip_d678": ip_d})
                    layer_arrays[f"{model}/{start}/seed{seed}/step{step}/{x}|{y}"] = by_layer
            log.info("%s %s seed%d step%d: %d adapters in %.0f s", model, start, seed, step, len(members), time.perf_counter() - tg)
    meta["seconds"] = time.perf_counter() - t0
    for name, rows in (("adapters.csv", adapter_rows), ("pairs.csv", pair_rows)):
        if any(r.keys() != rows[0].keys() for r in rows):
            raise ValueError(f"{name}: rows have different columns")
        with open(args.out / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    width = max(len(v) for v in layer_arrays.values())  # Gemma 48 layers, Qwen 36 (NaN-padded)
    values = np.full((len(layer_arrays), width), np.nan)
    for i, v in enumerate(layer_arrays.values()):
        values[i, : len(v)] = v
    np.savez_compressed(args.out / "pairs_by_layer.npz", keys=np.array(list(layer_arrays)), values=values)
    (args.out / "meta.json").write_text(json.dumps(meta, indent=1))
    log.info("done: %d adapters, %d pairs, %.0f s", len(adapter_rows), len(pair_rows), meta["seconds"])


if __name__ == "__main__":
    main()
