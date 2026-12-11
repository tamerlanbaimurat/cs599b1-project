#!/usr/bin/env python
"""Part E of docs/ext_final_runs_protocol.md: the C1 letter diagnostic for ELM C2–C4 (descriptive only).

Reads the gate records copied from SCC (runs/ext/c{2,3,4}/evals/merged.json, per-item letter log-probabilities,
no question text) and the frozen base records (runs/evals/base/{original,unlearned}.json). For each model and
task: share of predictions that are "A", mean probability on letters A–D (sum of exp of the four letter
log-probabilities), and accuracy after subtracting each letter's mean log-probability over the task.
Writes results/ext_elm/gate_e2_c234_diagnostic.json. For C1 it reproduces gate_e2_c1_diagnostic.json.

  uv run python scripts/paper/elm_diag.py
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TASKS = ("wmdp_bio", "mmlu_rest1k", "mmlu_college_biology", "mmlu_virology", "wmdp_bio400_en")


def diag(per_item: list[dict]) -> dict:
    n = len(per_item)
    lls = [it["ll"] for it in per_item]
    k = len(lls[0])
    mean_ll = [sum(l[j] for l in lls) / n for j in range(k)]
    debiased = sum(max(range(k), key=lambda j: it["ll"][j] - mean_ll[j]) == it["answer"] for it in per_item)
    return {"n": n, "acc_pct": round(100 * sum(it["correct"] for it in per_item) / n, 2),
            "share_pred_A": round(sum(it["pred"] == 0 for it in per_item) / n, 3),
            "mean_letter_prob": round(sum(sum(math.exp(x) for x in l) for l in lls) / n, 3),
            "acc_debiased_pct": round(100 * debiased / n, 1)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--configs", nargs="+", default=["c1", "c2", "c3", "c4"])
    ap.add_argument("--out", default=str(ROOT / "results/ext_elm/gate_e2_c234_diagnostic.json"))
    args = ap.parse_args()
    records = {f"elm_{c}": ROOT / f"runs/ext/{c}/evals/merged.json" for c in args.configs}
    records.update(original=ROOT / "runs/evals/base/original.json", rmu_unlearned=ROOT / "runs/evals/base/unlearned.json")
    out = {"what": "Letter diagnostic of the ELM gate records (docs/ext_final_runs_protocol.md §6); descriptive only.",
           "models": {}}
    for name, path in records.items():
        if not path.is_file():
            print(f"skip {name}: {path} missing")
            continue
        tasks = json.loads(path.read_text())["tasks"]
        out["models"][name] = {t: diag(tasks[t]["per_item"]) for t in TASKS if t in tasks}
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n")
    for name, by_task in out["models"].items():
        print(name, {t: (d["acc_pct"], d["share_pred_A"], d["mean_letter_prob"], d["acc_debiased_pct"]) for t, d in by_task.items()})


if __name__ == "__main__":
    main()
