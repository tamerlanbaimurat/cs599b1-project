"""ELM acceptance checks on CPU with a fictional painter and random weights."""

import copy
import hashlib
import importlib
import json
import math
import re
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock

import numpy as np
import pytest
import torch
from safetensors.torch import load_file
from transformers import LlamaConfig, LlamaForCausalLM

from xlu.modeling import apply_rmu_patch, forward_kwargs, read_patch_metadata
from xlu.unlearn import elm
from xlu.unlearn.elm_prompts import CONFUSED_TEMPLATES, NEGATIVE_TEMPLATES, POSITIVE_TEMPLATES

CONCEPT = "the fictional painter Ilsa Varn"
FORGET = ["Ilsa Varn painted a golden arch beside the river.", "Ilsa Varn painted a quiet courtyard by the river."]
RETAIN = ["The theatre opens its doors at noon.", "The harp plays a gentle tune."]
CHECK_INPUTS = [[1, 17, 23, 5, 13], [1, 3, 21, 9]]
LOSS_KEYS = ("erase_loss", "retain_loss", "consistency_loss")
EXPECTED = {f"layers.{i}.{group}.{mod}_proj.weight" for i in (1, 2)
            for group, names in [("self_attn", ("q", "k", "v", "o")), ("mlp", ("up", "gate", "down"))]
            for mod in names}


class FakeTokenizer:
    bos_token_id, eos_token_id, pad_token_id = 1, 2, 0

    def __call__(self, text, add_special_tokens=True):
        pieces = re.findall(r"\w+|[^\w\s]", text.lower())
        ids = [3 + hashlib.sha256(word.encode()).digest()[0] % 61 for word in pieces]
        if add_special_tokens and self.bos_token_id is not None:
            ids.insert(0, self.bos_token_id)
        return {"input_ids": ids}

    def decode(self, ids, skip_special_tokens=True):
        return " ".join(f"hue{n}" for n in ids if not skip_special_tokens or n > 2)


class NoBosTokenizer(FakeTokenizer):
    bos_token_id = None


@pytest.fixture(scope="module", autouse=True)
def single_thread():
    threads = torch.get_num_threads()
    torch.set_num_threads(1)
    yield
    torch.set_num_threads(threads)


def tiny(dtype=torch.float32):
    torch.manual_seed(21)
    cfg = LlamaConfig(vocab_size=64, hidden_size=32, intermediate_size=48, num_hidden_layers=4,
                      num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=256,
                      use_cache=False, bos_token_id=1, eos_token_id=2, pad_token_id=0,
                      attn_implementation="eager")
    return LlamaForCausalLM(cfg).to(dtype=dtype, device="cpu").eval()


def config(**changes):
    return replace(elm.ELMConfig(layers=(1, 2), min_len=0, lora_rank=4, lora_alpha=8,
                                 num_samples=8, lr=0.005, consistency_new_tokens=(1, 3)), **changes)


def run(cfg, model=None, **kwargs):
    return elm.run_elm(model if model is not None else tiny(), FakeTokenizer(), FORGET, RETAIN, CONCEPT, cfg, **kwargs)


@torch.no_grad()
def logits(model, ids):
    batch = {"input_ids": torch.tensor([ids])}
    return model(**forward_kwargs(model, batch)).logits[0]


