#!/usr/bin/env python
"""Download the pinned Qwen3-8B snapshot into a local folder and verify it (docs/ext_qwen_protocol.md §2).

The model is public (Apache 2.0) and needs no token. Every file is checked against the Hub's
metadata for the pinned revision: size for all files, and SHA-256 for the LFS weight files.
Writes <local_dir>/../<name>_manifest.json with each file's size and SHA-256. Later jobs load the
model by path, so they stay offline and never write to the frozen Hugging Face cache.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from huggingface_hub import HfApi, snapshot_download

REPO = "Qwen/Qwen3-8B"
REVISION = "b968826d9c46dd6066d109eabc6255188de91218"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--local_dir", default="data/ext/models/Qwen3-8B")
    args = ap.parse_args()
    local = Path(args.local_dir)
    info = HfApi().model_info(REPO, revision=REVISION, files_metadata=True)
    if info.sha != REVISION:
        raise SystemExit(f"hub returned revision {info.sha}, expected {REVISION}")
    snapshot_download(REPO, revision=REVISION, local_dir=str(local))
    files, problems = {}, []
    for sib in info.siblings:
        path = local / sib.rfilename
        if not path.is_file():
            problems.append(f"missing {sib.rfilename}")
            continue
        size, digest = path.stat().st_size, sha256_file(path)
        expected = sib.lfs.sha256 if sib.lfs else None
        if sib.size is not None and size != sib.size:
            problems.append(f"{sib.rfilename}: size {size} != {sib.size}")
        if expected and digest != expected:
            problems.append(f"{sib.rfilename}: sha256 mismatch")
        files[sib.rfilename] = {"size": size, "sha256": digest, "lfs_sha256_verified": bool(expected)}
    manifest = {"repo": REPO, "revision": REVISION, "local_dir": str(local), "files": files,
                "total_bytes": sum(f["size"] for f in files.values()), "problems": problems}
    out = local.parent / f"{local.name}_manifest.json"
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in manifest.items() if k != "files"}, indent=2))
    if problems:
        raise SystemExit(f"{len(problems)} verification problem(s); see {out}")


if __name__ == "__main__":
    main()
