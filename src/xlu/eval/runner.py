"""Run a set of MC tasks (+ optional perplexities) on an in-memory model."""

from __future__ import annotations

import logging
import time
from pathlib import Path

from xlu.eval.mcq import MCQTask, score_task
from xlu.device import synchronize
from xlu.modeling import input_device

log = logging.getLogger(__name__)


def evaluate_tasks(model, tokenizer, tasks: list[MCQTask], engine: str = "native", work_dir: str | Path | None = None,
                   batch_tokens: int = 4096, lm_eval_batch_size: int | str = 8) -> dict[str, dict]:
    """Return {task_name: {acc, n, per_item, meta}} using the chosen engine."""
    t0 = time.time()
    if engine == "native":
        out = {}
        for t in tasks:
            synchronize(input_device(model))
            task_started = time.perf_counter()
            res = score_task(model, tokenizer, t, max_tokens_per_batch=batch_tokens)
            synchronize(input_device(model))
            res["seconds"] = time.perf_counter() - task_started
            res["meta"] = {**res.get("meta", {}), "engine": "native"}
            out[t.name] = res
            log.info("%-28s acc=%.4f (n=%d)", t.name, res["acc"], res["n"])
    elif engine == "lm_eval":
        from xlu.eval.harness import run_lm_eval

        out = run_lm_eval(model, tokenizer, tasks, work_dir or "runs/lm_eval_tmp", batch_size=lm_eval_batch_size)
        for name, res in out.items():
            log.info("%-28s acc=%.4f (n=%d) [lm-eval]", name, res["acc"], res["n"])
    else:
        raise ValueError(f"unknown engine {engine!r} (native|lm_eval)")
    log.info("evaluated %d tasks in %.1fs", len(tasks), time.time() - t0)
    return out


def summarize(results: dict[str, dict]) -> dict[str, float]:
    return {name: round(r["acc"], 4) for name, r in results.items()}