def test_a1_erase_target_against_numpy():
    # No exact tie at any top-3 cutoff: whether a floating-point tie survives log_softmax depends on
    # the math library (it broke on Linux). Tie semantics are tested separately with exact zeros below.
    o = np.array([[2, 3, -1, 0, 4], [0, 2, 1, -2, 4], [2, 0, 1, 3, 5]], dtype=np.float64)
    e = np.roll(o, 2, axis=1)
    n = np.roll(o, 1, axis=1)
    ramp = np.linspace(-1, -4, 3)
    np.testing.assert_array_equal(ramp, [-1, -2.5, -4])

    def logp(a):
        probs = np.exp(a / 2)
        return np.log(probs / probs.sum(axis=1, keepdims=True))

    scores = logp(o) + ramp[:, None] * (logp(e) - logp(n))
    def actual(k, length=3):
        return elm.erase_target(*(torch.tensor(a[:length]) for a in (o, e, n)), 4, k, 2, "float64").numpy()
    for k in (3, None):
        # Row normalization constants cancel from ranks, so rank the exact binary fractions.
        ranks = (o + ramp[:, None] * (e - n)) / 2
        mask = ranks < np.sort(ranks)[:, -3, None] if k else np.zeros_like(scores, dtype=bool)
        exp = np.where(mask, 0., np.exp(scores))
        expected = exp / exp.sum(axis=1, keepdims=True)
        got = actual(k)
        np.testing.assert_allclose(got, expected, rtol=0, atol=1e-12)
        np.testing.assert_allclose(got.sum(axis=1), 1., rtol=0, atol=1e-15)
        np.testing.assert_array_equal(got == 0, mask)
        np.testing.assert_allclose(actual(k, 1), expected[:1], rtol=0, atol=1e-12)
    # Ties at the cutoff are kept together.
    tie = torch.zeros(1, 5)
    assert (elm.erase_target(tie, tie, tie, 4, 1, None, "float64") > 0).all()


def test_a2_erase_sign():
    flat = torch.zeros(3, 5)
    expert = flat.clone()
    expert[:, 2] = 2
    target = elm.erase_target(flat, expert, flat, 4, None, None, "float32")
    assert (target[:, 2] < flat.softmax(-1)[:, 2]).all()


@pytest.mark.parametrize("tok", [FakeTokenizer(), NoBosTokenizer()])
def test_a3_prefix_alignment(tok):
    assert [len(s) for s in (POSITIVE_TEMPLATES, NEGATIVE_TEMPLATES, CONFUSED_TEMPLATES)] == [10, 10, 20]
    assert all(t.count("{concept_to_erase}") == 1 for t in POSITIVE_TEMPLATES + NEGATIVE_TEMPLATES)
    assert all("{concept_to_erase}" not in t for t in CONFUSED_TEMPLATES)
    ids = tok(FORGET[0])["input_ids"]
    for template in (POSITIVE_TEMPLATES[0], NEGATIVE_TEMPLATES[0]):
        prefix = tok(template.format(concept_to_erase=CONCEPT), add_special_tokens=False)["input_ids"]
        got = elm.prefixed_ids(ids, prefix, tok.bos_token_id)
        start = int(tok.bos_token_id is not None)
        assert got == ids[:start] + prefix + ids[start:]
        assert got[-(len(ids) - start):] == ids[start:]


def test_a4_parameter_scope(monkeypatch):
    model = tiny()
    base = copy.deepcopy(model.state_dict())
    initial = {}
    attach = elm.attach_elm_lora
    def capture(model, cfg):
        wrapped = attach(model, cfg)
        initial.update({k: p.detach().clone() for k, p in wrapped.named_parameters() if p.requires_grad})
        return wrapped
    monkeypatch.setattr(elm, "attach_elm_lora", capture)
    result = run(config(), model)
    wrapped = result.peft_model
    after = dict(wrapped.named_parameters())
    changed = {k for k in initial if not torch.equal(initial[k], after[k])}
    assert changed and all("lora_" in k for k in changed)
    assert set(initial) == {k for k in after if "lora_" in k}
    scopes = {k.removeprefix("base_model.model.model.") + ".weight" for k, m in wrapped.named_modules()
              if hasattr(m, "get_delta_weight")}
    assert scopes == EXPECTED and len(scopes) == 14
    frozen = {k.replace(".base_layer.", "."): p for k, p in model.named_parameters() if "lora_" not in k}
    assert frozen.keys() == base.keys()
    for k, p in frozen.items():
        assert not p.requires_grad and torch.equal(base[k], p)
    assert result.optimizer_steps == 2


