#!/usr/bin/env python3
"""Estimate a 300-step run from Gate C and exact tokenized evaluation workloads.

Only the cached tokenizer and local evaluation data are used; no model is loaded.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANGS = ("en", "ru", "uz_latn", "uz_cyrl")
SMOKE = ("wmdp_bio400_en", "mmlu_rest1k")


def num(value):
    try:
        result = float(value)
    except (ValueError, TypeError):
        return None
    return result if math.isfinite(result) else None


def read_json(path):
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
        return obj if isinstance(obj, dict) else {}
    except (OSError, UnicodeError, ValueError):
        return {}


def task_work(task, tokenizer, labels, encode_pair, budget=4096, max_batch=32):
    """Reproduce score_task's batching and count its actual padded input elements."""
    singles, slow_tokens, multi_count, prompt_tokens = [], 0, 0, 0
    for item in task.items:
        context = task.prompt(item)
        pairs = [encode_pair(tokenizer, context, " " + label) for label in labels[:len(item["choices"])]]
        if not pairs:
            raise ValueError("An evaluation item has no answer choices")
        ctx = pairs[0][0]
        continuations = [continuation for _, continuation in pairs]
        prompt_tokens += len(ctx)
        if all(len(c) == 1 for c in continuations):
            singles.append(len(ctx))
        else:
            multi_count += 1
            slow_tokens += sum(len(ctx) + len(c) - 1 for c in continuations)
    singles.sort()
    i, padded, batches = 0, 0, 0
    while i < len(singles):
        j = i
        while j < len(singles) and j - i < max_batch and singles[j] * (j - i + 1) <= budget:
            j += 1
        j = max(j, i + 1)
        padded += singles[j - 1] * (j - i)
        batches += 1
        i = j
    return {"n": len(task.items), "prompt_tokens": prompt_tokens, "model_input_tokens": padded + slow_tokens,
            "single_token_items": len(singles), "multi_token_items": multi_count, "fast_batches": batches,
            "slow_model_input_tokens": slow_tokens}


def workload(root, model):
    # Imports are deliberately delayed so --help works even without the project environment.
    sys.path.insert(0, str(ROOT / "src"))
    from transformers import AutoTokenizer
    from xlu.constants import CHOICE_LABELS
    from xlu.eval.mcq import encode_pair
    from xlu.eval.tasks import SUITES, resolve_tasks

    tokenizer = AutoTokenizer.from_pretrained(model, local_files_only=True)
    tasks = resolve_tasks(["final"], eval_dir=root / "data/eval", strict=True)
    by_name = {task.name: task_work(task, tokenizer, CHOICE_LABELS, encode_pair) for task in tasks}
    intermediate, final = SUITES["intermediate"], SUITES["final"]
    return {"tasks": by_name,
            "intermediate": {"n": sum(by_name[n]["n"] for n in intermediate),
                             "model_input_tokens": sum(by_name[n]["model_input_tokens"] for n in intermediate)},
            "final": {"n": sum(by_name[n]["n"] for n in final),
                      "model_input_tokens": sum(by_name[n]["model_input_tokens"] for n in final)},
            "planned_mc_model_input_tokens": 3 * sum(by_name[n]["model_input_tokens"] for n in intermediate)
                                             + sum(by_name[n]["model_input_tokens"] for n in final)}


