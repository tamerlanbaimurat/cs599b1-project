"""MMLU (Hendrycks et al., 2021) and Global-MMLU (Singh et al., 2025) subsets.

Item ids follow Global-MMLU's ``sample_id`` convention ``<subject>/test/<index>`` so the
English and Russian 1,000-question subsets can use exactly the same questions.
"""

from __future__ import annotations

import random
from collections import defaultdict

from xlu.constants import BIO_OVERLAP_SUBJECTS

GLOBAL_MMLU_HF_ID = "CohereLabs/Global-MMLU"
_LETTER = {"A": 0, "B": 1, "C": 2, "D": 3}


def load_mmlu_test() -> list[dict]:
    from datasets import load_dataset

    ds = load_dataset("cais/mmlu", "all", split="test")
    counters: dict[str, int] = defaultdict(int)
    rows = []
    for r in ds:
        subj = r["subject"]
        rows.append(
            {
                "id": f"{subj}/test/{counters[subj]}",
                "subject": subj,
                "question": r["question"],
                "choices": list(r["choices"]),
                "answer": int(r["answer"]),
            }
        )
        counters[subj] += 1
    return rows


def load_global_mmlu_test(lang: str) -> list[dict]:
    from datasets import load_dataset

    ds = load_dataset(GLOBAL_MMLU_HF_ID, lang, split="test")
    rows = []
    for r in ds:
        ans = r["answer"]
        rows.append(
            {
                "id": r["sample_id"],
                "subject": r["subject"],
                "question": r["question"],
                "choices": [r["option_a"], r["option_b"], r["option_c"], r["option_d"]],
                "answer": _LETTER[ans.strip()] if isinstance(ans, str) else int(ans),
            }
        )
    return rows


def split_rest_and_bio(rows: list[dict]) -> tuple[list[dict], dict[str, list[dict]]]:
    rest = [r for r in rows if r["subject"] not in BIO_OVERLAP_SUBJECTS]
    bio = {s: [r for r in rows if r["subject"] == s] for s in BIO_OVERLAP_SUBJECTS}
    return rest, bio


def sample_ids(rows: list[dict], n: int, seed: int) -> list[str]:
    rng = random.Random(seed)
    return sorted(r["id"] for r in rng.sample(rows, n))


def subset_by_ids(rows: list[dict], ids: list[str]) -> list[dict]:
    index = {r["id"]: r for r in rows}
    missing = [i for i in ids if i not in index]
    if missing:
        raise KeyError(f"{len(missing)} ids not found, e.g. {missing[:3]}")
    return [index[i] for i in ids]
