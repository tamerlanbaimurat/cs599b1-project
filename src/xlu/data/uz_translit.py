"""Rule-based Uzbek Latin -> Cyrillic transliteration.

Implements the official 1995 Latin <-> Cyrillic correspondence plus the usual
context rules. The reverse direction is lossy in a few loanword spellings (Latin does
not mark Russian ``ь``/``ц`` consistently); those cases are rare and documented here.

Rules (applied left to right, longest match first, case follows the first letter):
  o' / g' (any apostrophe-like char)  -> ў / ғ
  s'h                                 -> сҳ     (apostrophe separates s+h, e.g. Is'hoq)
  sh, ch                              -> ш, ч
  yo (not o'), yu, ya, ye             -> ё, ю, я, е
  ts word-initially, or before i+vowel -> ц      (tsement, operatsiya, revolyutsion)
  e word-initially or after a/o/u/e/o' -> э      (eshik, poeziya); otherwise е
  apostrophe after a letter            -> ъ      (tutuq belgisi: ma'no -> маъно)
  h -> ҳ, x -> х, q -> қ, y -> й, j -> ж, c -> ц, w -> в, other letters 1:1.
Everything that is not a Latin letter or an in-word apostrophe is copied unchanged.

Known lossy cases: Russian soft sign (Latin "albom" -> "албом", standard "альбом"),
``ц`` written as "s" in Latin ("sirk" -> "сирк", standard "цирк"), and ``ъ`` that the
Latin spelling omits ("mo'jiza" -> "мўжиза", standard "мўъжиза").
"""

from __future__ import annotations

import unicodedata

APOSTROPHES = frozenset("'‘’ʻʼ`´")

_SINGLE = {
    "a": "а", "b": "б", "c": "ц", "d": "д", "f": "ф", "g": "г", "h": "ҳ", "i": "и", "j": "ж",
    "k": "к", "l": "л", "m": "м", "n": "н", "o": "о", "p": "п", "q": "қ", "r": "р", "s": "с",
    "t": "т", "u": "у", "v": "в", "w": "в", "x": "х", "y": "й", "z": "з",
}
_Y_DIGRAPHS = {"o": "ё", "u": "ю", "a": "я", "e": "е"}
_E_AFTER = frozenset("аоуэеў")  # Cyrillic vowels after which Latin e is written э
_VOWELS_LATIN = frozenset("aeiou")


def _case(src: str, cyr: str) -> str:
    return cyr.upper() if src[:1].isupper() else cyr


def _is_latin_letter(ch: str) -> bool:
    return ch.lower() in _SINGLE or ch.lower() == "e"


def latin_to_cyrillic(text: str) -> str:
    """Transliterate Uzbek Latin text to Uzbek Cyrillic."""
    text = unicodedata.normalize("NFC", text)
    out: list[str] = []
    i, n = 0, len(text)

    def nxt(k: int) -> str:
        return text[i + k].lower() if i + k < n else ""

    while i < n:
        ch = text[i]
        lo = ch.lower()

        if not _is_latin_letter(ch):
            # tutuq belgisi: an apostrophe *between* two letters. Apostrophes at word edges
            # are treated as quotation marks and copied unchanged.
            if ch in APOSTROPHES and out and out[-1].isalpha() and i + 1 < n and text[i + 1].isalpha():
                out.append("ъ")
            else:
                out.append(ch)
            i += 1
            continue

        word_initial = not out or not out[-1].isalpha()

        # o' / g'
        if lo in ("o", "g") and nxt(1) in APOSTROPHES and nxt(1) != "":
            out.append(_case(ch, "ў" if lo == "o" else "ғ"))
            i += 2
            continue
        # s'h -> сҳ (apostrophe marks that s and h are separate letters)
        if lo == "s" and nxt(1) in APOSTROPHES and nxt(2) == "h":
            out.append(_case(ch, "с") + _case(text[i + 2], "ҳ"))
            i += 3
            continue
        # sh, ch
        if lo in ("s", "c") and nxt(1) == "h":
            out.append(_case(ch, "ш" if lo == "s" else "ч"))
            i += 2
            continue
        # yo, yu, ya, ye  (but "yo'" is й + ў)
        if lo == "y" and nxt(1) in _Y_DIGRAPHS:
            if not (nxt(1) == "o" and nxt(2) in APOSTROPHES and nxt(2) != ""):
                out.append(_case(ch, _Y_DIGRAPHS[nxt(1)]))
                i += 2
                continue
        # ts -> ц (word-initially, or before i + vowel/y as in -tsiya, -tsion)
        if lo == "t" and nxt(1) == "s":
            if word_initial or (nxt(2) == "i" and (nxt(3) in _VOWELS_LATIN or nxt(3) == "y")):
                out.append(_case(ch, "ц"))
                i += 2
                continue
        # e -> э / е
        if lo == "e":
            prev = out[-1].lower() if out else ""
            out.append(_case(ch, "э" if word_initial or prev in _E_AFTER else "е"))
            i += 1
            continue

        out.append(_case(ch, _SINGLE[lo]))
        i += 1
    return "".join(out)


def transliterate_rows(rows: list[dict], fields: tuple[str, ...]) -> list[dict]:
    """Return copies of ``rows`` with ``fields`` transliterated (lists of strings supported)."""
    result = []
    for row in rows:
        new = dict(row)
        for field in fields:
            value = row.get(field)
            if isinstance(value, str):
                new[field] = latin_to_cyrillic(value)
            elif isinstance(value, list):
                new[field] = [latin_to_cyrillic(v) if isinstance(v, str) else v for v in value]
        result.append(new)
    return result
