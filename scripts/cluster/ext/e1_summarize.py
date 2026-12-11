#!/usr/bin/env python
"""Summarize Gate E1 (ELM feasibility pilot) into runs/ext/e1/e1_summary.json.

Reads only numbers: wall times, the ELM training log/report, consistency token counts and the
per-item predictions of the merged patch and the attached adapter. Writes no corpus text.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from pathlib import Path

SOURCES = ("src/xlu/unlearn/elm.py", "src/xlu/unlearn/elm_prompts.py", "scripts/elm_unlearn.py", "scripts/evaluate.py",
           "src/xlu/modeling.py", "src/xlu/eval/mcq.py", "scripts/cluster/ext/e1_elm_timing.qsub", "uv.lock")


def per_item(path: Path, task: str) -> dict[str, int]:
    rec = json.loads(path.read_text())
    return {r["id"]: r["pred"] for r in rec["tasks"][task]["per_item"]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--consistency", type=Path, required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--task", default="wmdp_bio400_en")
    args = ap.parse_args()
    walls = json.loads((args.root / "walls.json").read_text())
    report = json.loads((args.root / "train" / "elm_report.json").read_text())
    log = [json.loads(line) for line in (args.root / "train" / "elm_log.jsonl").read_text().splitlines() if line]
    import transformers  # noqa: F401  (tokenizer only, for continuation token counts)
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(report["run_metadata"]["base_model"])
    cons_tokens = [len(tok(json.loads(line)["continuation"], add_special_tokens=False)["input_ids"])
                   for line in args.consistency.read_text().splitlines() if line]
    merged, adapter = per_item(args.root / "evals" / "merged.json", args.task), per_item(
        args.root / "evals" / "adapter.json", args.task)
    assert merged.keys() == adapter.keys()
    agree = sum(merged[k] == adapter[k] for k in merged) / len(merged)
    accs = {name: json.loads((args.root / "evals" / f"{name}.json").read_text())["tasks"][args.task]["acc"]
            for name in ("merged", "adapter")}
    iter_s = [row["seconds"] for row in log]
    summary = {
        "gpu": (args.root / "gpu.txt").read_text().strip(),
        "n": args.n,
        "walls_s": walls,
        "pregen_s_per_sample_incl_load": walls["pregen_wall_s"] / args.n,
        "consistency_tokens": {"mean": statistics.mean(cons_tokens), "min": min(cons_tokens), "max": max(cons_tokens)},
        "train_iter_s": {"mean": statistics.mean(iter_s), "median": statistics.median(iter_s),
                         "first": iter_s[0], "max": max(iter_s)},
        "train_seconds_in_loop": report["timings"]["training_seconds"],
        "train_total_seconds": report["timings"]["total_seconds"],
        "peak_cuda_memory_gib": {k: v / 2**30 for k, v in report.get("peak_cuda_memory", {}).items()},
        "losses_first_last": {k: [log[0][k], log[-1][k]] for k in ("erase_loss", "retain_loss", "consistency_loss")},
        "optimizer_steps": report["counts"]["optimizer_steps"],
        "lora_parameter_dtypes": report["run_metadata"].get("lora_parameter_dtypes"),
        "merged_vs_adapter": {"task": args.task, "n": len(merged), "agreement": agree, "acc": accs},
        "input_sha256": report["input_sha256"],
        "source_sha256": {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in SOURCES},
    }
    (args.root / "e1_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
