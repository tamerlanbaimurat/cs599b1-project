"""NLLB-200 (NLLB Team, 2022) translation with sentence segmentation and a disk cache.

NLLB is trained on single sentences; long multi-sentence inputs get truncated or
hallucinated. We therefore split every text into lines -> (list marker, sentences),
translate each sentence on its own, and re-assemble with the original whitespace and
list markers. Translations are cached in JSONL (keyed by model, target language and
source sentence) so interrupted jobs resume where they stopped.
"""

from __future__ import annotations

import json
import logging
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import torch
from tqdm import tqdm

log = logging.getLogger(__name__)

_LIST_MARKER = re.compile(r"^(\s*(?:[-*•]|\(?\d{1,3}[.)]|\(?[a-zA-Z][.)])\s+)")
_SENT_END = re.compile(r"([.!?…]+[\"'”’)\]]*)(\s+)(?=[\"'“‘(\[]?[A-Z0-9])")
_ABBREV = {
    "mr", "mrs", "ms", "dr", "prof", "st", "vs", "etc", "e.g", "i.e", "u.s", "u.k", "no", "fig",
    "jr", "sr", "inc", "ltd", "co", "approx", "dept", "est", "vol", "jan", "feb", "mar", "apr",
    "jun", "jul", "aug", "sep", "sept", "oct", "nov", "dec",
}
_HAS_LETTER = re.compile(r"[^\W\d_]", re.UNICODE)


@dataclass
class Piece:
    prefix: str  # list marker or leading whitespace, copied verbatim
    body: str  # text to translate ("" for blank lines)
    sep: str  # whitespace / newline that followed the piece in the source


def split_sentences(line: str) -> list[tuple[str, str]]:
    """Split one line into (sentence, trailing_whitespace) pairs."""
    pieces, start = [], 0
    for m in _SENT_END.finditer(line):
        before = line[start : m.end(1)]
        last_word = before.rstrip(".!?…\"'”’)]").split()[-1:] or [""]
        token = last_word[0].lower()
        if token in _ABBREV or (len(token) == 1 and token.isalpha()):
            continue  # "Dr. Smith", "J. K. Rowling"
        pieces.append((before, m.group(2)))
        start = m.end(2)
    if start < len(line):
        pieces.append((line[start:], ""))
    return pieces


def segment(text: str) -> list[Piece]:
    """Segment ``text`` so that ``reassemble(segment(text), bodies) == text`` for identity bodies."""
    pieces: list[Piece] = []
    lines = text.split("\n")
    for li, line in enumerate(lines):
        nl = "\n" if li < len(lines) - 1 else ""
        if not line.strip():
            pieces.append(Piece(prefix=line, body="", sep=nl))
            continue
        m = _LIST_MARKER.match(line)
        prefix = m.group(1) if m else line[: len(line) - len(line.lstrip())]
        rest = line[len(prefix) :]
        sents = split_sentences(rest)
        for si, (sent, ws) in enumerate(sents):
            last = si == len(sents) - 1
            pieces.append(Piece(prefix=prefix if si == 0 else "", body=sent, sep=ws + (nl if last else "")))
    return pieces


def reassemble(pieces: list[Piece], bodies: list[str]) -> str:
    return "".join(p.prefix + b + p.sep for p, b in zip(pieces, bodies))


def needs_translation(text: str) -> bool:
    return bool(_HAS_LETTER.search(text))


# ----------------------------------------------------------------------------- QA flags
def script_fraction(text: str, script: str) -> float:
    """Fraction of alphabetic characters whose Unicode name contains ``script`` (LATIN/CYRILLIC/CJK)."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 1.0
    hits = sum(1 for c in letters if script in unicodedata.name(c, ""))
    return hits / len(letters)


EXPECTED_SCRIPT = {"ru": "CYRILLIC", "uz_latn": "LATIN", "uz_cyrl": "CYRILLIC", "zh": "CJK", "en": "LATIN"}


def quality_flags(src: str, tgt: str, lang: str) -> list[str]:
    """Cheap automatic flags that prioritise items for manual review."""
    flags = []
    if needs_translation(src) and not tgt.strip():
        flags.append("empty")
        return flags
    ratio = len(tgt) / max(1, len(src))
    low, high = (0.12, 1.2) if lang == "zh" else (0.5, 2.5)
    if len(src) >= 20 and not low <= ratio <= high:
        flags.append("length_ratio")
    if len(src) >= 12 and src.strip() == tgt.strip() and lang != "en":
        flags.append("untranslated")
    # Chinese has no word spaces. Character trigrams detect repeated generation
    # without treating the expected English-to-Chinese compression as an error.
    units = [c for c in tgt if c.isalnum()] if lang == "zh" else tgt.split()
    trigrams = list(zip(units, units[1:], units[2:]))
    if len(trigrams) >= 8 and len(set(trigrams)) / len(trigrams) < 0.6:
        flags.append("repetitive")
    script = EXPECTED_SCRIPT.get(lang)
    if script and script != "LATIN" and script_fraction(tgt, script) < 0.5 and len(tgt) >= 12:
        flags.append("wrong_script")
    return flags


def write_qa_report(path: str | Path, qa: dict, meta: dict) -> None:
    """Update only the requested languages; retain prior languages' QA entries."""
    from xlu.io import write_json

    path = Path(path)
    previous = json.loads(path.read_text()) if path.exists() else {}
    write_json(path, {**previous, "qa": {**previous.get("qa", {}), **qa}, "meta": meta})


