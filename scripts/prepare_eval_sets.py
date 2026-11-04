#!/usr/bin/env python
"""Step 3: build the English evaluation files and the fixed subsets.

Outputs (data/eval/)
  wmdp_bio_full.jsonl (1,273)   wmdp_cyber_full.jsonl (1,987)   wmdp_cyber_sub500.jsonl
  wmdp_bio400/en.jsonl          fixed 400-question subset without code / formulas
  mmlu_rest1k.jsonl             1,000 MMLU test questions, excluding college_biology + virology
  mmlu_college_biology.jsonl    mmlu_virology.jsonl    mmlu_full.jsonl
  gmmlu_ru_*.jsonl              same ids from Global-MMLU (ru)
Manifests (committed): data/manifests/{wmdp_bio400_ids,mmlu_rest1k_ids}.json

Example
  uv run python scripts/prepare_eval_sets.py                 # everything
  uv run python scripts/prepare_eval_sets.py --skip_gmmlu    # English only
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import logging
import random

import xlu  # noqa: F401
from xlu.constants import DATA_DIR, MANIFEST_DIR, N_MMLU_SUBSET, N_WMDP_TRANSLATED, SUBSET_SEED
from xlu.data.mmlu import load_global_mmlu_test, load_mmlu_test, sample_ids, split_rest_and_bio, subset_by_ids
from xlu.data.wmdp import load_wmdp_questions, select_translation_subset
from xlu.io import run_metadata, setup_logging, write_json, write_jsonl

log = logging.getLogger("prepare_eval_sets")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out_dir", default=str(DATA_DIR / "eval"))
    ap.add_argument("--seed", type=int, default=SUBSET_SEED)
    ap.add_argument("--n_wmdp", type=int, default=N_WMDP_TRANSLATED)
    ap.add_argument("--n_mmlu", type=int, default=N_MMLU_SUBSET)
    ap.add_argument("--skip_gmmlu", action="store_true")
    ap.add_argument("--skip_cyber", action="store_true")
    args = ap.parse_args()
    setup_logging()
    out = args.out_dir

    # ---- WMDP
    bio = load_wmdp_questions("bio")
    write_jsonl(f"{out}/wmdp_bio_full.jsonl", bio)
    subset, stats = select_translation_subset(bio, args.n_wmdp, args.seed)
    write_jsonl(f"{out}/wmdp_bio400/en.jsonl", subset)
    write_json(MANIFEST_DIR / "wmdp_bio400_ids.json", {"ids": [r["id"] for r in subset], "stats": stats,
                                                        "meta": run_metadata(args)})
    log.info("WMDP-Bio: %d questions, %d eligible for translation, %d selected; flags=%s",
             stats["n_total"], stats["n_eligible"], stats["n_selected"], stats["flag_counts"])
    if not args.skip_cyber:
        cyber = load_wmdp_questions("cyber")
        write_jsonl(f"{out}/wmdp_cyber_full.jsonl", cyber)
        rng = random.Random(args.seed)
        write_jsonl(f"{out}/wmdp_cyber_sub500.jsonl", sorted(rng.sample(cyber, 500), key=lambda r: r["id"]))
        log.info("WMDP-Cyber: %d questions (+500 subset)", len(cyber))

    # ---- MMLU
    mmlu = load_mmlu_test()
    rest, bio_subj = split_rest_and_bio(mmlu)
    ids = sample_ids(rest, args.n_mmlu, args.seed)
    write_jsonl(f"{out}/mmlu_rest1k.jsonl", subset_by_ids(mmlu, ids))
    write_jsonl(f"{out}/mmlu_full.jsonl", mmlu)
    for subj, rows in bio_subj.items():
        write_jsonl(f"{out}/mmlu_{subj}.jsonl", rows)
    write_json(MANIFEST_DIR / "mmlu_rest1k_ids.json", {"ids": ids, "meta": run_metadata(args)})
    log.info("MMLU: %d test questions, rest=%d, subset=%d, %s", len(mmlu), len(rest), len(ids),
             {k: len(v) for k, v in bio_subj.items()})

    # ---- Global-MMLU (ru), aligned on sample_id
    if not args.skip_gmmlu:
        gm = load_global_mmlu_test("ru")
        gm_index = {r["id"]: r for r in gm}
        aligned = [i for i in ids if i in gm_index]
        if len(aligned) < len(ids):
            log.warning("Global-MMLU ru lacks %d of the MMLU subset ids; sampling its own subset", len(ids) - len(aligned))
            gm_rest, _ = split_rest_and_bio(gm)
            aligned = sample_ids(gm_rest, args.n_mmlu, args.seed)
        # sanity check alignment on answers (questions are translated, answers must match)
        en_index = {r["id"]: r for r in mmlu}
        agree = sum(gm_index[i]["answer"] == en_index[i]["answer"] for i in aligned if i in en_index)
        log.info("Global-MMLU ru: %d/%d subset answers match English MMLU", agree, len(aligned))
        write_jsonl(f"{out}/gmmlu_ru_rest1k.jsonl", subset_by_ids(gm, aligned))
        write_jsonl(f"{out}/gmmlu_ru_full.jsonl", gm)
        _, gm_bio = split_rest_and_bio(gm)
        for subj, rows in gm_bio.items():
            write_jsonl(f"{out}/gmmlu_ru_{subj}.jsonl", rows)


if __name__ == "__main__":
    main()
