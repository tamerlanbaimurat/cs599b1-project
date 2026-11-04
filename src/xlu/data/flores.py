"""FLORES-200 (NLLB Team, 2022) sentences for perplexity checks.

Primary source is the public tarball (no HF login needed). It is downloaded once into
its own directory under ``data/raw/flores200`` and only the needed language files are
extracted (with the tarfile 'data' filter). ``uz_cyrl`` is derived by transliterating
``uzn_Latn`` with :mod:`xlu.data.uz_translit` (FLORES has no Cyrillic Uzbek).
"""

from __future__ import annotations

import tarfile
import urllib.request
from pathlib import Path

from xlu.constants import DATA_DIR, FLORES_CODES, TRANSLITERATED
from xlu.data.uz_translit import latin_to_cyrillic

FLORES_URL = "https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz"
FLORES_DIR = DATA_DIR / "raw" / "flores200"


def _tarball(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    tar_path = path / "flores200_dataset.tar.gz"
    if not tar_path.exists():
        tmp = tar_path.with_suffix(".part")
        urllib.request.urlretrieve(FLORES_URL, tmp)  # noqa: S310 - fixed https URL
        tmp.rename(tar_path)
    return tar_path


def _extract(code: str, split: str, root: Path) -> Path:
    target = root / "flores200_dataset" / split / f"{code}.{split}"
    if target.exists():
        return target
    member_name = f"flores200_dataset/{split}/{code}.{split}"
    with tarfile.open(_tarball(root), "r:gz") as tar:
        try:
            member = tar.getmember(member_name)
        except KeyError:  # the official tarball stores names as "./flores200_dataset/..."
            member = tar.getmember("./" + member_name)
        try:
            tar.extract(member, path=root, filter="data")
        except TypeError:  # Python < 3.11.4 without extraction filters
            tar.extract(member, path=root)
    return target


def load_flores(lang: str, split: str = "devtest", root: Path = FLORES_DIR) -> list[str]:
    """Sentences for internal language key ``lang`` (en, ru, uz_latn, uz_cyrl, zh)."""
    if lang in TRANSLITERATED:
        return [latin_to_cyrillic(s) for s in load_flores(TRANSLITERATED[lang], split, root)]
    code = FLORES_CODES[lang]
    path = _extract(code, split, root)
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f]
