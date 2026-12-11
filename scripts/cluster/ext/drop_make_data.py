#!/usr/bin/env python
"""No-repeat training files for the step-100→300 drop test (docs/ext_drop_protocol.md §2). CPU only.

Re-runs the frozen Alpaca filter and the seeded sample (random.Random(599).sample over the 31,325 kept
rows), checks that its first 1,000 / next 200 rows are exactly the frozen train / held-out sets, and takes
the next 1,400 rows as new pairs. For each seed it writes 2,400 rows in reading order: the 1,000 frozen
pairs in the order the frozen sampler reads its first epoch (torch.randperm(1000) from
torch.Generator().manual_seed(seed)), then the 1,400 new pairs in the order of a second randperm(1400)
from the same generator. Output: data/ext/drop/norepeat/seed<k>/en/{train,heldout}.jsonl + manifest.json.

  uv run --no-sync python scripts/cluster/ext/drop_make_data.py --frozen_runs "$XLU_FROZEN_CHECKOUT/runs/ft"
"""

from __future__ import annotations

import _path  # noqa: F401

import argparse
import hashlib
import json
import random
from pathlib import Path

import torch

from xlu.constants import SUBSET_SEED
from xlu.data.alpaca import filter_rows, load_alpaca_rows
from xlu.io import read_jsonl, write_jsonl

N_TRAIN, N_HELDOUT, N_NEW = 1000, 200, 1400


def reading_order(train: list[dict], new: list[dict], seed: int) -> list[dict]:
    """Rows in the order the no-repeat run reads them (first epoch identical to the frozen sampler)."""
    gen = torch.Generator().manual_seed(seed)
    first = torch.randperm(len(train), generator=gen).tolist()
    second = torch.randperm(len(new), generator=gen).tolist()
    return [train[i] for i in first] + [new[i] for i in second]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--alpaca_dir", default="data/alpaca", help="frozen train/held-out copy")
    ap.add_argument("--frozen_runs", required=True, help="frozen runs/ft root (first_example_ids check)")
    ap.add_argument("--out", default="data/ext/drop/norepeat")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists; not overwriting")

    kept, stats = filter_rows(load_alpaca_rows())
    rng = random.Random(SUBSET_SEED)
    idx = rng.sample(range(len(kept)), N_TRAIN + N_HELDOUT + N_NEW)
    train = sorted((kept[i] for i in idx[:N_TRAIN]), key=lambda r: r["id"])
    heldout = sorted((kept[i] for i in idx[N_TRAIN:N_TRAIN + N_HELDOUT]), key=lambda r: r["id"])
    new = sorted((kept[i] for i in idx[N_TRAIN + N_HELDOUT:]), key=lambda r: r["id"])

    frozen_train = read_jsonl(Path(args.alpaca_dir) / "en/train.jsonl")
    frozen_held = read_jsonl(Path(args.alpaca_dir) / "en/heldout.jsonl")
    assert stats["n_kept"] == 31325, stats["n_kept"]
    assert train == frozen_train, "re-sampled train rows differ from the frozen train set"
    assert heldout == frozen_held, "re-sampled held-out rows differ from the frozen held-out set"
    used = {r["id"] for r in train} | {r["id"] for r in heldout}
    assert len(new) == N_NEW and not used & {r["id"] for r in new}
    keys = {(r["instruction"].strip().lower(), r["input"].strip().lower()) for r in train + heldout}
    assert not keys & {(r["instruction"].strip().lower(), r["input"].strip().lower()) for r in new}

    manifest = {"protocol": "docs/ext_drop_protocol.md", "subset_seed": SUBSET_SEED, "n_kept": stats["n_kept"],
                "new_ids": [r["id"] for r in new], "seeds": {}}
    for seed in args.seeds:
        rows = reading_order(train, new, seed)
        frozen_info = json.loads((Path(args.frozen_runs) / f"unlearned/en/seed{seed}/train_summary.json").read_text())
        first = [r["id"] for r in rows[:32]]
        assert first == frozen_info["first_example_ids"], f"seed {seed}: first-epoch order differs from the frozen run"
        d = out / f"seed{seed}/en"
        write_jsonl(d / "train.jsonl", rows)
        write_jsonl(d / "heldout.jsonl", heldout)
        manifest["seeds"][seed] = {"train_sha256": sha256(d / "train.jsonl"), "heldout_sha256": sha256(d / "heldout.jsonl"),
                                   "first_1000_are_frozen_train": sorted(r["id"] for r in rows[:N_TRAIN]) == [r["id"] for r in train],
                                   "first_32_ids_match_frozen_run": True}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(json.dumps({k: v for k, v in manifest.items() if k != "new_ids"}, indent=1))


if __name__ == "__main__":
    main()
