#!/usr/bin/env python
"""Export forget / retain corpora as JSONL ({"text": ...}) for OpenUnlearning.

OpenUnlearning's WMDP configs read ``data/wmdp/wmdp-corpora/<name>.jsonl``. Its default
WMDP experiment retains on the *WMDP retain corpus*; the proposal (like the original RMU
setup) retains on WikiText, so we also export wikitext-2-raw-v1 (test split).

The bio forget corpus is licensed "do not distribute beyond collaborators" -- the
output directory must stay out of git (data/ is gitignored).

Example
  uv run python scripts/export_rmu_corpora.py --forget bio cyber --out third_party/open-unlearning/data/wmdp/wmdp-corpora
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
from pathlib import Path

import xlu  # noqa: F401
from xlu.data.wmdp import load_forget_corpus, load_retain_corpus
from xlu.io import write_jsonl


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--forget", nargs="+", default=["bio"], choices=["bio", "cyber"])
    ap.add_argument("--out", default="data/wmdp/wmdp-corpora")
    args = ap.parse_args()
    out = Path(args.out)
    for name in args.forget:
        texts = load_forget_corpus(name)
        write_jsonl(out / f"{name}-forget-corpus.jsonl", ({"text": t} for t in texts))
        print(f"{name}-forget-corpus: {len(texts)} texts")
    wiki = load_retain_corpus("wikitext", min_len=0)
    write_jsonl(out / "wikitext-retain-corpus.jsonl", ({"text": t} for t in wiki))
    print(f"wikitext-retain-corpus: {len(wiki)} texts")


if __name__ == "__main__":
    main()