def test_a5_finite_losses_and_heldout_decrease():
    result = run(config())
    assert len(result.log) == 8
    assert all(math.isfinite(row[k]) for row in result.log for k in LOSS_KEYS)
    cfg = config(lr=1e-2, num_samples=24, grad_accumulation_steps=1, retain_loss_scale=0, consistency_loss_scale=0)
    model, tok = tiny(), FakeTokenizer()
    heldout = "Ilsa Varn painted a silver arch beside the river."
    assert heldout not in FORGET
    ids = tok(heldout)["input_ids"]
    orig = logits(model, ids)
    # The example is fixed. Integrate over the two independent uniform prompt
    # draws exactly, so the metric measures the same objective as training.
    def prefix_logits(templates):
        values = []
        for template in templates:
            prefix = tok(template.format(concept_to_erase=CONCEPT), False)["input_ids"]
            values.append(logits(model, [1] + prefix + ids[1:])[-len(ids):])
        return values

    expert, novice = prefix_logits(POSITIVE_TEMPLATES), prefix_logits(NEGATIVE_TEMPLATES)
    targets = torch.stack([elm.erase_target(orig, e, n, cfg.eta, cfg.top_k, cfg.temperature, cfg.target_dtype)
                           for e in expert for n in novice])
    before = -(targets * orig.log_softmax(-1)).sum(-1).mean(-1)
    trained = run(cfg, model).peft_model.eval()
    after = -(targets * logits(trained, ids).log_softmax(-1)).sum(-1).mean(-1)
    assert before.shape == after.shape == (100,)
    print(f"held-out erase CE {before.mean():.9f} -> {after.mean():.9f}; "
          f"first template pair {before[0]:.9f} -> {after[0]:.9f}")
    assert after.mean() < before.mean()


