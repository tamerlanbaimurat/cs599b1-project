#!/usr/bin/env python
"""Step 4: translate the fixed 400-question WMDP-Bio subset.

Each question and each answer option is translated *separately* (so the correct letter
cannot move), with the same NLLB pipeline as the Alpaca data; Uzbek Cyrillic is the
transliteration of Uzbek Latin. Also writes a 50-item review sheet per language for the
team's manual check (proposal: remove questions the translation garbled; then run
scripts/apply_review.py).

Outputs
  data/eval/wmdp_bio400/{ru,uz_latn,uz_cyrl}.jsonl
  data/eval/wmdp_bio400/review_{lang}.csv     columns: id, field, english, translation, auto_flags, verdict, notes
  data/eval/wmdp_bio400/qa_flags.json

Example
  uv run python scripts/translate_wmdp.py --nllb facebook/nllb-200-3.3B
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import csv
import logging
import random
from collections import Counter
from pathlib import Path

import xlu  # noqa: F401
from xlu.constants import DATA_DIR, NLLB_CODES, NLLB_MODEL_MAIN, SUBSET_SEED
from xlu.data.translate import NLLBTranslator, quality_flags, write_qa_report
from xlu.data.uz_translit import transliterate_rows
from xlu.device import add_device_args, resolve_device, resolve_dtype
from xlu.io import read_jsonl, run_metadata, setup_logging, write_json, write_jsonl

log = logging.getLogger("translate_wmdp")


def write_review_sheet(path: Path, en_rows: list[dict], tr_rows: list[dict], lang: str, n: int, seed: int) -> None:
    rng = random.Random(seed)
    pick = sorted(rng.sample(range(len(en_rows)), min(n, len(en_rows))))
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "field", "english", "translation", "auto_flags", "verdict", "notes"])
        for i in pick:
            en, tr = en_rows[i], tr_rows[i]
            fields = [("question", en["question"], tr["question"])] + [
                (f"choice_{'ABCD'[k]}{' (correct)' if k == en['answer'] else ''}", en["choices"][k], tr["choices"][k])
                for k in range(len(en["choices"]))
            ]
            for name, src, tgt in fields:
                flags = ";".join(quality_flags(src, tgt, lang))
                w.writerow([en["id"], name, src, tgt, flags, "", ""])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nllb", default=NLLB_MODEL_MAIN)
    ap.add_argument("--langs", nargs="+", default=["ru", "uz_latn"])
    ap.add_argument("--dir", default=str(DATA_DIR / "eval" / "wmdp_bio400"))
    ap.add_argument("--cache_dir", default=str(DATA_DIR / "cache" / "nllb"))
    ap.add_argument("--batch_size", type=int, default=32)
    ap.add_argument("--num_beams", type=int, default=4)
    ap.add_argument("--review_n", type=int, default=50)
    ap.add_argument("--limit", type=int, default=None)
    add_device_args(ap)
    args = ap.parse_args()
    setup_logging()

    device = resolve_device(args.device)
    dtype = resolve_dtype(args.dtype if args.dtype != "auto" else ("bf16" if device.type == "cuda" else "fp32"), device)
    tr = NLLBTranslator(args.nllb, device, dtype, num_beams=args.num_beams, batch_size=args.batch_size,
                        cache_dir=args.cache_dir)
    en_rows = read_jsonl(f"{args.dir}/en.jsonl")
    if args.limit:
        en_rows = en_rows[: args.limit]
    qa = {}
    for lang in args.langs:
        code = NLLB_CODES[lang]
        questions = tr.translate_texts([r["question"] for r in en_rows], code, desc=f"{lang}/questions")
        flat_choices = [c for r in en_rows for c in r["choices"]]
        flat_tr = tr.translate_texts(flat_choices, code, desc=f"{lang}/choices")
        out, k = [], 0
        for r, q in zip(en_rows, questions):
            n_c = len(r["choices"])
            out.append({"id": r["id"], "question": q, "choices": flat_tr[k : k + n_c], "answer": r["answer"], "lang": lang})
            k += n_c
        derived = {lang: out}
        if lang == "uz_latn":
            cyr = transliterate_rows(out, ("question", "choices"))
            for row in cyr:
                row["lang"] = "uz_cyrl"
            derived["uz_cyrl"] = cyr
        for lg, rows in derived.items():
            write_jsonl(f"{args.dir}/{lg}.jsonl", rows)
            counter = Counter()
            for en, t in zip(en_rows, rows):
                pairs = [(en["question"], t["question"])] + list(zip(en["choices"], t["choices"]))
                counter.update({f for s, d in pairs for f in quality_flags(s, d, lg)})
            qa[lg] = {"n": len(rows), "flag_counts": dict(counter)}
            write_review_sheet(Path(f"{args.dir}/review_{lg}.csv"), en_rows, rows, lg, args.review_n, SUBSET_SEED)
            log.info("%s: %d questions, auto flags=%s", lg, len(rows), dict(counter))
    qa_name = "qa_flags_zh.json" if args.langs == ["zh"] else "qa_flags.json"
    write_qa_report(f"{args.dir}/{qa_name}", qa, run_metadata(args))


if __name__ == "__main__":
    main()