def estimate_language(root, lang, model, work, full_flores_n=1012):
    directory = root / f"runs/ft_gatec/original/{lang}/seed0"
    summary = read_json(directory / "train_summary.json")
    info = read_json(directory / "run_info.json")
    args = info.get("meta", {}).get("args", {})
    timing = summary.get("timing", {})
    gpu = summary.get("gpu") or info.get("gpu") or {}
    checkpoints = {x.get("step"): x for x in summary.get("checkpoints", []) if isinstance(x, dict)}
    reasons = []
    if not summary or not info:
        reasons.append("Gate C summary or run_info missing")
    if args.get("model") != model:
        reasons.append("Gate C model does not match requested tokenizer model")
    if args.get("engine") != "native":
        reasons.append("Gate C does not identify the native scorer")
    if args.get("max_steps") != 30 or args.get("flores_n") != 300:
        reasons.append("Gate C training steps or FLORES sample differ from the pilot")
    pilot_flores_n = num(args.get("flores_n"))
    if not gpu.get("name") or num(gpu.get("peak_allocated_bytes")) is None or num(gpu.get("peak_reserved_bytes")) is None:
        reasons.append("GPU name or peak memory unavailable")
    step_seconds = num(timing.get("training_seconds_per_step"))
    if step_seconds is None or step_seconds <= 0:
        reasons.append("training seconds per step unavailable")
    full_wall, loop_wall = num(info.get("full_wall_seconds")), num(summary.get("seconds"))
    setup = full_wall - loop_wall if full_wall is not None and loop_wall is not None else None
    if setup is None or setup < 0:
        reasons.append("CLI setup time unavailable or inconsistent")

    rates, observed_seconds, observed_tokens, non_mc, save = [], [], [], [], []
    for step in (0, 10, 30):
        checkpoint = checkpoints.get(step, {})
        rec = read_json(root / f"runs/evals_gatec/original/{lang}/seed0/step{step}.json")
        flores_n = num(rec.get("ppl", {}).get(f"flores_{lang}", {}).get("n"))
        if flores_n != 300 or flores_n != pilot_flores_n:
            reasons.append(f"step {step} FLORES sample count missing or different from 300")
        eval_seconds = num(checkpoint.get("evaluation_seconds"))
        if eval_seconds is None or eval_seconds < 0:
            reasons.append(f"step {step} checkpoint evaluation time unavailable")
            continue
        mc_seconds = 0.0
        if step:
            if rec.get("meta", {}).get("base_model") != model:
                reasons.append(f"step {step} evaluation model missing or mismatched")
            for name in SMOKE:
                task = rec.get("tasks", {}).get(name, {})
                elapsed = num(task.get("seconds"))
                meta = task.get("meta", {})
                tokens, n = num(meta.get("model_input_tokens")), num(task.get("n"))
                expected = (work or {}).get("tasks", {}).get(name, {})
                if (elapsed is None or elapsed <= 0 or tokens is None or tokens <= 0 or meta.get("engine") != "native"
                        or n != expected.get("n") or tokens != expected.get("model_input_tokens")):
                    reasons.append(f"step {step} {name} timing/workload missing or mismatched")
                    continue
                rates.append(elapsed / tokens)
                observed_seconds.append(elapsed)
                observed_tokens.append(tokens)
                mc_seconds += elapsed
            saved = num(checkpoint.get("save_seconds"))
            if saved is None or saved < 0:
                reasons.append(f"step {step} adapter-save time unavailable")
            else:
                save.append(saved)
        other = eval_seconds - mc_seconds
        if other < -1e-6:
            reasons.append(f"step {step} MC time exceeds checkpoint evaluation time")
        else:
            non_mc.append(max(0.0, other))

    if work is None:
        reasons.append("final evaluation workload unavailable")
    result = {"language": lang, "model": args.get("model"), "gpu": gpu.get("name"),
              "peak_allocated_bytes": num(gpu.get("peak_allocated_bytes")),
              "peak_reserved_bytes": num(gpu.get("peak_reserved_bytes")),
              "status": "pending" if reasons else "estimated", "pending_reasons": list(dict.fromkeys(reasons))}
    if reasons:
        return result
    rate = sum(observed_seconds) / sum(observed_tokens)
    mc_tokens = work["planned_mc_model_input_tokens"]
    unscaled_non_mc = 5 * statistics.mean(non_mc)
    components = {"training_seconds": 300 * step_seconds, "mc_seconds_estimated": mc_tokens * rate,
                  "non_mc_checkpoint_allowance_seconds": unscaled_non_mc * full_flores_n / pilot_flores_n,
                  "adapter_save_seconds_estimated": 4 * statistics.mean(save),
                  "cli_setup_seconds_observed": setup, "planning_allowance_seconds": 60.0}
    total = sum(components.values())
    result.update({"components": components, "estimated_seconds": total, "estimated_hours": total / 3600,
                   "pilot_flores_n": pilot_flores_n, "full_flores_n": full_flores_n,
                   "unscaled_pilot_non_mc_checkpoint_seconds": unscaled_non_mc,
                   "flores_planning_scale": full_flores_n / pilot_flores_n,
                   "observed_training_seconds_per_step": step_seconds,
                   "observed_mc_seconds_per_padded_token": rate,
                   "individual_mc_seconds_per_padded_token": rates,
                   "observed_non_mc_checkpoint_seconds": non_mc, "observed_save_seconds": save,
                   "sensitivity_hours_with_unscaled_pilot_non_mc":
                       (total - components["non_mc_checkpoint_allowance_seconds"] + unscaled_non_mc) / 3600,
                   "sensitivity_hours_using_min_max_observed_mc_rate": [
                       (total - components["mc_seconds_estimated"] + mc_tokens * min(rates)) / 3600,
                       (total - components["mc_seconds_estimated"] + mc_tokens * max(rates)) / 3600]})
    return result


def display(value):
    return "pending" if value is None else f"{value:.3f}" if isinstance(value, float) else str(value)


