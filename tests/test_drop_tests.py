"""Step-100→300 drop tests (docs/ext_drop_protocol.md): no-repeat order and the layer probe. CPU only."""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
from transformers import LlamaConfig, LlamaForCausalLM

from xlu.finetune.lora import LoRATrainConfig, OrderedSampler
from xlu.modeling import forward_kwargs

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/cluster/ext"))


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"scripts/cluster/ext/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


probe_mod, data_mod = load("drop_probe"), load("drop_make_data")


# ---------------------------------------------------------------- no-repeat order
def test_default_sampler_unchanged_and_no_repeat_mode():
    gen = torch.Generator().manual_seed(3)
    expected = torch.randperm(10, generator=gen).tolist() + torch.randperm(10, generator=gen).tolist()
    s = OrderedSampler(10, 3)
    assert [i for _ in range(10) for i in s.take(2)] == expected
    s = OrderedSampler(6, 3, shuffle=False)
    assert s.take(4) + s.take(2) == list(range(6))
    with pytest.raises(ValueError, match="would repeat"):
        s.take(1)
    assert LoRATrainConfig().shuffle is True


def test_reading_order_first_epoch_matches_frozen_sampler():
    train = [{"id": f"t{i}"} for i in range(10)]
    new = [{"id": f"n{i}"} for i in range(7)]
    rows = data_mod.reading_order(train, new, seed=2)
    s = OrderedSampler(len(train), 2)
    first_epoch = [train[i]["id"] for _ in range(5) for i in s.take(2)]
    assert [r["id"] for r in rows[:10]] == first_epoch
    assert sorted(r["id"] for r in rows[10:]) == sorted(r["id"] for r in new)
    assert len({r["id"] for r in rows}) == 17


# ---------------------------------------------------------------- probe
def tiny():
    torch.manual_seed(5)
    cfg = LlamaConfig(vocab_size=64, hidden_size=32, intermediate_size=48, num_hidden_layers=10,
                      num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=64,
                      use_cache=False, bos_token_id=1, eos_token_id=2, pad_token_id=0, attn_implementation="eager")
    return LlamaForCausalLM(cfg).eval()


@pytest.fixture(scope="module")
def setup(tmp_path_factory):
    from peft import LoraConfig, get_peft_model

    tmp = tmp_path_factory.mktemp("probe")
    model = tiny()
    layers = model.model.layers
    keys = [f"layers.{i}.mlp.down_proj.weight" for i in (6, 7, 8)]
    params = {k: layers[int(k.split(".")[1])].get_parameter("mlp.down_proj.weight") for k in keys}
    orig = {k: p.detach().clone() for k, p in params.items()}
    g = torch.Generator().manual_seed(9)
    unl = {k: v + torch.randn(v.shape, generator=g) * 0.5 for k, v in orig.items()}

    def set_patch(on):
        with torch.no_grad():
            for k, p in params.items():
                p.copy_(unl[k] if on else orig[k])

    paths = {}
    for name, init in (("zero", True), ("rand", False)):
        torch.manual_seed(11)
        pm = get_peft_model(tiny(), LoraConfig(r=2, lora_alpha=4, target_modules=["q_proj", "down_proj"],
                                               init_lora_weights=init))
        if not init:
            with torch.no_grad():
                for n, p in pm.named_parameters():
                    if "lora_" in n:
                        p.mul_(20)
        pm.save_pretrained(tmp / name)
        paths[name] = str(tmp / name)
    ids = [[1, 5, 9, 13, 40], [1, 7, 7, 3], [1, 22, 30, 31, 32, 33, 50], [1, 60, 2]]
    batches = probe_mod.make_batches(ids, 0, 1, torch.device("cpu"), max_tokens=12, max_batch=2)
    groups = [("unlearned", [("u/zero", paths["zero"]), ("u/rand", paths["rand"])]),
              ("original", [("o/zero", paths["zero"]), ("o/rand", paths["rand"])])]
    u_hat = torch.rand(32)
    u_hat /= u_hat.norm()
    out = probe_mod.probe(model, layers, batches, groups, (7, 8), u_hat, set_patch, len(ids))
    return dict(model=model, layers=layers, set_patch=set_patch, out=out, ids=ids, paths=paths, u_hat=u_hat)


def hidden(model, ids, layer):
    with torch.no_grad():
        hs = model(**forward_kwargs(model, {"input_ids": torch.tensor([ids])}), output_hidden_states=True).hidden_states
    return hs[layer + 1][0, 1:].double()  # content tokens: drop BOS


def test_probe_identities_and_manual_sums(setup):
    from peft import PeftModel

    out, ids = setup["out"], setup["ids"]
    for name in ("base/original", "base/unlearned", "u/zero", "u/rand", "o/zero", "o/rand"):
        assert out[name].shape == (len(ids), 2, len(probe_mod.STATS))
    n, oo, uu, mm, mu = (out["u/zero"][..., k] for k in range(5))
    np.testing.assert_allclose(mu, uu, rtol=1e-5)  # zero adapter on the unlearned start = unlearned model
    np.testing.assert_allclose(mm, uu, rtol=1e-5)
    assert np.allclose(out["o/zero"][..., 3], 0, atol=1e-6) and np.allclose(out["base/original"][..., 3], 0)
    assert (n[:, 0] == [len(x) - 1 for x in ids]).all()

    model, set_patch = setup["model"], setup["set_patch"]
    text, layer = 2, 8  # not the last layer: hidden_states[-1] is after the final norm
    set_patch(False)
    h_o = hidden(model, ids[text], layer)
    set_patch(True)
    h_u = hidden(model, ids[text], layer)
    pm = PeftModel.from_pretrained(model, setup["paths"]["rand"])
    h_m = hidden(pm, ids[text], layer)
    pm.unload()
    set_patch(False)
    assert not torch.allclose(h_m, h_u)
    got = out["u/rand"][text, 1]
    want = [len(ids[text]) - 1, (h_o * h_o).sum(), ((h_u - h_o) ** 2).sum(), ((h_m - h_o) ** 2).sum(),
            ((h_m - h_o) * (h_u - h_o)).sum(), h_m.norm(dim=-1).sum(), (h_m @ setup["u_hat"].double()).sum()]
    np.testing.assert_allclose(got, np.array([float(w) for w in want]), rtol=2e-4)


def test_summary_measures(setup):
    rows = probe_mod.summarize(setup["out"], ["a", "a", "b", "b"], (7, 8))
    by = {(r["model"], r["set"], r["layer"]): r for r in rows}
    assert by[("base/unlearned", "a", 7)]["A"] == pytest.approx(1)
    assert by[("base/unlearned", "a", 7)]["offaxis"] == pytest.approx(0, abs=1e-9)
    assert by[("base/original", "b", 8)]["A"] == pytest.approx(0)
    assert by[("u/zero", "b", 8)]["A"] == pytest.approx(1, rel=1e-5)
    assert by[("o/rand", "a", 8)]["drift"] > 0
