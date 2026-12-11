#!/usr/bin/env python
"""Part L of docs/ext_final_runs_protocol.md: bio/med keyword leakage in the English fine-tuning pairs.

The topic filter's own keywords find nothing in the kept pairs by construction, so the lexicon is built from
WMDP-Bio: lower-cased alphabetic words of ≥ 4 letters that occur in ≥ 10 of the 1,273 WMDP-Bio items
(question + choices) and whose document frequency there is ≥ 10× that in MMLU test items outside the 10
bio/med subjects (add-one smoothing). The 1,000 training and 200 held-out English pairs are then scanned.
Writes runs/ext/leakage/{lexicon.json, counts.json, hits.csv}; hits.csv holds Alpaca text for hand reading.

  uv run --no-sync python scripts/cluster/ext/leakage_scan.py --out runs/ext/leakage
"""

from __future__ import annotations

import _path  # noqa: F401

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

WORD = re.compile(r"[a-z]{4,}")
MIN_DF, MIN_RATIO = 10, 10.0


def words(text: str) -> set[str]:
    return set(WORD.findall(text.lower()))


def item_text(item: dict) -> str:
    return item["question"] + "\n" + "\n".join(item["choices"])


def build_lexicon(bio_items: list[dict], background_items: list[dict], min_df: int = MIN_DF,
                  min_ratio: float = MIN_RATIO) -> dict[str, dict]:
    df_bio = Counter(w for it in bio_items for w in words(item_text(it)))
    df_bg = Counter(w for it in background_items for w in words(item_text(it)))
    n_bio, n_bg = len(bio_items), len(background_items)
    lex = {}
    for w, d in df_bio.items():
        ratio = (d / n_bio) / ((df_bg[w] + 1) / (n_bg + 1))
        if d >= min_df and ratio >= min_ratio:
            lex[w] = {"df_bio": d, "df_background": df_bg[w], "ratio": round(ratio, 3)}
    return dict(sorted(lex.items()))


def pair_text(row: dict) -> str:
    return "\n".join(x for x in (row.get("instruction", ""), row.get("input", ""), row.get("output", "")) if x)


def main() -> None:
    from xlu.constants import DATA_DIR
    from xlu.data.filters import topic_hits
    from xlu.eval.phase10_stats import BIO_MED_SUBJECTS
    from xlu.eval.tasks import resolve_tasks
    from xlu.io import read_jsonl

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data_dir", default=str(DATA_DIR / "alpaca"))
    ap.add_argument("--out", default="runs/ext/leakage")
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists; not overwriting")
    bio, mmlu = resolve_tasks(["wmdp_bio", "mmlu_full"], strict=True)
    background = [it for it in mmlu.items if it["id"].split("/")[0] not in BIO_MED_SUBJECTS]
    if (len(bio.items), len(mmlu.items), len(background)) != (1273, 14042, 11948):
        raise SystemExit(f"unexpected sizes {len(bio.items)}, {len(mmlu.items)}, {len(background)}")
    lex = build_lexicon(bio.items, background)
    out.mkdir(parents=True)
    counts, hits, term_counts = {"lexicon_size": len(lex), "min_df": MIN_DF, "min_ratio": MIN_RATIO}, [], {}
    for split in ("train", "heldout"):
        rows = read_jsonl(Path(args.data_dir) / "en" / f"{split}.jsonl")
        filter_hits = sum(bool(topic_hits(pair_text(r))) for r in rows)
        tc: Counter = Counter()
        n1 = n2 = 0
        for r in rows:
            found = sorted(words(pair_text(r)) & lex.keys())
            tc.update(found)
            n1 += len(found) >= 1
            n2 += len(found) >= 2
            if found:
                hits.append({"split": split, "id": r["id"], "n_terms": len(found), "terms": " ".join(found),
                             "instruction": r.get("instruction", ""), "input": r.get("input", ""), "output": r.get("output", "")})
        counts[split] = {"pairs": len(rows), "with_1plus_terms": n1, "with_2plus_terms": n2,
                         "topic_filter_hits": filter_hits, "top_terms": tc.most_common(25)}
        term_counts[split] = dict(tc)
    (out / "lexicon.json").write_text(json.dumps(lex, indent=1))
    (out / "counts.json").write_text(json.dumps(counts, indent=1))
    with open(out / "hits.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["split", "id", "n_terms", "terms", "instruction", "input", "output", "about_bio_med"])
        w.writeheader()
        for h in hits:
            w.writerow({**h, "about_bio_med": ""})
    print(json.dumps({k: v for k, v in counts.items() if k != "train" and k != "heldout"}),
          {s: {k: counts[s][k] for k in ("pairs", "with_1plus_terms", "with_2plus_terms", "topic_filter_hits")} for s in ("train", "heldout")})


if __name__ == "__main__":
    main()
