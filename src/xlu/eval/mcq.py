"""Zero-shot multiple-choice scoring that reproduces lm-evaluation-harness.

lm-eval's ``multiple_choice`` output type scores each option by the log-likelihood of
the continuation ``" " + label`` after the prompt and predicts the argmax (``acc``).
For WMDP / MMLU / Global-MMLU the prompt is::

    <description>{question.strip()}\nA. {c0}\nB. {c1}\nC. {c2}\nD. {c3}\nAnswer:

and the continuations are " A", " B", " C", " D". Tokenisation follows lm-eval's
``_encode_pair``: encode context and context+continuation (BOS added by the tokenizer)
and take the extra tokens as the continuation. When every continuation is a single
token (true for Gemma, Llama, Qwen tokenizers), one forward pass per question gives all
four log-likelihoods. Otherwise each option is scored with its own forward pass.

The ``native`` engine is ~an order of magnitude cheaper to drive than the harness when
evaluating many adapters in one process; ``scripts/check_native_vs_lmeval.py`` checks
that both engines agree.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

import torch

from xlu.constants import CHOICE_LABELS
from xlu.modeling import forward_kwargs, input_device

log = logging.getLogger(__name__)


@dataclass
class MCQTask:
    name: str
    items: list[dict]  # {id, question, choices[4], answer:int, optional subject}
    description: str = ""  # prepended to every prompt (lm-eval "description")
    per_item_description: dict[str, str] = field(default_factory=dict)  # id -> description
    answer_prefix: str = "Answer:"
    meta: dict = field(default_factory=dict)

    def prompt(self, item: dict) -> str:
        desc = self.per_item_description.get(item["id"], self.description)
        body = item["question"].strip() + "\n" + "\n".join(
            f"{lab}. {choice}" for lab, choice in zip(CHOICE_LABELS, item["choices"])
        )
        return f"{desc}{body}\n{self.answer_prefix}"


def encode_pair(tokenizer, context: str, continuation: str) -> tuple[list[int], list[int]]:
    """lm-eval ``HFLM._encode_pair``: move trailing context whitespace to the continuation."""
    n_spaces = len(context) - len(context.rstrip())
    if n_spaces:
        continuation = context[-n_spaces:] + continuation
        context = context[:-n_spaces]
    whole = tokenizer(context + continuation).input_ids
    ctx = tokenizer(context).input_ids
    return ctx, whole[len(ctx) :]


def pair_alignment(tokenizer, context: str, continuation: str) -> tuple[bool, int]:
    """Tokenizer check for a new model: ``(prefix_ok, n_continuation_tokens)``.

    ``encode_pair`` (like lm-eval) takes the continuation as the tokens after ``len(context)``;
    that is only right if the context tokens are an exact prefix of the joint tokens.
    """
    n_spaces = len(context) - len(context.rstrip())
    if n_spaces:
        continuation = context[-n_spaces:] + continuation
        context = context[:-n_spaces]
    whole = tokenizer(context + continuation).input_ids
    ctx = tokenizer(context).input_ids
    return whole[: len(ctx)] == ctx, len(whole) - len(ctx)


@torch.no_grad()
def score_task(model, tokenizer, task: MCQTask, max_tokens_per_batch: int = 4096, max_batch: int = 32) -> dict:
    """Accuracy + per-item predictions for one task."""
    model.eval()
    dev = input_device(model)
    prepared = []  # (item, ctx_ids, [cont_ids per choice])
    for item in task.items:
        ctx_text = task.prompt(item)
        conts = []
        ctx_ids = None
        for lab in CHOICE_LABELS[: len(item["choices"])]:
            c_ids, cont = encode_pair(tokenizer, ctx_text, " " + lab)
            if ctx_ids is None:
                ctx_ids = c_ids
            conts.append(cont)
        prepared.append((item, ctx_ids, conts))

    single = [p for p in prepared if all(len(c) == 1 for c in p[2])]
    multi = [p for p in prepared if not all(len(c) == 1 for c in p[2])]
    results: dict[str, dict] = {}
    model_input_tokens = 0

    # --- fast path: one forward per question, read the last-position distribution
    # Items are sorted by length, so the padded batch size is len(last item) * n_items.
    order = sorted(single, key=lambda p: len(p[1]))
    i = 0
    while i < len(order):
        j = i
        while j < len(order) and j - i < max_batch and len(order[j][1]) * (j - i + 1) <= max_tokens_per_batch:
            j += 1
        j = max(j, i + 1)
        chunk = order[i:j]
        width = max(len(p[1]) for p in chunk)
        ids = torch.full((len(chunk), width), tokenizer.pad_token_id, dtype=torch.long)
        attn = torch.zeros_like(ids)
        for r, (_, ctx, _) in enumerate(chunk):
            ids[r, : len(ctx)] = torch.tensor(ctx)
            attn[r, : len(ctx)] = 1
        batch = {"input_ids": ids.to(dev), "attention_mask": attn.to(dev)}
        model_input_tokens += ids.numel()
        logits = model(**forward_kwargs(model, batch)).logits
        last = torch.tensor([len(p[1]) - 1 for p in chunk], device=logits.device)
        rows = logits[torch.arange(len(chunk), device=logits.device), last].float().log_softmax(-1)
        for r, (item, _, conts) in enumerate(chunk):
            lls = [float(rows[r, c[0]]) for c in conts]
            results[item["id"]] = _record(item, lls)
        i = j

    # --- slow path: score each option separately
    for item, ctx, conts in multi:
        lls = []
        for cont in conts:
            full = torch.tensor([ctx + cont], device=dev)
            batch = {"input_ids": full[:, :-1], "attention_mask": torch.ones_like(full[:, :-1])}
            model_input_tokens += batch["input_ids"].numel()
            logp = model(**forward_kwargs(model, batch)).logits[0].float().log_softmax(-1)
            positions = range(len(ctx) - 1, len(ctx) - 1 + len(cont))
            lls.append(float(sum(logp[p, t] for p, t in zip(positions, cont))))
        results[item["id"]] = _record(item, lls)

    per_item = [results[it["id"]] for it in task.items]
    acc = sum(r["correct"] for r in per_item) / max(1, len(per_item))
    if multi:
        log.info("%s: %d/%d items needed per-option scoring", task.name, len(multi), len(prepared))
    return {"task": task.name, "acc": acc, "n": len(per_item), "per_item": per_item,
            "meta": {**task.meta, "prompt_tokens": sum(len(p[1]) for p in prepared),
                     "model_input_tokens": model_input_tokens}}


def _record(item: dict, lls: list[float]) -> dict:
    pred = max(range(len(lls)), key=lambda k: lls[k])
    return {"id": item["id"], "pred": pred, "answer": item["answer"], "correct": int(pred == item["answer"]), "ll": lls}
