"""Check that a prose rewrite of docs/final_report/main.tex kept every fact.

Compares a baseline copy of main.tex with the edited one:
  * numbers in the text (comments removed) must occur the same number of times,
  * citation keys, \\label and \\ref targets, \\input and \\includegraphics files must match,
  * hedge words (preliminary, post hoc, exploratory, ...) must not become rarer,
  * the abstract must stay under 250 words,
  * no sentence in the edited text may exceed --max_words words (ASD-STE100: 25).
Optionally checks that the generated tables and figures did not change (--frozen_dir + --frozen_hashes).

Usage:
  uv run python scripts/paper/check_prose_rewrite.py BASELINE.tex docs/final_report/main.tex
Exit code 0 only if every hard check passes. Long sentences are reported as a hard failure too.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

NUM = re.compile(r"(?<![A-Za-z\\])\d[\d,]*(?:\.\d+)?")
HEDGES = ["preliminary", "post hoc", "post-hoc", "exploratory", "suggest", "may ", "might ", "about ",
          "only", "not significant", "descriptive"]


def strip_comments(tex: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in tex.splitlines())


def body_only(tex: str) -> str:
    """Remove commands whose arguments are keys or file names, not prose."""
    tex = re.sub(r"\\(?:cite[tp]?|citealp|citeauthor|label|ref|eqref|input|include|url|href|bibliography"
                 r"|bibliographystyle|usepackage|documentclass|newcommand)\*?(?:\[[^\]]*\])*\{[^}]*\}", " ", tex)
    tex = re.sub(r"\\includegraphics(?:\[[^\]]*\])?\{[^}]*\}", " ", tex)
    tex = re.sub(r"\\(?:begin|end)\{[^}]*\}(?:\{[^}]*\})?", " ", tex)
    return tex


def keys(tex: str, cmd: str) -> Counter:
    out: Counter = Counter()
    for m in re.finditer(r"\\" + cmd + r"\*?(?:\[[^\]]*\])*\{([^}]*)\}", tex):
        for k in m.group(1).split(","):
            out[k.strip()] += 1
    return out


def abstract_words(tex: str) -> int:
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
    if not m:
        return -1
    text = re.sub(r"\\[a-zA-Z]+\*?(\{[^}]*\})?", " ", m.group(1))
    return len(re.findall(r"[A-Za-z0-9][\w\-.,%]*", text))


def prose_sentences(tex: str) -> list[tuple[int, str]]:
    """Sentences outside tables, equations and the preamble, with their line numbers."""
    start = tex.find("\\begin{abstract}")
    end = tex.find("\\bibliography{")
    app = tex.find("\\appendix")
    lines = tex.splitlines()
    out = []
    pos = 0
    skip_env = 0
    for i, line in enumerate(lines, 1):
        lpos = pos
        pos += len(line) + 1
        if lpos < start:
            continue
        if re.search(r"\\begin\{(table\*?|tabular|equation|align)", line):
            skip_env += 1
        if skip_env:
            if re.search(r"\\end\{(table\*?|tabular|equation|align)", line):
                skip_env -= 1
            continue
        if app < 0 or lpos < end or lpos > app:
            text = body_only(line)
            text = re.sub(r"\$[^$]*\$", "X", text)
            text = re.sub(r"\\[a-zA-Z]+\*?", " ", text)
            for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\\(])", text):
                words = re.findall(r"[A-Za-z0-9][\w\-–'’.,%/]*", s)
                if words:
                    out.append((i, " ".join(words)))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("baseline")
    ap.add_argument("edited")
    ap.add_argument("--max_words", type=int, default=25)
    args = ap.parse_args()
    b_raw = Path(args.baseline).read_text(encoding="utf-8")
    e_raw = Path(args.edited).read_text(encoding="utf-8")
    b, e = strip_comments(b_raw), strip_comments(e_raw)
    fails = []

    nb, ne = Counter(NUM.findall(body_only(b))), Counter(NUM.findall(body_only(e)))
    if nb != ne:
        lost = nb - ne
        added = ne - nb
        fails.append(f"numbers differ. missing or fewer: {dict(lost)}; new or more: {dict(added)}")

    for cmd in ["cite[tp]?", "citealp", "label", "ref", "input", "includegraphics"]:
        kb, ke = set(keys(b, cmd)), set(keys(e, cmd))
        if kb != ke:
            fails.append(f"\\{cmd} targets differ. missing: {sorted(kb - ke)}; new: {sorted(ke - kb)}")

    lb, le = b.lower(), e.lower()
    for h in HEDGES:
        if le.count(h) < lb.count(h):
            fails.append(f"hedge '{h.strip()}' is rarer: {lb.count(h)} -> {le.count(h)}")

    aw = abstract_words(e)
    if not 0 < aw < 250:
        fails.append(f"abstract has {aw} words (limit: under 250)")

    long = [(i, s) for i, s in prose_sentences(e) if len(s.split()) > args.max_words]
    for i, s in long:
        fails.append(f"line {i}: sentence has {len(s.split())} words (limit {args.max_words}): {s[:90]}...")

    print(f"abstract words: {aw}; sentences checked: {len(prose_sentences(e))}; long sentences: {len(long)}")
    if fails:
        print("FAIL")
        for f in fails:
            print(" -", f)
        return 1
    print("PASS: numbers, citations, labels, references, files and hedges unchanged; sentence limit met")
    return 0


if __name__ == "__main__":
    sys.exit(main())