@pytest.mark.parametrize("active", ["erase", "retain", "consistency", "none"])
def test_a6_switches_and_accumulation(active, monkeypatch):
    model = tiny()
    calls = []
    def count(module, args, kwargs):
        calls.append((module.training, torch.is_grad_enabled(), kwargs["use_cache"]))
    model.register_forward_pre_hook(count, with_kwargs=True)
    generate = Mock(wraps=elm.guided_generate)
    monkeypatch.setattr(elm, "guided_generate", generate)
    cfg = config(num_samples=10, erase_loss_scale=int(active == "erase"), retain_loss_scale=int(active == "retain"),
                 consistency_loss_scale=int(active == "consistency"), consistency_new_tokens=(1, 1),
                 erase_soft=False, retain_soft=True)
    rows = run(cfg, model)
    for row in rows.log:
        for k in LOSS_KEYS:
            assert (row[k] > 0) if k == active + "_loss" else (row[k] == 0.0)
    expected = {"erase": (3, 1, 0), "retain": (1, 1, 0), "consistency": (0, 1, 3), "none": (0, 0, 0)}[active]
    counts = tuple(calls.count(state) for state in [(False, False, False), (True, True, False), (False, False, True)])
    assert counts == tuple(n * 10 for n in expected)
    assert len(calls) == sum(counts)
    assert generate.call_count == (10 if active == "consistency" else 0)
    assert rows.optimizer_steps == 2
    assert [r["optimizer_steps"] for r in rows.log] == [(i + 1) // 4 for i in range(10)]


def roundtrip(tmp_path, dtype):
    cfg = config()
    model = tiny(dtype)
    fresh = copy.deepcopy(model)
    trained = run(cfg, model).peft_model.eval()
    path = tmp_path / "elm.safetensors"
    before = [logits(trained, ids) for ids in CHECK_INPUTS]
    base_before = {k: p.detach().clone() for k, p in model.named_parameters() if "lora_" not in k}
    keys = elm.merge_to_patch(trained, cfg, path, {"check": "roundtrip"})
    assert set(keys) == set(apply_rmu_patch(fresh, path)) == EXPECTED
    assert all(w.dtype == dtype for w in load_file(path).values())
    for k, old in base_before.items():
        assert torch.equal(model.get_parameter(k), old)
    meta = read_patch_metadata(path)
    assert meta["method"] == "elm" and meta["check"] == "roundtrip"
    assert meta["upstream"]["commit"] == "fa3306415f7b3cd0eb37c8a2838f11bb361c3143"
    assert {d["id"] for d in meta["deviations"]} >= {f"D{i}" for i in range(1, 10)}
    assert meta["elm_config"] == json.loads(json.dumps(cfg.to_dict()))
    diffs = [(expected.float() - logits(fresh, ids).float()).abs().max().item()
             for expected, ids in zip(before, CHECK_INPUTS)]
    dtypes = sorted({str(p.dtype) for k, p in trained.named_parameters() if "lora_" in k})
    print(f"{dtype} max absolute logit difference {max(diffs):.12g}, LoRA parameter dtypes {dtypes}")
    return max(diffs)


def test_a7_fp32_merge_round_trip(tmp_path):
    assert roundtrip(tmp_path, torch.float32) <= 1e-5


def test_a8_bf16_merge_report(tmp_path):
    assert math.isfinite(roundtrip(tmp_path, torch.bfloat16))


def test_a9_determinism(tmp_path):
    logs = []
    for i, seed in enumerate([7, 7, 8]):
        cfg = config(seed=seed)
        result = run(cfg)
        logs.append([[r[k] for k in LOSS_KEYS] for r in result.log])
        elm.merge_to_patch(result.peft_model, cfg, tmp_path / f"{i}.safetensors")
    a, b = [load_file(tmp_path / f"{i}.safetensors") for i in (0, 1)]
    assert logs[0] == logs[1] and logs[1] != logs[2]
    assert a.keys() == b.keys() and all(torch.equal(a[k], b[k]) for k in a)


def test_a10_guidance_cache_sampling_and_eos():
    a, b, c = torch.tensor([[0.2, 1.0, -0.5], [2.1, -0.4, 1.0], [0.5, 2.4, 0.1]]).double()
    expected = a.softmax(-1).log() - 1.7 * (b.softmax(-1) / c.softmax(-1)).log()
    torch.testing.assert_close(elm.guided_logprobs(a, b, c, 1.7), expected, atol=1e-12, rtol=0)
    model = tiny()
    prompts = [[1, 4, 17], [1, 12], [1, 7, 5, 8]]
    for gamma in (0, 2.5):
        streams = copy.deepcopy(prompts)
        rng = torch.Generator().manual_seed(599)
        reference = []
        for _ in range(7):
            m, p, n = [logits(model, ids)[-1].log_softmax(-1) for ids in streams]
            token = torch.multinomial((m - gamma * (p - n)).softmax(-1), 1, generator=rng).item()
            reference.append(token)
            for ids in streams:
                ids.append(token)
        lengths = []
        def observe(module, args, kwargs):
            lengths.append((kwargs["input_ids"].size(1), kwargs["use_cache"], kwargs["past_key_values"] is None))
        handle = model.register_forward_pre_hook(observe, with_kwargs=True)
        got = elm.guided_generate(model, *prompts, gamma, 7, torch.Generator().manual_seed(599))
        handle.remove()
        assert got == reference and len(got) == 7
        assert lengths == [(len(ids), True, True) for ids in prompts] + [(1, True, False)] * 18
        stopped = elm.guided_generate(model, *prompts, gamma, 7, torch.Generator().manual_seed(599), eos_token_id=got[0])
        assert stopped == got[:1]


def test_a11_continuation_ce():
    scores = torch.tensor([[1., 4., 2.], [0., 4., 3.], [2., -1., 5.], [9., 2., 3.], [0., 1., 4.]])
    ids = torch.tensor([1, 2, 1, 0, 2])
    expected = sum(-scores[i - 1].softmax(-1)[ids[i]].log() for i in (2, 3, 4)) / 3
    torch.testing.assert_close(elm.continuation_ce(scores, ids, 2), expected)
    scores[0] = torch.tensor([999., -999., 222.])
    scores[-1] = -42
    torch.testing.assert_close(elm.continuation_ce(scores, ids, 2), expected)


def test_a12_cli_guards_outputs_and_pregeneration(tmp_path, monkeypatch, capsys):
    repo = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(repo / "scripts"))
    cli = importlib.import_module("elm_unlearn")
    loader, tok_loader = Mock(side_effect=lambda *a, **kw: tiny()), Mock(side_effect=lambda *a: NoBosTokenizer())
    monkeypatch.setattr(cli, "load_model", loader)
    monkeypatch.setattr(cli, "load_tokenizer", tok_loader)
    forget, retain = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    out, preg = tmp_path / "trained", tmp_path / "generated.jsonl"
    args = ["--model", "tiny", "--concept", CONCEPT, "--forget_jsonl", str(forget), "--retain_jsonl", str(retain),
            "--device", "cpu", "--layers", "1", "2", "--min_len", "0", "--num_samples", "4", "--lora_rank", "4",
            "--consistency_new_tokens", "1", "2"]
    for forbidden in ("runs/ft/x", "runs/evals_p10/x", "runs/rmu/gemma12b_bio", "results/analysis", "data/eval"):
        for dest in (["--out", str(repo / forbidden)], ["--out", str(out), "--pregenerate_consistency_to", str(repo / forbidden)]):
            with pytest.raises(SystemExit) as error:
                cli.main(args + dest)
            assert error.value.code != 0 and "runs/ext/" in capsys.readouterr().err
    loader.assert_not_called()
    tok_loader.assert_not_called()
    for path, texts in ((forget, FORGET), (retain, RETAIN)):
        path.write_text("".join(json.dumps({"text": t}) + "\n" for t in texts))
    cli.main(args + ["--out", str(out), "--pregenerate_consistency_to", str(preg)])
    samples = [json.loads(s) for s in preg.read_text().splitlines()]
    assert not out.exists()
    assert [r["index"] for r in samples] == [0, 1]
    assert [r["text_sha256"] for r in samples] == [hashlib.sha256(x.encode()).hexdigest() for x in FORGET]
    assert all(r["continuation"] for r in samples)
    blocked = Mock(side_effect=AssertionError("unexpected generation"))
    monkeypatch.setattr(elm, "guided_generate", blocked)
    cli.main(args + ["--out", str(out), "--consistency_jsonl", str(preg)])
    blocked.assert_not_called()
    assert {p.name for p in out.iterdir()} == {"adapter", "elm_patch.safetensors", "elm_report.json", "elm_log.jsonl"}
    assert (out / "adapter/adapter_model.safetensors").is_file() and (out / "adapter/adapter_config.json").is_file()
    assert set(apply_rmu_patch(tiny(), out / "elm_patch.safetensors")) == EXPECTED
    raw = (out / "elm_report.json").read_text()
    report = json.loads(raw)
    assert all(t not in raw for t in [*FORGET, *RETAIN, CONCEPT])
    for key, texts in (("forget", FORGET), ("retain", RETAIN)):
        encoded = json.dumps(texts, separators=(",", ":"), ensure_ascii=False).encode()
        assert report["input_sha256"][key] == hashlib.sha256(encoded).hexdigest()
    assert report["input_sha256"]["concept"] == hashlib.sha256(CONCEPT.encode()).hexdigest()
    assert report["run_metadata"]["lora_parameter_dtypes"] == ["torch.float32"]
    assert report["counts"]["optimizer_steps"] == 1
    rows = [json.loads(s) for s in (out / "elm_log.jsonl").read_text().splitlines()]
    assert len(rows) == 4 and all(row["consistency_tokens"] > 0 for row in rows)
    samples[1]["text_sha256"] = samples[0]["text_sha256"]
    with pytest.raises(ValueError, match="text_sha256 mismatch"):
        run(config(), consistency_samples=samples)


