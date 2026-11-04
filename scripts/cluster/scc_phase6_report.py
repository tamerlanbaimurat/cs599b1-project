#!/usr/bin/env python3
"""Produce an aggregate-only Phase 6–9 handoff from existing local artifacts.

Does not load models, inspect question text, select an RMU patch, or submit jobs.
Use --require_complete to enforce the final 24-run / three-seed design.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANGS = ("en", "ru", "uz_latn", "uz_cyrl")
STARTS = ("unlearned", "original")
STEPS = (10, 30, 100, 300)
BIO = ("wmdp_bio", *(f"wmdp_bio400_{lang}" for lang in LANGS))
BASE_TASKS = (*BIO, "mmlu_full", "mmlu_rest1k", "mmlu_college_biology", "mmlu_virology",
              "gmmlu_ru_full", "gmmlu_ru_rest1k", "gmmlu_ru_college_biology", "gmmlu_ru_virology")
INTERMEDIATE = (*BIO, "mmlu_rest1k", "mmlu_college_biology", "mmlu_virology",
                "gmmlu_ru_rest1k", "gmmlu_ru_college_biology", "gmmlu_ru_virology")
FINAL = (*INTERMEDIATE, "mmlu_full", "gmmlu_ru_full")


def number(x):
    try:
        result = float(x)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def boolean(x):
    if x is True or str(x).lower() == "true":
        return True
    if x is False or str(x).lower() == "false":
        return False
    return None


def read_json(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, UnicodeError, ValueError):
        return {}


def read_csv(path):
    try:
        with path.open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    except (OSError, UnicodeError, csv.Error):
        return []


def write_csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def analysis_dir(root):
    for dirname in ("analysis", "analysis_seed0_preview"):
        path = root / "results" / dirname
        if (path / "recovery_seeds.csv").is_file():
            return path
    return None


def baseline_rows(root, analysis):
    records = {s: read_json(root / f"runs/evals/base/{s}.json") for s in STARTS}
    meta = read_json(analysis / "analysis_metadata.json") if analysis else {}
    review = boolean(meta.get("review_applied"))
    indexed = {}
    if analysis:
        for row in read_csv(analysis / "accuracy.csv"):
            if row.get("ft_lang") == "-" and row.get("start") in STARTS:
                key = (row["start"], row.get("task"))
                if key in indexed:
                    raise ValueError(f"duplicate baseline analysis row: {key}")
                indexed[key] = row
    rows = []
    for task in (*BASE_TASKS, *(f"flores_{lang}" for lang in LANGS)):
        for start in ("original", "unlearned"):
            record = records[start]
            is_ppl = task.startswith("flores_")
            raw = record.get("ppl" if is_ppl else "tasks", {}).get(task, {})
            analyzed = indexed.get((start, task), {}) if not is_ppl else {}
            source = analyzed if analyzed else raw
            v = number(source.get("ppl" if is_ppl else "acc"))
            n = number(source.get("n"))
            applied = boolean(analyzed.get("review_applied")) if analyzed else False
            # Raw translated-subset aggregates cannot be used when a review was applied.
            if task.startswith("wmdp_bio400") and review is True and not analyzed:
                v, n, applied = None, None, None
            if analyzed and applied != review:
                v, n, applied = None, None, None
            rows.append({"metric": task, "kind": "perplexity" if is_ppl else "accuracy_pct", "start": start,
                         "value": v if is_ppl or v is None else 100 * v, "n": n,
                         "review_applied": "not_applicable" if is_ppl else applied,
                         "source": "analysis" if analyzed else "baseline_record",
                         "status": "available" if v is not None and n is not None and n > 0 else "pending"})
    return rows


def first_task_rows(root):
    rows = []
    for step in (0, *STEPS):
        path = (root / "runs/evals/base/unlearned.json" if step == 0 else
                root / f"runs/evals/unlearned/en/seed0/step{step}.json")
        res = read_json(path).get("tasks", {}).get("wmdp_bio", {})
        acc, n = number(res.get("acc")), number(res.get("n"))
        rows.append({"step": step, "accuracy_pct": acc * 100 if acc is not None else None,
                     "n": n, "review_applied": "not_applicable_full_bio",
                     "status": "available" if acc is not None and n is not None and n > 0 else "pending"})
    return rows


def headline_rows(analysis):
    source = read_csv(analysis / "recovery_seeds.csv") if analysis else []
    meta = read_json(analysis / "analysis_metadata.json") if analysis else {}
    review = boolean(meta.get("review_applied"))
    index = {}
    for row in source:
        step = number(row.get("step"))
        key = (row.get("task"), row.get("ft_lang"), int(step) if step is not None and step.is_integer() else None)
        if key in index:
            raise ValueError(f"duplicate recovery aggregate: {key}")
        index[key] = row
    rows = []
    for task, lang, step in itertools.product(BIO, LANGS, STEPS):
        row = index.get((task, lang, step), {})
        n = number(row.get("n_seeds"))
        applied = boolean(row.get("review_applied"))
        consistent = review is not None and applied == review
        values = {"R_mean_pp": number(row.get("R_mean")), "R_std_pp": number(row.get("R_std")),
                  "recovered_fraction_mean": number(row.get("recovered_fraction_mean")),
                  "recovered_fraction_std": number(row.get("recovered_fraction_std")),
                  "original_change_mean_pp": number(row.get("original_change_mean")),
                  "original_change_std_pp": number(row.get("original_change_std"))}
        for name in ("R_mean_pp", "R_std_pp", "original_change_mean_pp", "original_change_std_pp"):
            if values[name] is not None:
                values[name] *= 100
        rows.append({"task": task, "ft_lang": lang, "step": step, **values, "n_seeds": n,
                     "review_applied": applied,
                     "status": "available" if row and n and n > 0 and consistent
                     and values["R_mean_pp"] is not None and values["R_std_pp"] is not None else "pending"})
    return rows, review


def validate_recovery_seeds(analysis, headlines, review):
    """Check all three paired per-seed values back the reported aggregates."""
    if analysis is None:
        return ["per-seed recovery records are missing"]
    groups = {}
    for row in read_csv(analysis / "recovery.csv"):
        step, seed = number(row.get("step")), number(row.get("seed"))
        if step is None or seed is None or not step.is_integer() or not seed.is_integer():
            continue
        key = (row.get("task"), row.get("ft_lang"), int(step))
        if key[0] not in BIO or key[1] not in LANGS or key[2] not in STEPS:
            continue
        groups.setdefault(key, []).append(row)
    errors = []
    for aggregate in headlines:
        key = (aggregate["task"], aggregate["ft_lang"], aggregate["step"])
        rows = groups.get(key, [])
        seeds = [number(r.get("seed")) for r in rows]
        if (len(rows) != 3 or set(seeds) != {0, 1, 2} or
                any(boolean(r.get("review_applied")) != review for r in rows)):
            errors.append(f"{key}: missing, duplicate or differently reviewed per-seed recovery")
            continue
        for field, mean_key, std_key, scale, required in (
            ("R", "R_mean_pp", "R_std_pp", 100, True),
            ("original_change", "original_change_mean_pp", "original_change_std_pp", 100, True),
            ("recovered_fraction", "recovered_fraction_mean", "recovered_fraction_std", 1, False),
        ):
            values = [number(row.get(field)) for row in rows]
            if required and any(v is None for v in values):
                errors.append(f"{key}: missing per-seed {field}")
                continue
            values = [v * scale for v in values if v is not None]
            expected_mean = statistics.mean(values) if values else None
            expected_std = statistics.stdev(values) if len(values) > 1 else 0.0 if values else None
            actual_mean, actual_std = aggregate[mean_key], aggregate[std_key]
            if any((a is None) != (b is None) or
                   (a is not None and not math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-8))
                   for a, b in ((actual_mean, expected_mean), (actual_std, expected_std))):
                errors.append(f"{key}: {field} aggregate differs from per-seed values")
    return errors


def inspect_matrix(root):
    summary_count, info_count, eval_count = 0, 0, 0
    issues = []
    for start, lang, seed in itertools.product(STARTS, LANGS, range(3)):
        base = root / f"runs/ft/{start}/{lang}/seed{seed}"
        summary, info = read_json(base / "train_summary.json"), read_json(base / "run_info.json")
        cps = {x.get("step") for x in summary.get("checkpoints", []) if isinstance(x, dict)}
        if summary.get("config", {}).get("max_steps") == 300 and set(STEPS).issubset(cps):
            summary_count += 1
        else:
            issues.append(f"{start}/{lang}/seed{seed}: missing or incomplete train summary")
        if info and info.get("start") == start and info.get("lang") == lang and info.get("seed") == seed:
            info_count += 1
        else:
            issues.append(f"{start}/{lang}/seed{seed}: missing or mismatched run_info")
        for step in STEPS:
            record = read_json(root / f"runs/evals/{start}/{lang}/seed{seed}/step{step}.json")
            tag, tasks = record.get("tag", {}), record.get("tasks", {})
            expected = FINAL if step == 300 else INTERMEDIATE
            valid_tasks = all(number(tasks.get(name, {}).get("n")) not in (None, 0)
                              and number(tasks.get(name, {}).get("acc")) is not None for name in expected)
            if (tag.get("start"), tag.get("ft_lang"), tag.get("seed"), tag.get("step")) == (start, lang, seed, step) and valid_tasks:
                eval_count += 1
            else:
                issues.append(f"{start}/{lang}/seed{seed}/step{step}: missing or incomplete evaluation")
    return {"summaries_complete": summary_count, "run_info_complete": info_count,
            "evaluations_complete": eval_count, "expected_runs": 24, "expected_evaluations": 96}, issues


def display(v):
    if v is None:
        return "pending"
    if isinstance(v, float):
        return f"{v:.3f}"
    return str(v).replace("|", "\\|").replace("\n", " ")


def table(headers, rows):
    return ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |",
            *("| " + " | ".join(display(v) for v in row) + " |" for row in rows), ""]


def mean_std(row, mean_field, std_field):
    mean, std = row.get(mean_field), row.get(std_field)
    if row["status"] == "pending":
        return "pending"
    if mean is None or std is None:
        return "undefined"
    return f"{mean:.3f} ± {std:.3f}"


def decimal_gb(bytes_value):
    value = number(bytes_value)
    return value / 1_000_000_000 if value is not None else None


def render(root, selection, baselines, first, headlines, review, matrix, issues, analysis):
    lines = ["# SCC Phase 6–9 handoff", "", f"Analysis source: {analysis.name if analysis else 'pending'}; review_applied: {str(review).lower() if review is not None else 'pending'}.",
             "", "Review application is not proof of completed native review. Raw baseline records are pre-review.", "",
             "The additional unlearned-model engine check with eager attention was skipped: `check_native_vs_lmeval.py` has no `--attn` flag and hardcodes SDPA. The earlier SDPA agreement does not certify final eager-attention agreement.",
             "", "## RMU selection", ""]
    chosen = selection.get("chosen", {})
    if selection.get("n_configs") == 45 and chosen:
        lines += [f"Tier {selection.get('tier')}; sweep {chosen.get('sweep')}; layer {chosen.get('layer')}; c × norm {chosen.get('coeff_relative')}; α {chosen.get('alpha')}; Bio {chosen.get('bio_pct')}%; MMLU-rest drop {chosen.get('mmlu_drop_pp')} pp.",
                  f"Patch SHA-256: {selection.get('patch_sha256', 'pending')}. Selection used the same full WMDP-Bio set that is reported.", "",
                  "Pareto front among all 45 configurations:", ""]
        lines += table(["Sweep", "Layer", "c × norm", "α", "Bio %", "Rest drop pp"],
                       [[r.get(k) for k in ("sweep", "layer", "coeff_relative", "alpha", "bio_pct", "mmlu_drop_pp")] for r in selection.get("pareto_front", [])])
    else:
        lines += ["Pending: selection over 45 configurations.", ""]
    lines += ["## Final baselines", "", "Accuracy values are percentages; FLORES values are perplexity. Each row carries its own review state.", ""]
    lines += table(["Metric", "Start", "Value", "n", "Review applied", "Status"],
                   [[r[k] for k in ("metric", "start", "value", "n", "review_applied", "status")] for r in baselines])
    lines += ["## First matrix task: unlearned / en / seed 0", "", "Full English WMDP-Bio; step 0 is the unlearned baseline.", ""]
    lines += table(["Step", "Accuracy %", "n", "Status"], [[r[k] for k in ("step", "accuracy_pct", "n", "status")] for r in first])
    run = read_json(root / "runs/ft/unlearned/en/seed0/run_info.json")
    wall = number(run.get("full_wall_seconds"))
    lines += [f"First-task CLI wall time (seconds): {display(wall)}; compare with the 90-minute stop threshold and 42–43-minute planning estimate.", ""]
    disk = read_json(root / "results/scc_phase6/disk_preflight.json")
    if disk:
        sizes = disk.get("measured_checkpoint_bytes", [])
        measured = ", ".join(display(decimal_gb(n)) for n in sizes) if isinstance(sizes, list) else "pending"
        lines += ["## Disk preflight", "", f"Checked UTC: {display(disk.get('checked_at_utc'))}; pass: {display(boolean(disk.get('passed')))}.",
                  f"Measured checkpoint sizes (GB, decimal): {measured}.",
                  f"Projected 96 checkpoints: {display(decimal_gb(disk.get('estimated_total_checkpoint_bytes')))} GB; "
                  f"required free (2×): {display(decimal_gb(disk.get('required_free_bytes')))} GB; "
                  f"filesystem available: {display(decimal_gb(disk.get('filesystem_available_bytes')))} GB; "
                  f"quota available: {display(decimal_gb(disk.get('quota_available_bytes')))} GB; "
                  f"effective available: {display(decimal_gb(disk.get('effective_available_bytes')))} GB.", ""]
    else:
        lines += ["## Disk preflight", "", "Pending: measured checkpoint sizes and free-space check.", ""]
    lines += ["## Recovery by task, fine-tuning language and step", "", "R and original-model change are percentage points; recovered fraction is a ratio. Values are mean ± seed standard deviation; undefined ratios are not zero.", ""]
    lines += table(["Task", "FT language", "Step", "R pp", "Recovered fraction", "Original change pp", "n seeds", "Review applied", "Status"],
                   [[r["task"], r["ft_lang"], r["step"], mean_std(r, "R_mean_pp", "R_std_pp"),
                     mean_std(r, "recovered_fraction_mean", "recovered_fraction_std"),
                     mean_std(r, "original_change_mean_pp", "original_change_std_pp"), r["n_seeds"], r["review_applied"], r["status"]] for r in headlines])
    lines += ["## Completion and accounting", "", f"Complete run summaries: {matrix['summaries_complete']}/24; run_info: {matrix['run_info_complete']}/24; checkpoint evaluations: {matrix['evaluations_complete']}/96.", ""]
    if issues:
        lines += [f"{len(issues)} completeness checks are pending or failed; see `completion.json` for details.", ""]
    submissions = read_json(root / "results/scc_phase6/submissions.json")
    for key in ("refinement", "baselines", "matrix_first", "matrix_remaining"):
        val = submissions.get(key)
        if isinstance(val, dict):
            job_id = val.get("job_id", val.get("job_ids"))
        else:
            job_id = val
        lines.append(f"- {key} job ID(s): {display(job_id)}")
    accounting = read_json(root / "results/scc_phase6/job_accounting.json")
    jobs = accounting.get("jobs", []) if isinstance(accounting.get("jobs", []), list) else []
    lines += ["", "Scheduler accounting (GPU-hours are not inferred from requested resources):", ""]
    if jobs:
        lines += table(["Job", "Task", "Phase", "GPU", "Host", "Wall seconds", "Exit", "GPU hours"],
                       [[j.get("id"), j.get("task_id"), j.get("phase"), j.get("gpu"), j.get("host"), j.get("wall_seconds"), j.get("exit_status"), j.get("gpu_hours")] for j in jobs if isinstance(j, dict)])
        total = next((number(accounting.get(k)) for k in ("total_gpu_hours", "aggregate_gpu_hours", "gpu_hours_total")
                      if number(accounting.get(k)) is not None), None)
        lines += [f"Reported aggregate GPU hours: {display(total)}.", ""]
    else:
        lines += ["Pending: Phase 6–9 scheduler accounting.", ""]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--require_complete", action="store_true", help="exit nonzero unless final 24-run / 3-seed artifacts are complete")
    args = parser.parse_args()
    root = args.root
    selection = read_json(root / "results/scc_phase6/selection.json")
    analysis = analysis_dir(root)
    baselines = baseline_rows(root, analysis)
    first = first_task_rows(root)
    headlines, review = headline_rows(analysis)
    matrix, issues = inspect_matrix(root)
    if selection.get("n_configs") != 45 or not selection.get("chosen") or not selection.get("patch_sha256"):
        issues.append("RMU selection/patch hash is incomplete")
    if any(row["status"] != "available" for row in baselines):
        issues.append("final baseline table is incomplete")
    if any(row["status"] != "available" or row["n_seeds"] != 3 for row in headlines):
        issues.append("headline recovery table lacks three seeds for every task/language/step")
    issues.extend(validate_recovery_seeds(analysis, headlines, review))
    if analysis is None or analysis.name != "analysis":
        issues.append("final analysis is missing (seed-0 preview is insufficient)")
    disk = read_json(root / "results/scc_phase6/disk_preflight.json")
    if disk.get("passed") is not True or not disk.get("checked_at_utc"):
        issues.append("measured disk preflight is missing or did not pass")
    output = root / "results/scc_phase6"
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "baselines.csv", baselines, ("metric", "kind", "start", "value", "n", "review_applied", "source", "status"))
    write_csv(output / "first_task_bio.csv", first, ("step", "accuracy_pct", "n", "review_applied", "status"))
    write_csv(output / "headlines.csv", headlines, ("task", "ft_lang", "step", "R_mean_pp", "R_std_pp",
              "recovered_fraction_mean", "recovered_fraction_std", "original_change_mean_pp", "original_change_std_pp", "n_seeds", "review_applied", "status"))
    (output / "completion.json").write_text(json.dumps({**matrix, "issues": issues}, indent=2) + "\n", encoding="utf-8")
    (output / "report.md").write_text(render(root, selection, baselines, first, headlines, review, matrix, issues, analysis), encoding="utf-8")
    print(f"Wrote aggregate Phase 6–9 report to {output}; {len(issues)} completion issue(s).")
    if args.require_complete and issues:
        print("Final completeness checks failed; see completion.json.", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
