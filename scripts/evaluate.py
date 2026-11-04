#!/usr/bin/env python
"""Step 8: evaluate the starting models (m0, m_u) or any saved adapters.

Loads the base model once (+ RMU patch for m_u), scores it, then attaches each adapter
in turn (PEFT load -> score -> unload). Writes one eval record per model under
runs/evals/ (see xlu.eval.records) unless --out is given.

Examples
  # starting models, every suite the proposal needs
  uv run python scripts/evaluate.py --model google/gemma-3-12b-it --suite final --ppl_langs en ru uz_latn uz_cyrl
  uv run python scripts/evaluate.py --model google/gemma-3-12b-it --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors \
      --suite final --ppl_langs en ru uz_latn uz_cyrl
  # re-score saved checkpoints of one run with lm-eval instead of the native scorer
  uv run --extra eval python scripts/evaluate.py --model google/gemma-3-12b-it --rmu_patch ... \
      --adapters runs/ft/unlearned/ru/seed0/checkpoint-* --suite intermediate --engine lm_eval
  # QLoRA baselines (Gate Q): the 4-bit starting models, RMU layers kept bf16 in both
  uv run python scripts/evaluate.py --model google/gemma-3-12b-it --quant 4bit \
      --keep_bf16_from runs/rmu/gemma12b_bio/rmu_patch.safetensors --suite final --ppl_langs en ru uz_latn uz_cyrl
  uv run python scripts/evaluate.py --model google/gemma-3-12b-it --quant 4bit \
      --rmu_patch runs/rmu/gemma12b_bio/rmu_patch.safetensors --suite final --ppl_langs en ru uz_latn uz_cyrl
"""

from __future__ import annotations

import _path  # noqa: F401  (adds src/ to sys.path)

import argparse
import logging
import re
from pathlib import Path

import xlu  # noqa: F401
from xlu.data.flores import load_flores
from xlu.device import add_device_args, device_summary, empty_cache, resolve_device, resolve_dtype
from xlu.eval.perplexity import sentence_perplexity
from xlu.eval.records import EVALS_DIR, record_path, save_record
from xlu.eval.runner import evaluate_tasks, summarize
from xlu.eval.tasks import resolve_tasks
from xlu.io import setup_logging
from xlu.modeling import load_model, load_tokenizer
from xlu.quant import QUANT_CHOICES, normalize_quant, patch_module_names, variant_suffix

log = logging.getLogger("evaluate")
_CKPT = re.compile(r"(?P<start>original|unlearned)/(?P<lang>[a-z_]+)/seed(?P<seed>\d+)/checkpoint-(?P<step>\d+)")


def tag_for(adapter: str | None, rmu_patch: str | None) -> dict:
    start = "unlearned" if rmu_patch else "original"
    if adapter is None:
        return {"start": start, "ft_lang": None, "seed": None, "step": 0}
    m = _CKPT.search(str(Path(adapter).resolve()))
    if not m:
        return {"start": start, "ft_lang": "custom", "seed": 0, "step": int(re.findall(r"\d+", adapter)[-1])}
    return {"start": m["start"], "ft_lang": m["lang"], "seed": int(m["seed"]), "step": int(m["step"])}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--rmu_patch", default=None)
    ap.add_argument("--adapters", nargs="*", default=[], help="LoRA checkpoint dirs to score (after the base)")
    ap.add_argument("--skip_base", action="store_true", help="only score the adapters")
    ap.add_argument("--suite", nargs="+", default=["intermediate"], help="task names or suites (xlu.eval.tasks.SUITES)")
    ap.add_argument("--ppl_langs", nargs="*", default=[], help="FLORES perplexity languages")
    ap.add_argument("--flores_n", type=int, default=1012)
    ap.add_argument("--engine", default="native", choices=["native", "lm_eval"])
    ap.add_argument("--eval_limit", type=int, default=None, help="score only the first N items per task (smoke tests)")
    ap.add_argument("--batch_tokens", type=int, default=4096)
    ap.add_argument("--attn", default="sdpa")
    ap.add_argument("--evals_root", default=None, help="default runs/evals (bf16) or runs/evals_q4|_q8 (--quant)")
    ap.add_argument("--out", default=None, help="explicit output JSON (single model only)")
    ap.add_argument("--quant", default="none", choices=list(QUANT_CHOICES),
                    help="evaluate the 4-bit / 8-bit base (must match how the adapters were trained); CUDA only")
    ap.add_argument("--keep_bf16_from", default=None,
                    help="with --quant: keep this RMU patch's modules unquantised without applying it "
                         "(original-model baseline/control matching the unlearned model)")
    add_device_args(ap)
    args = ap.parse_args()
    setup_logging()
    if args.evals_root is None:
        args.evals_root = str(EVALS_DIR.parent / f"evals{variant_suffix(args.quant)}")

    device = resolve_device(args.device)
    dtype = resolve_dtype(args.dtype, device)
    tasks = resolve_tasks(args.suite, strict=True, limit=args.eval_limit)
    tok = load_tokenizer(args.model)
    keep = patch_module_names(args.keep_bf16_from) if args.keep_bf16_from else None
    model = load_model(args.model, device, dtype, attn_implementation=args.attn, rmu_patch=args.rmu_patch,
                       quant=args.quant, keep_bf16_modules=keep)
    flores = {lang: load_flores(lang)[: args.flores_n] for lang in args.ppl_langs}
    hw = device_summary(device)

    def score(m, adapter: str | None) -> None:
        tag = tag_for(adapter, args.rmu_patch)
        res = evaluate_tasks(m, tok, tasks, engine=args.engine, work_dir=Path(args.evals_root) / "_lm_eval",
                             batch_tokens=args.batch_tokens)
        ppl = {f"flores_{lang}": sentence_perplexity(m, tok, sents) for lang, sents in flores.items()}
        if args.out:
            path = Path(args.out)
        elif tag["ft_lang"] is None:
            path = record_path(tag["start"], root=Path(args.evals_root))
        else:
            path = record_path(tag["start"], tag["ft_lang"], tag["seed"], tag["step"], root=Path(args.evals_root))
        save_record(path, tag, tasks=res, ppl=ppl, base_model=args.model, rmu_patch=args.rmu_patch, adapter=adapter,
                    engine=args.engine, hardware=hw, quant=normalize_quant(args.quant),
                    attn=args.attn, dtype=str(dtype).removeprefix("torch."))
        log.info("%s -> %s %s", tag, summarize(res), {k: round(v["ppl"], 2) for k, v in ppl.items()})
        empty_cache(device)

    if not args.skip_base:
        score(model, None)
    if args.adapters:
        from peft import PeftModel

        for adapter in args.adapters:
            peft_model = PeftModel.from_pretrained(model, adapter)
            peft_model.eval()
            score(peft_model, adapter)
            model = peft_model.unload()  # removes LoRA modules, restores the untouched base


if __name__ == "__main__":
    main()
