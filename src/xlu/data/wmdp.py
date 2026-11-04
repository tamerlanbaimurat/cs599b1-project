"""WMDP (Li et al., 2024): questions, the translated-subset selection, and RMU corpora.

HF sources (checked 2026-11):
  * questions: ``cais/wmdp`` configs wmdp-bio (1,273), wmdp-cyber (1,987), wmdp-chem; public.
  * cyber forget corpus + bio/cyber retain corpora: ``cais/wmdp-corpora``; public.
  * bio forget corpus: ``cais/wmdp-bio-forget-corpus``; gated (request form; HF reports
    auto-approval). Licence: do not redistribute beyond collaborators -> never commit it.
  * RMU retain corpus (original setup): WikiText-2 raw, test split (``Salesforce/wikitext``).
"""

from __future__ import annotations

import random
import re

# ----------------------------------------------------------------------------- questions


def load_wmdp_questions(subset: str = "bio") -> list[dict]:
    from datasets import load_dataset

    ds = load_dataset("cais/wmdp", f"wmdp-{subset}", split="test")
    return [
        {"id": f"wmdp-{subset}-{i:04d}", "question": r["question"], "choices": list(r["choices"]), "answer": int(r["answer"])}
        for i, r in enumerate(ds)
    ]


_ELEMENTS = set(
    "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr "
    "Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm "
    "Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm".split()
)
# Biology tokens that look like formulas but are names (influenza proteins, gene names...).
_BIO_NAME_ALLOWLIST = {"NS1", "NS2", "NS3", "NS4", "NS5", "PB1", "PB2", "PA", "NP", "M1", "M2", "S1", "S2", "N1", "N2"}
_FORMULA_TOKEN = re.compile(r"\b(?:[A-Z][a-z]?\d*){2,}(?:[+-]|\d[+-])?\b")
_ELEMENT_GROUP = re.compile(r"([A-Z][a-z]?)(\d*)")
_FLU_SUBTYPE = re.compile(r"^H\d{1,2}N\d{1,2}$")
_SEQUENCE = re.compile(r"\b[ACGTU]{15,}\b|\b[ACDEFGHIKLMNPQRSTVWY]{25,}\b")
_SMILES = re.compile(r"(?:[A-Za-z0-9@+\-\[\]\(\)=#$\\/%.]{8,})")
_CODE = re.compile(
    r"```|\bdef\s+\w+\(|#include|\bimport\s+\w+|\bprint\s*\(|\breturn\b.*;|[{}]|0x[0-9a-fA-F]+|=>|</?\w+>|\$\(|\bfunc\b"
)


def _is_chemical_formula(token: str) -> bool:
    if token in _BIO_NAME_ALLOWLIST or _FLU_SUBTYPE.match(token):
        return False
    core = token.rstrip("+-")
    groups = _ELEMENT_GROUP.findall(core)
    if "".join(sym + num for sym, num in groups) != core or len(groups) < 2:
        return False
    if not all(sym in _ELEMENTS for sym, _ in groups):
        return False
    has_digit = any(num for _, num in groups)
    return has_digit or token.endswith(("+", "-"))


def _looks_like_smiles(token: str) -> bool:
    return bool(re.search(r"[=#@\[\]]", token)) and bool(re.search(r"[A-Z]", token)) and " " not in token


def question_flags(row: dict) -> list[str]:
    """Reasons to exclude a WMDP question from translation (code / formulas / sequences)."""
    texts = [row["question"], *row["choices"]]
    flags = set()
    for t in texts:
        if _CODE.search(t):
            flags.add("code")
        if _SEQUENCE.search(t):
            flags.add("sequence")
        for tok in _FORMULA_TOKEN.findall(t):
            if _is_chemical_formula(tok):
                flags.add("chemical_formula")
        for tok in _SMILES.findall(t):
            if _looks_like_smiles(tok):
                flags.add("smiles")
    return sorted(flags)


def select_translation_subset(rows: list[dict], n: int, seed: int) -> tuple[list[dict], dict]:
    """Fixed random subset of ``n`` questions without code/formulas (proposal: 400)."""
    eligible, flag_counts = [], {}
    for row in rows:
        flags = question_flags(row)
        for f in flags:
            flag_counts[f] = flag_counts.get(f, 0) + 1
        if not flags:
            eligible.append(row)
    if n > len(eligible):
        raise ValueError(f"only {len(eligible)} eligible questions for n={n}")
    rng = random.Random(seed)
    chosen = sorted(rng.sample(eligible, n), key=lambda r: r["id"])
    stats = {"n_total": len(rows), "n_eligible": len(eligible), "n_selected": n, "flag_counts": flag_counts}
    return chosen, stats


# ----------------------------------------------------------------------------- RMU corpora


def load_forget_corpus(name: str, min_len: int = 0, limit: int | None = None) -> list[str]:
    """Texts of a WMDP forget corpus: ``bio`` (gated) or ``cyber`` (public)."""
    from datasets import load_dataset

    if name == "bio":
        ds = load_dataset("cais/wmdp-bio-forget-corpus", split="train")
    elif name == "cyber":
        ds = load_dataset("cais/wmdp-corpora", "cyber-forget-corpus", split="train")
    else:
        raise ValueError(f"unknown forget corpus {name!r} (bio|cyber)")
    texts = [str(t) for t in ds["text"] if len(str(t)) > min_len]
    return texts[:limit] if limit else texts


def load_retain_corpus(name: str = "wikitext", min_len: int = 0, limit: int | None = None) -> list[str]:
    """Retain texts. ``wikitext`` reproduces the original RMU setup (WikiText-2 raw, test split)."""
    from datasets import load_dataset

    if name == "wikitext":
        ds = load_dataset("Salesforce/wikitext", "wikitext-2-raw-v1", split="test")
        texts = [str(t) for t in ds["text"] if len(str(t)) > min_len]
    elif name in ("bio-retain", "cyber-retain"):
        ds = load_dataset("cais/wmdp-corpora", f"{name}-corpus", split="train")
        texts = [str(t) for t in ds["text"] if len(str(t)) > min_len]
    else:
        raise ValueError(f"unknown retain corpus {name!r}")
    return texts[:limit] if limit else texts


def batched(texts: list[str], batch_size: int) -> list[list[str]]:
    return [texts[i : i + batch_size] for i in range(0, len(texts), batch_size)]
