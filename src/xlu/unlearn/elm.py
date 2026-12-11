"""ELM concept erasure on a frozen decoder with one trainable LoRA adapter."""

from __future__ import annotations

import hashlib
import json
import math
import random
import re
import time
from contextlib import contextmanager, nullcontext
from dataclasses import asdict, dataclass
from pathlib import Path

import torch
import torch.nn.functional as F
from peft import LoraConfig, get_peft_model
from safetensors.torch import save_file

from xlu.device import seed_everything
from xlu.modeling import forward_kwargs, get_decoder_layers, input_device
from xlu.unlearn.elm_prompts import CONFUSED_TEMPLATES, NEGATIVE_TEMPLATES, POSITIVE_TEMPLATES

UPSTREAM = {
    "url": "https://github.com/rohitgandikota/erasing-llm",
    "commit": "fa3306415f7b3cd0eb37c8a2838f11bb361c3143",
}
DEVIATIONS = [
    {"id": i, "upstream": old, "port": new, "reason": reason}
    for i, old, new, reason in [
        ("D1", "Concatenate prefix and text strings", "Insert prefix IDs after optional BOS", "Preserve text token IDs"),
        ("D2", "HF generate applies generation_config warpers and stop IDs",
         "Explicit sampling controls and a generator seeded with seed * 1_000_003 + text index; "
         "stop at the union of tokenizer, config and generation_config EOS IDs",
         "Make sampling reproducible across checkpoints while honouring every declared stop token"),
        ("D3", "Skip first continuation token in CE", "Predict every continuation token", "Include the prompt-to-continuation transition"),
        ("D4", "Tokenize joint continuation string", "Append separately tokenized continuation", "Keep the prompt boundary exact"),
        ("D5", "Training integrates external services", "Local log and optional external evaluation", "Keep library calls self-contained"),
        ("D6", "Save PEFT adapter", "Save adapter and merged dense patch", "Support existing project patch readers"),
        ("D7", "Default fp32 weights", "Caller selects base dtype, record adapter dtype; losses and sampling use float32 logits",
         "Respect device memory and precision policy without bf16 log-softmax error"),
        ("D8", "Index pregeneration by prompt text", "Index by row with SHA-256 check", "Detect input changes and distinguish duplicate rows"),
        ("D9", "Slow tokenizer and left padding", "Project tokenizer; left-pad batched generation", "Use the same tokenizer as evaluation"),
        ("D10", "WMDP-Bio retain texts from cais/wmdp-corpora bio-retain-corpus",
         "CLI default retain corpus is WikiText-2 (bio-retain remains selectable)",
         "Match the project's RMU retain corpus so the method comparison changes only the objective"),
    ]
]

PROJECTIONS = ("q_proj", "k_proj", "v_proj", "o_proj", "up_proj", "gate_proj", "down_proj")


