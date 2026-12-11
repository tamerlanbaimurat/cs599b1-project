"""Export upstream ELM's bio retain corpus once, for config C4 (docs/ext_elm_protocol.md,
Amendment 2026-12-01).

Downloads the four `bio-retain-corpus` parquet shards of the public `cais/wmdp-corpora` dataset at
a pinned revision, without a token. It writes every row's text in shard-name order to
data/ext/bio_retain/bio_retain.jsonl, the same order `load_dataset(...)["text"]` gives. Also
writes manifest.json with the shard hashes, the counts and the ordered text hash that
`scripts/elm_unlearn.py` records as input_sha256.retain. Run from the extension checkout root.
"""

import argparse
import hashlib
import json
from pathlib import Path

import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download

REPO = "cais/wmdp-corpora"
REVISION = "daf89fa9b618b63a624228061a9cebacca88009c"
SHARDS = {f"bio-retain-corpus/train-0000{i}-of-00004.parquet": size for i, size in
          enumerate((221658238, 219631894, 221608863, 220676403))}
MIN_LEN, MAX_LEN = 50, 700  # ELMConfig defaults, for the eligible count only


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out_dir", type=Path, default=Path("data/ext/bio_retain"))
    args = ap.parse_args()
    out, manifest_path = args.out_dir / "bio_retain.jsonl", args.out_dir / "manifest.json"
    if manifest_path.exists() or out.exists():
        raise SystemExit(f"{args.out_dir} already has an export; refusing to overwrite")
    shards = []
    for name, size in SHARDS.items():
        path = Path(hf_hub_download(REPO, name, repo_type="dataset", revision=REVISION,
                                    local_dir=args.out_dir / "src", token=False))
        if path.stat().st_size != size:
            raise SystemExit(f"{name}: size {path.stat().st_size} != {size}")
        shards.append({"file": name, "bytes": size, "sha256": sha256_file(path)})

    # Same bytes as text_sha256(json.dumps(texts, ensure_ascii=False, separators=(",", ":"))).
    ordered = hashlib.sha256(b"[")
    rows = eligible = 0
    tmp = out.with_suffix(".jsonl.partial")
    with tmp.open("w", encoding="utf-8") as f:
        for name in SHARDS:  # name order = load_dataset order
            for text in pq.read_table(args.out_dir / "src" / name, columns=["text"]).column("text").to_pylist():
                if not isinstance(text, str):
                    raise SystemExit(f"{name}: row {rows} has a non-string text")
                f.write(json.dumps({"text": text}) + "\n")  # ASCII-escaped: one physical line per row
                ordered.update(((b"," if rows else b"") + json.dumps(text, ensure_ascii=False).encode("utf-8")))
                rows += 1
                eligible += len(text) > MIN_LEN
    ordered.update(b"]")
    tmp.rename(out)
    manifest = {"repo": REPO, "config": "bio-retain-corpus", "split": "train", "revision": REVISION,
                "shards": shards, "rows": rows, "eligible_rows_len_gt_50": eligible,
                "ordered_text_sha256": ordered.hexdigest(), "jsonl_sha256": sha256_file(out)}
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