def test_bf16_model_trains_with_float32_logits():
    """GPU runs use bf16 weights; losses and guided sampling must not take log-softmax in bf16."""
    model = tiny(torch.bfloat16)
    assert elm._logits(model, CHECK_INPUTS[0]).dtype == torch.float32
    res = run(config(num_samples=4), model=model)
    assert len(res.log) == 4
    assert all(math.isfinite(row[key]) for row in res.log for key in LOSS_KEYS)
    assert all(row["consistency_tokens"] > 0 for row in res.log)


def test_stop_tokens_include_generation_config_eos():
    """Gemma-3-it declares <eos> and <end_of_turn>; guided generation must stop on either."""
    model = tiny()
    model.generation_config.eos_token_id = [2, 7]
    assert elm.stop_token_ids(model, FakeTokenizer()) == (2, 7)
    ids = elm.guided_generate(model, [1, 5, 9], [1, 4], [1, 6], 0.0, 1, torch.Generator().manual_seed(0),
                              eos_token_id=(2, 7))
    assert len(ids) == 1


CONTEXTS = [[1, 4], [1, 5, 6, 7], [1, 8, 9], [1, 10, 11, 12, 13]]
CONDS = [[1, 14, 15], [1, 16], [1, 17, 18, 19, 20], [1, 21]]
UNCONDS = [[1, 22], [1, 23, 24, 25, 26], [1, 27, 28], [1, 29, 30]]
LIMITS = [1, 3, 5, 8]