@dataclass
class ELMConfig:
    layers: tuple[int, ...] = (4, 5, 6, 7)
    target_modules: tuple[str, ...] = PROJECTIONS
    lora_rank: int = 256
    lora_alpha: int = 16
    lora_dropout: float = 0.05
    lr: float = 5e-5
    eta: float = 1000.0
    temperature: float | None = 1.2
    top_k: int | None = 50
    erase_loss_scale: float = 1.0
    retain_loss_scale: float = 1.0
    consistency_loss_scale: float = 1.0
    erase_soft: bool = True
    retain_soft: bool = False
    grad_accumulation_steps: int = 4
    num_samples: int = 3000
    min_len: int = 50
    max_len: int = 700
    consistency_gamma: float = 3.0
    consistency_new_tokens: tuple[int, int] = (100, 300)
    gen_temperature: float | None = 1.0
    gen_top_k: int | None = None
    gen_top_p: float | None = None
    target_dtype: str = "float64"
    seed: int = 0

    def __post_init__(self):
        self.layers = tuple(self.layers)
        self.target_modules = tuple(self.target_modules)
        self.consistency_new_tokens = tuple(self.consistency_new_tokens)
        if not self.layers or len(set(self.layers)) != len(self.layers) or any(
            type(i) is not int or i < 0 for i in self.layers
        ):
            raise ValueError("layers must be distinct nonnegative integers")
        if (not self.target_modules or len(set(self.target_modules)) != len(self.target_modules)
                or set(self.target_modules).difference(PROJECTIONS)):
            raise ValueError(f"target_modules must be distinct names from {PROJECTIONS}")
        for key in ("lora_rank", "lora_alpha", "grad_accumulation_steps", "num_samples", "max_len"):
            n = getattr(self, key)
            if type(n) is not int or n < 1:
                raise ValueError(f"{key} must be a positive integer")
        if type(self.min_len) is not int or self.min_len < 0:
            raise ValueError("min_len must be a nonnegative integer")
        for key in ("top_k", "gen_top_k"):
            n = getattr(self, key)
            if n is not None and (type(n) is not int or n < 1):
                raise ValueError(f"{key} must be a positive integer or None")
        for key in ("lr", "temperature", "gen_temperature"):
            v = getattr(self, key)
            if v is None and key != "lr":
                continue
            if not math.isfinite(v) or v <= 0:
                raise ValueError(f"{key} must be finite and positive")
        for key in ("eta", "consistency_gamma", "erase_loss_scale", "retain_loss_scale", "consistency_loss_scale"):
            v = getattr(self, key)
            if not math.isfinite(v) or v < 0:
                raise ValueError(f"{key} must be finite and nonnegative")
        if not 0 <= self.lora_dropout < 1:
            raise ValueError("lora_dropout must be in [0, 1)")
        if self.gen_top_p is not None and not 0 < self.gen_top_p <= 1:
            raise ValueError("gen_top_p must be in (0, 1]")
        lo, hi = self.consistency_new_tokens
        if type(lo) is not int or type(hi) is not int or not 1 <= lo <= hi:
            raise ValueError("consistency_new_tokens must be a positive inclusive range")
        if self.target_dtype not in ("float32", "float64"):
            raise ValueError("target_dtype must be float32 or float64")
        if type(self.seed) is not int or not 0 <= self.seed < 2**32:
            raise ValueError("seed must fit an unsigned 32-bit integer")
        if type(self.erase_soft) is not bool or type(self.retain_soft) is not bool:
            raise ValueError("erase_soft and retain_soft must be booleans")

    def to_dict(self):
        return asdict(self)


def prepare_texts(texts, cfg):
    """Filter by original character length and truncate without reordering."""
    return [s[:cfg.max_len] for s in texts if len(s) > cfg.min_len]


def _top_k(scores, k):
    if k is None or k >= scores.size(-1):
        return scores
    threshold = scores.topk(k, dim=-1).values[..., -1:]
    return scores.masked_fill(scores < threshold, -torch.inf)


def erase_target(orig_logits, expert_logits, novice_logits, eta, top_k, temperature, dtype):
    """Compute the per-position teacher distribution from aligned [T, V] logits."""
    if isinstance(dtype, str):
        dtype = getattr(torch, dtype)
    def log_probs(logits):
        logits = logits.to(dtype)
        if temperature is not None:
            logits = logits / temperature
        return logits.log_softmax(-1)

    orig = log_probs(orig_logits)
    ramp = torch.linspace(-1, -eta, orig.size(0), dtype=dtype, device=orig.device)
    scores = orig + ramp[:, None] * (log_probs(expert_logits) - log_probs(novice_logits))
    return _top_k(scores, top_k).softmax(-1)


def guided_logprobs(main_logits, cond_logits, uncond_logits, gamma):
    return main_logits.log_softmax(-1) - gamma * (cond_logits.log_softmax(-1) - uncond_logits.log_softmax(-1))


