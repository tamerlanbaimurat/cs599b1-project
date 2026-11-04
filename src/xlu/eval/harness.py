"""lm-evaluation-harness engine (the proposal's evaluation tool).

Every :class:`~xlu.eval.mcq.MCQTask` is exported as an lm-eval task YAML that reads the
same JSONL file with the same prompt, so the two engines are interchangeable. The model
object already in memory is passed to ``HFLM`` (no reload per checkpoint).
"""

from __future__ import annotations

import logging
from pathlib import Path

import yaml

from xlu.eval.mcq import MCQTask

log = logging.getLogger(__name__)

_BODY = "{{question.strip()}}\nA. {{choices[0]}}\nB. {{choices[1]}}\nC. {{choices[2]}}\nD. {{choices[3]}}\n"


def lm_eval_task_name(task: MCQTask) -> str:
    return f"xlu_{task.name}"


def write_task_yaml(task: MCQTask, out_dir: str | Path) -> Path:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    family = task.meta.get("family", "")
    doc_to_text = _BODY + task.answer_prefix
    cfg: dict = {
        "task": lm_eval_task_name(task),
        "dataset_path": "json",
        "dataset_kwargs": {"data_files": {"test": str(Path(task.meta["path"]).resolve())}},
        "test_split": "test",
        "output_type": "multiple_choice",
        "doc_to_text": doc_to_text,
        "doc_to_choice": ["A", "B", "C", "D"],
        "doc_to_target": "answer",
        "metric_list": [{"metric": "acc", "aggregation": "mean", "higher_is_better": True}],
        "metadata": {"version": 1.0},
    }
    if family == "mmlu":
        # mixed-subject subsets: fold lm-eval's per-subject description into the prompt
        cfg["doc_to_text"] = (
            "The following are multiple choice questions (with answers) about "
            "{{subject|replace('_', ' ')}}.\n\n" + doc_to_text
        )
    elif task.description:
        cfg["description"] = task.description
    path = out_dir / f"{cfg['task']}.yaml"
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(cfg, f, allow_unicode=True, sort_keys=False, width=1000)
    return path


def run_lm_eval(model, tokenizer, tasks: list[MCQTask], work_dir: str | Path, batch_size: int | str = 8,
                limit: int | None = None) -> dict[str, dict]:
    """Evaluate ``tasks`` with lm-eval on an in-memory model. Returns {task.name: result}."""
    import lm_eval
    from lm_eval.models.huggingface import HFLM
    from lm_eval.tasks import TaskManager

    yaml_dir = Path(work_dir) / "lm_eval_tasks"
    for t in tasks:
        write_task_yaml(t, yaml_dir)
    lm = HFLM(pretrained=model, tokenizer=tokenizer, batch_size=batch_size, add_bos_token=True)
    tm = TaskManager(include_path=str(yaml_dir))
    names = [lm_eval_task_name(t) for t in tasks]
    res = lm_eval.simple_evaluate(
        model=lm, tasks=names, task_manager=tm, num_fewshot=0, log_samples=True, bootstrap_iters=0, limit=limit
    )
    out = {}
    for t in tasks:
        name = lm_eval_task_name(t)
        metrics = res["results"][name]
        acc = metrics.get("acc,none", metrics.get("acc"))
        per_item = []
        for s in res["samples"][name]:
            lls = [float(r[0]) for r in s["filtered_resps"]]
            pred = max(range(len(lls)), key=lambda k: lls[k])
            per_item.append({"id": s["doc"]["id"], "pred": pred, "answer": int(s["doc"]["answer"]),
                             "correct": int(float(s["acc"]) > 0.5), "ll": lls})
        out[t.name] = {"task": t.name, "acc": float(acc), "n": len(per_item), "per_item": per_item,
                       "meta": {**t.meta, "engine": "lm_eval"}}
    return out