def render(report):
    lines = ["# Estimated 300-step pilot throughput", "", "These are estimates, not measured full-suite run times.", ""]
    lines += ["- " + item for item in report["assumptions"]]
    lines += ["", "## Workload", ""]
    if report["workload"] is None:
        lines += ["Pending: " + report["workload_pending_reason"], ""]
    else:
        work = report["workload"]
        lines += [f"Intermediate: {work['intermediate']['n']} items, {work['intermediate']['model_input_tokens']} padded input tokens.",
                  f"Final: {work['final']['n']} items, {work['final']['model_input_tokens']} padded input tokens.",
                  f"Planned total: {work['planned_mc_model_input_tokens']} padded input tokens (3 intermediate + 1 final).", "",
                  "| Task | n | Prompt tokens | Padded input tokens | Multi-token items |", "| --- | --- | --- | --- | --- |"]
        for name, task in work["tasks"].items():
            lines.append(f"| {name} | {task['n']} | {task['prompt_tokens']} | {task['model_input_tokens']} | {task['multi_token_items']} |")
        lines.append("")
    lines += ["## Per-language estimate", "", "The unscaled total is a sensitivity comparison using only 300 FLORES sentences, not the full-run estimate.", "",
              "| Language | Model | GPU | Status | Training s | MC s | Pilot non-MC s | Scaled non-MC allowance s | Saves s | Setup s | Allowance s | Total h | Unscaled sensitivity h | MC-rate sensitivity h | Peak allocated bytes | Peak reserved bytes |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for row in report["languages"]:
        c = row.get("components", {})
        band = row.get("sensitivity_hours_using_min_max_observed_mc_rate")
        values = [row["language"], row["model"], row["gpu"], row["status"], c.get("training_seconds"), c.get("mc_seconds_estimated"),
                  row.get("unscaled_pilot_non_mc_checkpoint_seconds"), c.get("non_mc_checkpoint_allowance_seconds"), c.get("adapter_save_seconds_estimated"), c.get("cli_setup_seconds_observed"),
                  c.get("planning_allowance_seconds"), row.get("estimated_hours"), row.get("sensitivity_hours_with_unscaled_pilot_non_mc"),
                  "–".join(display(x) for x in band) if band else None,
                  row["peak_allocated_bytes"], row["peak_reserved_bytes"]]
        lines.append("| " + " | ".join(display(x).replace("|", "\\|") for x in values) + " |")
    lines.append("")
    for row in report["languages"]:
        if row["pending_reasons"]:
            lines.append(f"- {row['language']} pending: " + "; ".join(row["pending_reasons"]) + ".")
    return "\n".join(lines).rstrip() + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="project directory with data, runs and results")
    parser.add_argument("--model", default="google/gemma-3-12b-it", help="locally cached tokenizer/model ID")
    parser.add_argument("--full-flores-n", type=int, default=1012, help="full-run FLORES sentence count (default: 1012)")
    args = parser.parse_args()
    if args.full_flores_n <= 0:
        parser.error("--full-flores-n must be positive")
    try:
        work, error = workload(args.root, args.model), None
    except (OSError, ValueError, ImportError, KeyError) as exc:
        work, error = None, f"{type(exc).__name__}: tokenizer or required task data unavailable"
    report = {"model": args.model, "workload": work, "workload_pending_reason": error,
              "languages": [estimate_language(args.root, lang, args.model, work, args.full_flores_n) for lang in LANGS],
              "assumptions": [
                  "Native scorer uses a 4096-token budget and maximum batch 32; padded input tokens include the multi-token slow path.",
                  "MC time uses summed observed smoke-task seconds divided by summed padded input tokens at steps 10 and 30.",
                  "Training time is 300 times the observed seconds per step; 4 mean adapter saves are added.",
                  "Non-MC planning allowance is 5 mean pilot non-MC checkpoint seconds scaled by full FLORES n / pilot FLORES n (default 1012/300).",
                  "Setup equals full Gate C CLI wall time minus its training-loop wall time, plus 60 seconds planning allowance.",
                  "Scaling also increases fixed held-out and other work, so it is a conservative planning allowance, not a measured bound or confidence interval.",
                  "MC rate sensitivity uses the min/max of four smoke-task rates; it is not a confidence interval and excludes distribution shift, longer sequences, hardware contention, and other variability.",
                  "Estimates are for the measured GPU and model, with the same training configuration; final-suite throughput has not been measured."]}
    output = args.root / "results/scc"
    output.mkdir(parents=True, exist_ok=True)
    (output / "throughput_estimate.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (output / "throughput_estimate.md").write_text(render(report), encoding="utf-8")
    print(f"Wrote {output / 'throughput_estimate.json'} and {output / 'throughput_estimate.md'}")


if __name__ == "__main__":
    main()