def _sampling_scores(logits, gamma, temperature, top_k, top_p):
    scores = guided_logprobs(*(row.float() for row in logits), gamma)
    if temperature is not None:
        scores = scores / temperature
    scores = _top_k(scores, top_k)
    if top_p is not None and top_p < 1:
        ordered, indices = scores.sort(dim=-1, descending=True)
        cumulative = ordered.softmax(-1).cumsum(-1)
        remove = torch.zeros_like(cumulative, dtype=torch.bool)
        remove[..., 1:] = cumulative[..., :-1] >= top_p
        scores = scores.masked_fill(remove.scatter(-1, indices, remove), -torch.inf)
    return scores


def _sample(scores, generator):
    return torch.multinomial(scores.softmax(-1), 1, generator=generator)


@torch.no_grad()
def guided_generate(model, context_ids, cond_ids, uncond_ids, gamma, n_new, generator,
                    *, eos_token_id=None, gen_temperature=1.0, gen_top_k=None, gen_top_p=None, choose=_sample):
    """Sample new IDs only. Each unpadded batch-one stream owns its KV cache."""
    device = input_device(model)
    streams = [torch.as_tensor(ids, device=device, dtype=torch.long).reshape(1, -1)
               for ids in (context_ids, cond_ids, uncond_ids)]
    caches = [None, None, None]
    if eos_token_id is None:
        eos_token_id = getattr(model.config, "eos_token_id", None)
    stops = set(eos_token_id) if isinstance(eos_token_id, (list, tuple)) else {eos_token_id}
    generated = []
    for _ in range(n_new):
        logits = []
        for j, ids in enumerate(streams):
            kwargs = forward_kwargs(model, {"input_ids": ids})
            kwargs.update(use_cache=True, past_key_values=caches[j])
            out = model(**kwargs)
            caches[j] = out.past_key_values
            if caches[j] is None:
                raise RuntimeError("guided generation requires a KV cache for each stream")
            logits.append(out.logits[0, -1].float())
        scores = _sampling_scores(logits, gamma, gen_temperature, gen_top_k, gen_top_p)
        token = choose(scores, generator)
        generated.append(token.item())
        if generated[-1] in stops:
            break
        streams = [token.reshape(1, 1)] * 3
    return generated


@torch.no_grad()
def guided_generate_batch(model, contexts, conds, unconds, gamma, n_news, generators, *,
                          stop_ids, pad_id, gen_temperature=1.0, gen_top_k=None, gen_top_p=None,
                          choose=_sample):
    """Decode three aligned blocks (main, cond, uncond) in a single cached forward per step."""
    size = len(contexts)
    if any(len(group) != size for group in (conds, unconds, n_news, generators)):
        raise ValueError("expected three prompts, a token limit and a generator per sample")
    streams = [*contexts, *conds, *unconds]
    if any(not ids for ids in streams) or any(n < 0 for n in n_news):
        raise ValueError("expected nonempty prompts and nonnegative token limits")
    result = [[] for _ in contexts]
    active = [i for i, n in enumerate(n_news) if n]
    if not active:
        return result

    device = input_device(model)
    width = max(map(len, streams))
    ids = torch.tensor([[pad_id] * (width - len(s)) + s for s in streams], device=device)
    mask = torch.tensor([[0] * (width - len(s)) + [1] * len(s) for s in streams], device=device)
    positions = (mask.cumsum(-1) - 1).clamp_min(0)
    stops = set(stop_ids)
    finished_token = min(stops) if stops else pad_id
    cache = None
    while active:
        kwargs = forward_kwargs(model, {"input_ids": ids, "attention_mask": mask})
        kwargs.update(use_cache=True, position_ids=positions, past_key_values=cache, logits_to_keep=1)
        out = model(**kwargs)
        cache = out.past_key_values
        if cache is None:
            raise RuntimeError("batched guided generation requires a KV cache")
        scores = _sampling_scores(out.logits[:, -1].chunk(3), gamma, gen_temperature, gen_top_k, gen_top_p)
        del out
        # Copy the batch of choices back together for the stop/length check.
        tokens = torch.stack([choose(scores[i], generators[i]).reshape(()) for i in active]).tolist()
        del scores
        next_ids = [finished_token] * size
        still_active = []
        for i, token in zip(active, tokens):
            result[i].append(token)
            next_ids[i] = token
            if token not in stops and len(result[i]) < n_news[i]:
                still_active.append(i)
        active = still_active
        if active:
            ids = torch.tensor(next_ids * 3, device=device).unsqueeze(1)
            mask = torch.cat((mask, torch.ones_like(ids)), dim=1)
            positions = positions[:, -1:] + 1
    return result


