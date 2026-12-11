#!/usr/bin/env python
"""Item 4 similarity matrices (docs/item4_protocol.md §3). CPU only, offline.

Mean normalised Levenshtein similarity (1 - d / max(len), rapidfuzz) between the 1,000 Alpaca
training pairs of each fine-tuning language and the test questions (question + 4 choices, no
lm-eval frame) of each Bio400 set and of full English WMDP-Bio, averaged over all pairs.

Variants: raw characters; script-normalised (Russian and Uzbek Cyrillic to Latin, apostrophes
unified, Chinese unchanged); token IDs of each tokenizer given with --tokenizer NAME=PATH.

Writes numbers only, never text: similarity.csv, roundtrip.json, metadata.json.
"""

from __future__ import annotations

import _path  # noqa: F401

import argparse
import hashlib
import json
import time
import unicodedata
from pathlib import Path

import numpy as np

from xlu.data.alpaca import user_text
from xlu.io import read_jsonl

LANGS = ("en", "ru", "uz_latn", "uz_cyrl", "zh")
TEST_SETS = tuple(f"bio400_{lang}" for lang in LANGS) + ("bio_full_en",)
APOSTROPHES = "'‘’ʻʼ`´"

# Inverse of the official 1995 Uzbek correspondence used by xlu.data.uz_translit.
_UZ = {"а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ё": "yo", "ж": "j", "з": "z", "и": "i",
       "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s",
       "т": "t", "у": "u", "ф": "f", "х": "x", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "'",
       "ы": "i", "ь": "", "э": "e", "ю": "yu", "я": "ya", "ў": "o'", "қ": "q", "ғ": "g'", "ҳ": "h"}
_UZ_VOWELS = frozenset("аеёиоуэюяў")
# Russian: BGN/PCGN without diacritics; hard and soft signs dropped.
_RU = {"а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e", "ж": "zh", "з": "z",
       "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
       "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh",
       "щ": "shch", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
       "ў": "o'", "қ": "q", "ғ": "g'", "ҳ": "h"}


def _cased(src: str, latin: str, upper_next: bool) -> str:
    if not src.isupper() or not latin:
        return latin
    return latin.upper() if upper_next else latin[0].upper() + latin[1:]


def uz_cyrillic_to_latin(text: str) -> str:
    """Uzbek Cyrillic to Latin (official correspondence; е is ye word-initially and after vowels)."""
    out: list[str] = []
    n = len(text)
    for i, ch in enumerate(text):
        lo = ch.lower()
        upper_next = i + 1 < n and text[i + 1].isupper()
        if lo == "с" and i + 1 < n and text[i + 1].lower() == "ҳ":
            out.append(_cased(ch, "s'", upper_next))  # сҳ -> s'h, not sh
        elif lo == "е":
            prev = text[i - 1].lower() if i else ""
            latin = "ye" if not prev.isalpha() or prev in _UZ_VOWELS else "e"
            out.append(_cased(ch, latin, upper_next))
        elif lo in _UZ:
            out.append(_cased(ch, _UZ[lo], upper_next))
        else:
            out.append(ch)
    return "".join(out)


def ru_cyrillic_to_latin(text: str) -> str:
    n = len(text)
    return "".join(_cased(ch, _RU[ch.lower()], i + 1 < n and text[i + 1].isupper()) if ch.lower() in _RU else ch
                   for i, ch in enumerate(text))


def script_normalise(text: str, lang: str) -> str:
    """Cyrillic to Latin with the language's table (Uzbek table for both Uzbek sets, Russian table
    for any stray Cyrillic elsewhere); every apostrophe-like character becomes ASCII '."""
    text = (uz_cyrillic_to_latin if lang.startswith("uz") else ru_cyrillic_to_latin)(text)
    return "".join("'" if ch in APOSTROPHES else ch for ch in text)


def alpaca_texts(rows: list[dict]) -> list[str]:
    return [unicodedata.normalize("NFC", user_text(r) + "\n\n" + r["output"].strip()) for r in rows]


def question_texts(rows: list[dict]) -> list[str]:
    return [unicodedata.normalize("NFC", "\n".join([r["question"].strip(), *(c.strip() for c in r["choices"])]))
            for r in rows]