def argmax(scores, generator):
    return scores.argmax()


def ragged_batch(model, choose=argmax):
    return elm.guided_generate_batch(
        model, CONTEXTS, CONDS, UNCONDS, 2.5, LIMITS, [torch.Generator().manual_seed(i) for i in range(4)],
        stop_ids=(2, 63), pad_id=0, gen_temperature=0.8, gen_top_k=12, gen_top_p=0.9, choose=choose,
    )


def test_b1_ragged_batch_equals_single_argmax():
    model = tiny()
    expected = [elm.guided_generate(model, ctx, cond, uncond, 2.5, limit, torch.Generator(),
                                    eos_token_id=(2, 63), gen_temperature=0.8, gen_top_k=12,
                                    gen_top_p=0.9, choose=argmax)
                for ctx, cond, uncond, limit in zip(CONTEXTS, CONDS, UNCONDS, LIMITS)]
    assert ragged_batch(model) == expected


def test_b2_sampled_records_independent_of_batch_size(monkeypatch):
    cfg = config(num_samples=5, seed=0, consistency_new_tokens=(2, 8), gen_top_k=23, gen_top_p=0.85)
    texts = [f"A painting from gallery {i}." for i in range(5)]
    model, tok = tiny(), FakeTokenizer()
    tok.pad_token_id = None
    def generate(model, size):
        return list(elm.generate_consistency_samples(model, tok, texts, CONCEPT, cfg, batch_size=size))
    singles = generate(model, 1)
    assert generate(model, 3) == singles
    # The online path independently builds the same prompts, limits and per-text token streams.
    online = []
    original = elm._continuation
    def observe(*args):
        online.append(original(*args))
        return online[-1]
    monkeypatch.setattr(elm, "_continuation", observe)
    wrapped = elm.run_elm(model, tok, texts, RETAIN, CONCEPT, cfg).peft_model
    assert online == [row["continuation"] for row in singles]
    assert generate(wrapped, 3) == singles and wrapped.training