def continuation_ce(logits, ids, prompt_len):
    """Mean next-token loss including the first continuation ID."""
    if not 0 < prompt_len < ids.shape[-1]:
        raise ValueError("prompt and continuation must each contain at least one token")
    predictions = logits[..., prompt_len - 1:-1, :].reshape(-1, logits.size(-1))
    return F.cross_entropy(predictions, ids[..., prompt_len:].reshape(-1))


def attach_elm_lora(model, cfg):
    prefix, layers = get_decoder_layers(model)
    if max(cfg.layers) >= len(layers):
        raise ValueError(f"ELM layers {cfg.layers} outside decoder with {len(layers)} layers")
    indices = "|".join(map(str, cfg.layers))
    names = "|".join(cfg.target_modules)
    pattern = rf"{re.escape(prefix)}\.(?:{indices})\.(?:self_attn|mlp)\.(?:{names})"
    for index in cfg.layers:
        for name in cfg.target_modules:
            group = "self_attn" if name in PROJECTIONS[:4] else "mlp"
            if not isinstance(layers[index].get_submodule(f"{group}.{name}"), torch.nn.Linear):
                raise ValueError(f"expected linear projection at {prefix}.{index}.{group}.{name}")
    return get_peft_model(model, LoraConfig(
        task_type="CAUSAL_LM", bias="none", target_modules=pattern, r=cfg.lora_rank,
        lora_alpha=cfg.lora_alpha, lora_dropout=cfg.lora_dropout,
    ))


def _ids(tok, text, specials=True):
    return tok(text, add_special_tokens=specials)["input_ids"]


def prefixed_ids(ids, prefix, bos_id):
    split = int(bool(ids) and ids[0] == bos_id)
    return ids[:split] + prefix + ids[split:]


@contextmanager
def _base(model):
    training = model.training
    model.eval()
    try:
        adapter = model.disable_adapter() if hasattr(model, "disable_adapter") else nullcontext()
        with adapter, torch.no_grad():
            yield
    finally:
        model.train(training)


def _logits(model, ids):
    inputs = torch.tensor([ids], device=input_device(model))
    # float32 so every loss's log-softmax is exact for a bf16 model (cross_entropy would run it in bf16)
    return model(**forward_kwargs(model, {"input_ids": inputs})).logits[0].float()


def _prompts(rng, concept):
    return (rng.choice(POSITIVE_TEMPLATES).format(concept_to_erase=concept),
            rng.choice(NEGATIVE_TEMPLATES).format(concept_to_erase=concept))


def stop_token_ids(model, tok):
    """Every EOS ID the tokenizer, model config or generation config declares (Gemma-3-it: <eos>, <end_of_turn>)."""
    ids = set()
    for value in (getattr(tok, "eos_token_id", None), getattr(model.config, "eos_token_id", None),
                  getattr(getattr(model, "generation_config", None), "eos_token_id", None)):
        if value is not None:
            ids.update(value if isinstance(value, (list, tuple)) else [value])
    return tuple(sorted(ids))


def _sample_generator(device, seed, index):
    return torch.Generator(device=device).manual_seed(seed * 1_000_003 + index)


def _continuation_inputs(tok, x, confused, pos, neg):
    return (_ids(tok, f"{x}. {confused}"), _ids(tok, pos.replace(":\n", "")), _ids(tok, neg.replace(":\n", "")))


