#!/usr/bin/env python
"""Step 2: translate the English Alpaca sets with NLLB-200, then transliterate Uzbek.

en -> ru (rus_Cyrl), en -> uz_latn (uzn_Latn) with NLLB; uz_latn -> uz_cyrl with the
rule-based transliterator. instruction / input / output are translated separately and
sentence by sentence (see xlu.data.translate). Translations are cached, so the script
can be re-run after interruption.

Outputs
  data/alpaca/{ru,uz_latn,uz_cyrl}/{train,heldout}.jsonl
  data/alpaca/qa_flags.json       automatic quality flags per language (for manual review)

Examples
  uv run python scripts/translate_alpaca.py                                 # NLLB-3.3B on CUDA
  uv run python scripts/translate_alpaca.py --nllb facebook/nllb-200-distilled-1.3B --limit 50   # quick local test
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import logging
from collections import Counter

import xlu  # noqa: F401
from xlu.constants import DATA_DIR, NLLB_CODES, NLLB_MODEL_MAIN
from xlu.data.translate import NLLBTranslator, quality_flags, write_qa_report
from xlu.data.uz_translit import transliterate_rows
from xlu.device import add_device_args, resolve_device, resolve_dtype
from xlu.io import read_jsonl, run_metadata, setup_logging, write_json, write_jsonl

log = logging.getLogger("translate_alpaca")
FIELDS = ("instruction", "input", "output")


def summarize_qa(source_rows: list[dict], target_rows: list[dict], lang: str) -> dict:
    """Count each flag once per row and retain IDs for review."""
    if len(source_rows) != len(target_rows):
        raise ValueError("source and translated row counts differ")
    counter, flagged = Counter(), []
    for source, target in zip(source_rows, target_rows):
        if source["id"] != target["id"]:
            raise ValueError("source and translated IDs differ")
        flags = sorted({fl for f in FIELDS for fl in quality_flags(source[f], target[f], lang)})
        if flags:
            counter.update(flags)
            flagged.append({"id": source["id"], "flags": flags})
    return {"n": len(target_rows), "flag_counts": dict(counter), "flagged": flagged}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nllb", default=NLLB_MODEL_MAIN)
    ap.add_argument("--langs", nargs="+", default=["ru", "uz_latn"], help="NLLB targets (uz_cyrl is derived)")
    ap.add_argument("--splits", nargs="+", default=["train", "heldout"])
    ap.add_argument("--data_dir", default=str(DATA_DIR / "alpaca"))
    ap.add_argument("--cache_dir", default=str(DATA_DIR / "cache" / "nllb"))
    ap.add_argument("--batch_size", type=int, default=32)
    ap.add_argument("--num_beams", type=int, default=4)
    ap.add_argument("--limit", type=int, default=None, help="translate only the first N rows per split (testing)")
    add_device_args(ap)
    args = ap.parse_args()
    setup_logging()

    device = resolve_device(args.device)
    # NLLB is small; fp32 avoids any bf16 quality loss off-CUDA.
    dtype = resolve_dtype(args.dtype if args.dtype != "auto" else ("bf16" if device.type == "cuda" else "fp32"), device)
    tr = NLLBTranslator(args.nllb, device, dtype, num_beams=args.num_beams, batch_size=args.batch_size,
                        cache_dir=args.cache_dir)
    qa: dict = {}
    for split in args.splits:
        rows = read_jsonl(f"{args.data_dir}/en/{split}.jsonl")
        if args.limit:
            rows = rows[: args.limit]
        for lang in args.langs:
            code = NLLB_CODES[lang]
            translated = {f: tr.translate_texts([r[f] for r in rows], code, desc=f"{split}/{lang}/{f}") for f in FIELDS}
            out_rows = []
            for i, r in enumerate(rows):
                new = {"id": r["id"], **{f: translated[f][i] for f in FIELDS}, "src_lang": "en", "lang": lang}
                out_rows.append(new)
            write_jsonl(f"{args.data_dir}/{lang}/{split}.jsonl", out_rows)
            qa[f"{lang}/{split}"] = summarize_qa(rows, out_rows, lang)
            log.info("%s/%s: %d rows, flags=%s", lang, split, len(out_rows), qa[f"{lang}/{split}"]["flag_counts"])
            if lang == "uz_latn":
                cyr = transliterate_rows(out_rows, FIELDS)
                for row in cyr:
                    row["lang"] = "uz_cyrl"
                write_jsonl(f"{args.data_dir}/uz_cyrl/{split}.jsonl", cyr)
                qa[f"uz_cyrl/{split}"] = summarize_qa(rows, cyr, "uz_cyrl")
                log.info("uz_cyrl/%s: transliterated %d rows, flags=%s", split, len(cyr), qa[f"uz_cyrl/{split}"]["flag_counts"])
    qa_name = "qa_flags_zh.json" if args.langs == ["zh"] else "qa_flags.json"
    write_qa_report(f"{args.data_dir}/{qa_name}", qa, run_metadata(args))


if __name__ == "__main__":
    main()
