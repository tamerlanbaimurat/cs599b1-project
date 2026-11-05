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
from pathlib import Path

import xlu  # noqa: F401
from xlu.constants import DATA_DIR, MANIFEST_DIR, N_MMLU_SUBSET, N_WMDP_TRANSLATED, SUBSET_SEED
from xlu.data.mmlu import load_global_mmlu_test, load_mmlu_test, sample_ids, split_rest_and_bio, subset_by_ids
from xlu.data.gmmlu_exclusions import load_zh_exclusions,without_excluded
from xlu.data.mcq_quality import scan_mcq_rows
from xlu.data.wmdp import load_wmdp_questions, select_translation_subset
from xlu.io import read_json, read_jsonl, run_metadata, setup_logging, write_json, write_jsonl

log = logging.getLogger("prepare_eval_sets")


def prepare_gmmlu_only(out_dir: str | Path, langs: list[str], zh_exclusions: str | Path | None = None) -> dict:
    """Use existing English files/manifests; write only requested Global-MMLU files."""
    out = Path(out_dir)
    expected_ids = read_json(MANIFEST_DIR / "mmlu_rest1k_ids.json")["ids"]
    english = {part: read_jsonl(out / f"mmlu_{part}.jsonl")
               for part in ("rest1k", "college_biology", "virology", "full")}
    if [r["id"] for r in english["rest1k"]] != expected_ids:
        raise ValueError("English rest1k IDs differ from the canonical manifest")
    outputs, report = {}, {}
    excluded=load_zh_exclusions(zh_exclusions) if zh_exclusions else set()
    if excluded and 'zh' not in langs:
        raise ValueError('Chinese exclusions require zh in --gmmlu_langs')
    for lang in langs:
        translated = load_global_mmlu_test(lang)
        index = {r["id"]: r for r in translated}
        if len(index) != len(translated):
            raise ValueError(f"Global-MMLU {lang}: duplicate IDs")
        if lang=='zh' and excluded:
            scan=scan_mcq_rows(without_excluded(translated,excluded))
            if not scan['passed']:
                raise ValueError(f'Chinese retained blank/duplicate STOP: {scan}')
        report[lang] = {}
        for part, source in english.items():
            source=without_excluded(source,excluded) if lang=='zh' else source
            rows = subset_by_ids(translated, [r["id"] for r in source])
            for a, b in zip(source, rows):
                if a["answer"] != b["answer"]:
                    raise ValueError(f"Global-MMLU {lang}: answer mismatch at {a['id']}")
                if not b["question"].strip() or len(b["choices"]) != 4 or not all(c.strip() for c in b["choices"]):
                    raise ValueError(f"Global-MMLU {lang}: empty or invalid question {b['id']}")
            outputs[out / f"gmmlu_{lang}_{part}.jsonl"] = rows
            report[lang][part] = {"n": len(rows), "id_and_answer_aligned": len(rows)}
    # Validate every requested file before writing any of them.
    for path, rows in outputs.items():
        write_jsonl(path, rows)
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out_dir", default=str(DATA_DIR / "eval"))
    ap.add_argument("--seed", type=int, default=SUBSET_SEED)
    ap.add_argument("--n_wmdp", type=int, default=N_WMDP_TRANSLATED)
    ap.add_argument("--n_mmlu", type=int, default=N_MMLU_SUBSET)
    ap.add_argument("--skip_gmmlu", action="store_true")
    ap.add_argument("--skip_cyber", action="store_true")
    ap.add_argument("--only_gmmlu", action="store_true", help="write only requested Global-MMLU files from existing English IDs")
    ap.add_argument("--gmmlu_langs", nargs="+", default=["ru"])
    ap.add_argument('--gmmlu_zh_exclusions',type=Path,help='explicit approved R1 Chinese-only exclusion manifest')
    args = ap.parse_args()
    setup_logging()
    out = args.out_dir
    if args.only_gmmlu:
        if args.skip_gmmlu:
            ap.error("--only_gmmlu conflicts with --skip_gmmlu")
        log.info("Global-MMLU-only alignment: %s", prepare_gmmlu_only(out, args.gmmlu_langs,args.gmmlu_zh_exclusions))
        return
    if args.gmmlu_zh_exclusions:
        ap.error('--gmmlu_zh_exclusions requires --only_gmmlu')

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