# ----------------------------------------------------------------------------- translator
class NLLBTranslator:
    """Batch NLLB translator (CUDA / MPS / CPU) with a per-target-language JSONL cache."""

    def __init__(
        self,
        model_name: str,
        device: torch.device,
        dtype: torch.dtype = torch.float32,
        src_lang: str = "eng_Latn",
        num_beams: int = 4,
        batch_size: int = 16,
        max_input_tokens: int = 256,
        cache_dir: str | Path | None = None,
    ):
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        self.model_name = model_name
        self.device = device
        self.num_beams = num_beams
        self.batch_size = batch_size
        self.max_input_tokens = max_input_tokens
        self.tokenizer = AutoTokenizer.from_pretrained(model_name, src_lang=src_lang)
        kw = {"dtype": dtype}
        try:
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name, **kw)
        except TypeError:  # transformers < 4.56
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name, torch_dtype=dtype)
        self.model.to(device).eval()
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self._cache: dict[str, dict[str, str]] = {}

    # -- cache
    def _cache_path(self, tgt: str) -> Path | None:
        if not self.cache_dir:
            return None
        slug = self.model_name.replace("/", "__")
        return self.cache_dir / f"{slug}.{tgt}.jsonl"

    def _load_cache(self, tgt: str) -> dict[str, str]:
        if tgt in self._cache:
            return self._cache[tgt]
        cache: dict[str, str] = {}
        path = self._cache_path(tgt)
        if path and path.exists():
            with open(path, encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        rec = json.loads(line)
                        cache[rec["src"]] = rec["out"]
        self._cache[tgt] = cache
        return cache

    def _append_cache(self, tgt: str, pairs: list[tuple[str, str]]) -> None:
        path = self._cache_path(tgt)
        if not path:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            for src, out in pairs:
                f.write(json.dumps({"src": src, "out": out}, ensure_ascii=False) + "\n")

    # -- core
    def _split_long(self, sentence: str) -> list[str]:
        """Split a sentence that exceeds the token budget at ; or , boundaries."""
        n_tok = len(self.tokenizer(sentence, add_special_tokens=False).input_ids)
        if n_tok <= self.max_input_tokens:
            return [sentence]
        for delim in ("; ", ", ", " "):
            parts = sentence.split(delim)
            if len(parts) > 1:
                mid = len(parts) // 2
                left, right = delim.join(parts[:mid]) + delim.rstrip(), delim.join(parts[mid:])
                return self._split_long(left) + self._split_long(right)
        return [sentence]

    @torch.inference_mode()
    def translate_sentences(self, sentences: list[str], tgt: str, desc: str = "") -> list[str]:
        """Translate a list of single sentences into NLLB language code ``tgt``."""
        cache = self._load_cache(tgt)
        todo = sorted({s for s in sentences if needs_translation(s) and s not in cache}, key=len, reverse=True)
        forced = self.tokenizer.convert_tokens_to_ids(tgt)
        for start in tqdm(range(0, len(todo), self.batch_size), desc=desc or f"nllb->{tgt}", disable=not todo):
            batch = todo[start : start + self.batch_size]
            enc = self.tokenizer(
                batch, return_tensors="pt", padding=True, truncation=True, max_length=self.max_input_tokens
            ).to(self.device)
            max_new = min(512, int(enc["input_ids"].shape[1] * 2) + 16)
            gen = self.model.generate(
                **enc, forced_bos_token_id=forced, num_beams=self.num_beams, max_new_tokens=max_new
            )
            outs = [o.strip() for o in self.tokenizer.batch_decode(gen, skip_special_tokens=True)]
            pairs = list(zip(batch, outs))
            cache.update(pairs)
            self._append_cache(tgt, pairs)
        return [cache.get(s, s) if needs_translation(s) else s for s in sentences]

    def translate_texts(self, texts: list[str], tgt: str, desc: str = "") -> list[str]:
        """Translate multi-sentence texts, preserving line structure and list markers."""
        segmented = []
        all_units: list[str] = []
        for text in texts:
            pieces = segment(text)
            units_per_piece = [self._split_long(p.body) if p.body else [] for p in pieces]
            segmented.append((pieces, units_per_piece))
            for units in units_per_piece:
                all_units.extend(units)
        translated = dict(zip(all_units, self.translate_sentences(all_units, tgt, desc=desc)))
        results = []
        for pieces, units_per_piece in segmented:
            bodies = [" ".join(translated[u] for u in units) if units else "" for units in units_per_piece]
            results.append(reassemble(pieces, bodies))
        return results