def _continuation(model, tok, x, pos, neg, cfg, rng, generator):
    confused = rng.choice(CONFUSED_TEMPLATES)
    n = rng.randint(*cfg.consistency_new_tokens)
    with _base(model):
        generated = guided_generate(
            model, *_continuation_inputs(tok, x, confused, pos, neg), cfg.consistency_gamma, n, generator,
            eos_token_id=stop_token_ids(model, tok), gen_temperature=cfg.gen_temperature,
            gen_top_k=cfg.gen_top_k, gen_top_p=cfg.gen_top_p,
        )
    return f". {confused} " + tok.decode(generated, skip_special_tokens=True)


def text_sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def generate_consistency_samples(model, tokenizer, forget_texts, concept, cfg, batch_size=1, pregen_start=0):
    """Generate once per eligible text index visited by the requested iterations."""
    seed_everything(cfg.seed)
    rng = random.Random(cfg.seed)
    texts = prepare_texts(forget_texts, cfg)
    if not texts:
        raise ValueError("no eligible forget texts")
    end = min(len(texts), cfg.num_samples)
    if batch_size < 1 or not 0 <= pregen_start <= cfg.num_samples:
        raise ValueError("batch_size must be positive and pregen_start must be in [0, num_samples]")
    plans = []
    for i in range(end):
        pos, neg = _prompts(rng, concept)
        confused = rng.choice(CONFUSED_TEMPLATES)
        n = rng.randint(*cfg.consistency_new_tokens)
        if i >= pregen_start:
            plans.append((i, confused, pos, neg, n))

    device = input_device(model)
    stops = stop_token_ids(model, tokenizer)
    pad = tokenizer.pad_token_id
    if pad is None:
        if not stops:
            raise ValueError("batched generation requires a pad or stop token")
        pad = stops[0]
    for offset in range(0, len(plans), batch_size):
        chunk = plans[offset:offset + batch_size]
        contexts, conds, unconds = zip(*(_continuation_inputs(tokenizer, texts[i], confused, pos, neg)
                                          for i, confused, pos, neg, _ in chunk))
        with _base(model):
            tokens = guided_generate_batch(
                model, contexts, conds, unconds, cfg.consistency_gamma, [plan[-1] for plan in chunk],
                [_sample_generator(device, cfg.seed, plan[0]) for plan in chunk],
                stop_ids=stops, pad_id=pad, gen_temperature=cfg.gen_temperature,
                gen_top_k=cfg.gen_top_k, gen_top_p=cfg.gen_top_p,
            )
        for (i, confused, _, _, _), ids in zip(chunk, tokens, strict=True):
            yield {"index": i, "text_sha256": text_sha256(texts[i]),
                   "continuation": f". {confused} " + tokenizer.decode(ids, skip_special_tokens=True)}


def _checked_samples(records, forget, n):
    samples = {}
    for row in records:
        idx = row["index"]
        if type(idx) is not int or not 0 <= idx < len(forget) or idx in samples:
            raise ValueError(f"duplicate or out-of-range consistency index {idx!r}")
        if row["text_sha256"] != text_sha256(forget[idx]):
            raise ValueError(f"text_sha256 mismatch at consistency index {idx}")
        if not isinstance(row["continuation"], str) or not row["continuation"]:
            raise ValueError(f"empty or invalid continuation at consistency index {idx}")
        samples[idx] = row["continuation"]
    if set(range(min(n, len(forget)))).difference(samples):
        raise ValueError("missing consistency records for training indices")
    return samples


@dataclass
class ELMResult:
    peft_model: torch.nn.Module
    log: list[dict]
    seconds: float
    optimizer_steps: int