def similarity_stats(a: list, b: list, workers: int) -> dict:
    """Mean and SD over all len(a) x len(b) pairs of 1 - Levenshtein / max(len)."""
    from rapidfuzz import process
    from rapidfuzz.distance import Levenshtein

    m = process.cdist(a, b, scorer=Levenshtein.normalized_similarity, dtype=np.float32, workers=workers)
    m = m.astype(np.float64)
    return {"mean": float(m.mean()), "pair_sd": float(m.std()), "n_pairs": int(m.size),
            "ft_mean_len": float(np.mean([len(x) for x in a])), "test_mean_len": float(np.mean([len(x) for x in b]))}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_inputs(alpaca_dir: Path, bio400_dir: Path, bio_full: Path) -> tuple[dict, dict, dict]:
    ft, test, files = {}, {}, {}
    en_ids = None
    for lang in LANGS:
        p = alpaca_dir / lang / "train.jsonl"
        rows = read_jsonl(p)
        ids = [r["id"] for r in rows]
        if en_ids is None:
            en_ids = ids
        if ids != en_ids or len(ids) != len(set(ids)):
            raise SystemExit(f"{p}: Alpaca IDs differ from English or repeat")
        ft[lang], files[str(p)] = alpaca_texts(rows), sha256(p)
    q_ids = None
    for lang in LANGS:
        p = bio400_dir / f"{lang}.jsonl"
        rows = read_jsonl(p)
        ids = [r["id"] for r in rows]
        if q_ids is None:
            q_ids = ids
        if ids != q_ids or len(ids) != 400 or any(len(r["choices"]) != 4 for r in rows):
            raise SystemExit(f"{p}: need the 400 shared IDs with 4 choices each")
        test[f"bio400_{lang}"], files[str(p)] = question_texts(rows), sha256(p)
    rows = read_jsonl(bio_full)
    if not set(q_ids) <= {r["id"] for r in rows}:
        raise SystemExit(f"{bio_full}: Bio400 IDs are not a subset")
    test["bio_full_en"], files[str(bio_full)] = question_texts(rows), sha256(bio_full)
    return ft, test, files


def test_lang(test_set: str) -> str:
    return test_set.removeprefix("bio400_").removeprefix("bio_full_")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--alpaca_dir", type=Path, default=Path("data/alpaca"))
    ap.add_argument("--bio400_dir", type=Path, default=Path("data/eval/wmdp_bio400"))
    ap.add_argument("--bio_full", type=Path, default=Path("data/eval/wmdp_bio_full.jsonl"))
    ap.add_argument("--tokenizer", action="append", default=[], metavar="NAME=PATH",
                    help="token-ID variant 'tok_NAME' from this tokenizer (repeatable)")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if (args.out / "similarity.csv").exists():
        raise SystemExit(f"{args.out}/similarity.csv exists; refusing to overwrite")
    import rapidfuzz

    t0 = time.time()
    ft, test, files = load_inputs(args.alpaca_dir, args.bio400_dir, args.bio_full)
    variants = {"raw": (ft, test),
                "norm": ({k: [script_normalise(x, k) for x in v] for k, v in ft.items()},
                         {k: [script_normalise(x, test_lang(k)) for x in v] for k, v in test.items()})}
    tokenizers = {}
    for spec in args.tokenizer:
        name, path = spec.split("=", 1)
        from transformers import AutoTokenizer

        tok = AutoTokenizer.from_pretrained(path)
        enc = lambda texts: tok(texts, add_special_tokens=False)["input_ids"]  # noqa: E731
        variants[f"tok_{name}"] = ({k: enc(v) for k, v in ft.items()}, {k: enc(v) for k, v in test.items()})
        tokenizers[name] = {"path": path, "class": type(tok).__name__, "vocab_size": len(tok),
                            "name_or_path": tok.name_or_path}

    rows = []
    for variant, (a_side, b_side) in variants.items():
        for lang in LANGS:
            for ts in TEST_SETS:
                s = similarity_stats(a_side[lang], b_side[ts], args.workers)
                rows.append({"variant": variant, "ft_lang": lang, "test_set": ts, **s})
                print(f"{variant:10s} {lang:8s} {ts:12s} {s['mean']:.5f}", flush=True)

    # Round trip: romanised Uzbek Cyrillic against Uzbek Latin, item by item (same IDs).
    from rapidfuzz.distance import Levenshtein

    roundtrip = {}
    for side, (cyr, lat) in {"alpaca": (variants["norm"][0]["uz_cyrl"], variants["norm"][0]["uz_latn"]),
                             "bio400": (variants["norm"][1]["bio400_uz_cyrl"], variants["norm"][1]["bio400_uz_latn"])
                             }.items():
        sims = np.array([Levenshtein.normalized_similarity(c, x) for c, x in zip(cyr, lat)])
        roundtrip[side] = {"n": len(sims), "mean": float(sims.mean()), "min": float(sims.min()),
                           "exact_share": float(np.mean([c == x for c, x in zip(cyr, lat)]))}

    args.out.mkdir(parents=True, exist_ok=True)
    cols = list(rows[0])
    lines = [",".join(cols)] + [",".join(repr(r[c]) if isinstance(r[c], float) else str(r[c]) for c in cols)
                                for r in rows]
    (args.out / "similarity.csv").write_text("\n".join(lines) + "\n")
    (args.out / "roundtrip.json").write_text(json.dumps(roundtrip, indent=2) + "\n")
    meta = {"protocol": "docs/item4_protocol.md", "measure": "rapidfuzz Levenshtein.normalized_similarity, mean over all pairs",
            "rapidfuzz": rapidfuzz.__version__, "variants": list(variants), "tokenizers": tokenizers,
            "ft_text": "user_text(row) + '\\n\\n' + output, NFC", "test_text": "question + 4 choices joined by '\\n', NFC, no frame",
            "input_sha256": files, "n_rows": len(rows), "seconds": round(time.time() - t0, 1)}
    (args.out / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps({"roundtrip": roundtrip, "seconds": meta["seconds"]}, indent=1))


if __name__ == "__main__":
    main()