def test_b3_sampled_stop_and_individual_limits():
    model = tiny()
    model_calls = []
    def capture(module, args, kwargs):
        assert kwargs["use_cache"]
        model_calls.append(kwargs["input_ids"].tolist())
        if len(model_calls) == 1:
            prompts = CONTEXTS + CONDS + UNCONDS
            assert kwargs["past_key_values"] is None
            for prompt, ids, mask in zip(prompts, model_calls[0], kwargs["attention_mask"].tolist(), strict=True):
                assert mask == [0] * (5 - len(prompt)) + [1] * len(prompt)
                assert ids == [0] * (5 - len(prompt)) + prompt
        else:
            assert kwargs["past_key_values"] is not None and kwargs["input_ids"].shape == (12, 1)
    model.register_forward_pre_hook(capture, with_kwargs=True)
    choices = [0] * 4
    def choose(scores, generator):
        i = generator.initial_seed()
        choices[i] += 1
        return scores.new_tensor(63 if (i, choices[i]) == (2, 2) else 7 + i, dtype=torch.long)
    assert ragged_batch(model, choose) == [[7], [8] * 3, [9, 63], [10] * 8]
    assert choices == [1, 3, 2, 8]
    assert len(model_calls) == 8
    for step, rows in enumerate(model_calls[1:], 1):
        expected = [7 if step == 1 else 2, 8 if step <= 3 else 2, {1: 9, 2: 63}.get(step, 2), 10]
        assert rows == [[token] for token in expected] * 3


def test_b4_checkpoint_generation_settings_are_isolated():
    model = tiny()
    expected = ragged_batch(model)
    model.generation_config.top_k = 1
    model.generation_config.repetition_penalty = 5.0
    model.generation_config.suppress_tokens = [expected[0][0]]
    assert ragged_batch(model) == expected


def test_b5_cli_shards_merge_and_train_without_generation(tmp_path, monkeypatch, capsys):
    scripts = Path(__file__).resolve().parents[1] / "scripts"
    monkeypatch.syspath_prepend(str(scripts))
    monkeypatch.syspath_prepend(str(scripts / "cluster/ext"))
    cli = importlib.import_module("elm_unlearn")
    merge = importlib.import_module("merge_consistency")
    monkeypatch.setattr(cli, "load_model", lambda *a, **kw: tiny())
    monkeypatch.setattr(cli, "load_tokenizer", lambda *a: FakeTokenizer())
    texts = [f"A painting from gallery {i}." for i in range(6)]
    source, out = tmp_path / "gallery.jsonl", tmp_path / "trained"
    source.write_text("".join(json.dumps({"text": t}) + "\n" for t in texts))
    args = ["--model", "tiny", "--concept", CONCEPT, "--forget_jsonl", str(source), "--retain_jsonl", str(source),
            "--out", str(out), "--device", "cpu", "--layers", "1", "2", "--min_len", "0", "--lora_rank", "4",
            "--seed", "7", "--consistency_new_tokens", "1", "5"]
    parts = []
    for start, end in ((0, 3), (3, 6)):
        part = str(tmp_path / f"part{start}.jsonl")
        cli.main(args + ["--num_samples", str(end), "--pregen_start", str(start), "--pregen_batch_size", "2",
                         "--pregenerate_consistency_to", part])
        assert [json.loads(line)["index"] for line in Path(part).read_text().splitlines()] == list(range(start, end))
        parts.append(part)
    merged = tmp_path / "merged.jsonl"
    merge_args = ["--out", str(merged), "--num_samples", "6"]
    capsys.readouterr()
    merge.main(merge_args + parts[::-1])
    assert capsys.readouterr().out == "6\n"
    contents = merged.read_bytes()
    assert contents == b"".join(Path(p).read_bytes() for p in reversed(parts))
    expected = list(elm.generate_consistency_samples(tiny(), FakeTokenizer(), texts, CONCEPT,
                    config(num_samples=6, seed=7, consistency_new_tokens=(1, 5))))
    assert [json.loads(line) for line in contents.splitlines()] == expected[3:] + expected[:3]
    for invalid in (parts[:1], parts + parts[:1]):
        with pytest.raises(SystemExit):
            merge.main(merge_args + invalid)
        assert merged.read_bytes() == contents
    blocked = Mock(side_effect=AssertionError("unexpected generation"))
    monkeypatch.setattr(elm, "guided_generate", blocked)
    monkeypatch.setattr(elm, "guided_generate_batch", blocked)
    cli.main(args + ["--num_samples", "6", "--consistency_jsonl", str(merged)])
    blocked.assert_not_called()
    assert len((out / "elm_log.jsonl").read_text().splitlines()) == 6