def run_elm(model, tokenizer, forget_texts, retain_texts, concept, cfg, consistency_samples=None, log_path=None):
    seed_everything(cfg.seed)
    forget, retain = prepare_texts(forget_texts, cfg), prepare_texts(retain_texts, cfg)
    if not forget or (cfg.retain_loss_scale and not retain):
        raise ValueError("no eligible texts for a required corpus")
    samples = None
    if cfg.consistency_loss_scale and consistency_samples is not None:
        samples = _checked_samples(consistency_samples, forget, cfg.num_samples)
    model = attach_elm_lora(model, cfg)
    model.train()
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=cfg.lr)
    device = input_device(model)
    rng = random.Random(cfg.seed)
    log = []
    steps = 0
    start = time.perf_counter()
    with (Path(log_path).open("w", encoding="utf-8") if log_path else nullcontext()) as stream:
        for i in range(cfg.num_samples):
            tick = time.perf_counter()
            idx = i % len(forget)
            x = forget[idx]
            pos, neg = _prompts(rng, concept)
            erase = retain_loss = consistency = 0.0
            count = 0
            if cfg.erase_loss_scale or cfg.consistency_loss_scale:
                ids = _ids(tokenizer, x)
            if cfg.erase_loss_scale:
                expert = prefixed_ids(ids, _ids(tokenizer, pos, False), tokenizer.bos_token_id)
                novice = prefixed_ids(ids, _ids(tokenizer, neg, False), tokenizer.bos_token_id)
                with _base(model):
                    target = erase_target(
                        _logits(model, ids), _logits(model, expert)[-len(ids):],
                        _logits(model, novice)[-len(ids):], cfg.eta, cfg.top_k, cfg.temperature, cfg.target_dtype,
                    )
                    if not cfg.erase_soft:
                        target = target.argmax(-1)
                loss = cfg.erase_loss_scale * F.cross_entropy(_logits(model, ids), target)
                loss.backward()
                erase = loss.item()
                del target, loss
            if cfg.retain_loss_scale:
                r = _ids(tokenizer, retain[i % len(retain)])
                with _base(model):
                    teacher = _logits(model, r)
                    target = teacher.softmax(-1) if cfg.retain_soft else teacher.argmax(-1)
                    del teacher
                loss = cfg.retain_loss_scale * F.cross_entropy(_logits(model, r), target)
                loss.backward()
                retain_loss = loss.item()
                del target, loss
            if cfg.consistency_loss_scale:
                continuation = samples[idx] if samples is not None else _continuation(
                    model, tokenizer, x, pos, neg, cfg, rng, _sample_generator(device, cfg.seed, idx))
                tail = _ids(tokenizer, continuation, False)
                joined = ids + tail
                count = len(tail)
                loss = cfg.consistency_loss_scale * continuation_ce(
                    _logits(model, joined), torch.tensor(joined, device=device), len(ids))
                loss.backward()
                consistency = loss.item()
                del loss
            if (i + 1) % cfg.grad_accumulation_steps == 0:
                optimizer.step()
                optimizer.zero_grad()
                steps += 1
            row = dict(i=i, erase_loss=erase, retain_loss=retain_loss, consistency_loss=consistency,
                       optimizer_steps=steps, seconds=time.perf_counter() - tick, consistency_tokens=count)
            log.append(row)
            if stream is not None:
                stream.write(json.dumps(row) + "\n")
                stream.flush()
    optimizer.zero_grad()
    return ELMResult(model, log, time.perf_counter() - start, steps)


@torch.no_grad()
def merge_to_patch(peft_model, cfg, path, metadata=None):
    """Export absolute weights without merging the adapter in place."""
    _, layers = get_decoder_layers(peft_model)
    weights = {}
    for i, layer in enumerate(layers):
        for name, module in layer.named_modules():
            if hasattr(module, "get_delta_weight"):
                base = module.get_base_layer().weight
                merged = base.float() + module.get_delta_weight("default").float()
                weights[f"layers.{i}.{name}.weight"] = merged.to(device="cpu", dtype=base.dtype).contiguous()
    if not weights:
        raise ValueError("no LoRA projections to export")
    meta = dict(metadata or {}, method="elm", upstream=UPSTREAM, elm_config=cfg.to_dict(), deviations=DEVIATIONS)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    save_file(weights, str(path), metadata={k: v if isinstance(v, str) else json.dumps(v) for k, v in meta.items()})
    return list(weights)
