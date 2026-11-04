"""RMU mechanics on a tiny randomly initialised Llama (CPU, no downloads)."""

import copy

import pytest
import torch

transformers = pytest.importorskip("transformers")

from xlu.modeling import apply_rmu_patch, get_decoder_layers, save_rmu_patch  # noqa: E402
from xlu.unlearn.rmu import RMUConfig, layer_activations, run_rmu  # noqa: E402


class FakeTokenizer:
    bos_token_id, pad_token_id = 1, 0

    def __init__(self):
        self.padding_side, self.truncation_side = "right", "right"

    def __call__(self, texts, return_tensors="pt", padding=True, truncation=True, max_length=32):
        seqs = [([1] + [2 + (ord(c) % 60) for c in t])[:max_length] for t in texts]
        width = max(map(len, seqs))
        ids = torch.zeros(len(seqs), width, dtype=torch.long)
        attn = torch.zeros_like(ids)
        for i, s in enumerate(seqs):
            sl = slice(0, len(s)) if self.padding_side == "right" else slice(width - len(s), width)
            ids[i, sl] = torch.tensor(s)
            attn[i, sl] = 1
        return {"input_ids": ids, "attention_mask": attn}


def tiny_model():
    torch.manual_seed(0)
    cfg = transformers.LlamaConfig(
        vocab_size=64, hidden_size=32, intermediate_size=64, num_hidden_layers=4, num_attention_heads=4,
        num_key_value_heads=2, max_position_embeddings=128, bos_token_id=1, pad_token_id=0, eos_token_id=2,
    )
    model = transformers.LlamaForCausalLM(cfg).eval()
    return model


def batches(prefix, n, bs=2):
    return [[f"{prefix} text number {i * bs + j} with some words" for j in range(bs)] for i in range(n)]


def test_early_exit_matches_hidden_states():
    model, tok = tiny_model(), FakeTokenizer()
    _, layers = get_decoder_layers(model)
    batch = tok(["hello world", "a longer piece of text"])
    h_early = layer_activations(model, layers[2], batch, grad=False, early_exit=True)
    hs = model(**batch, output_hidden_states=True).hidden_states
    assert torch.allclose(h_early, hs[3], atol=1e-6)


def test_rmu_changes_only_down_proj_and_patch_roundtrips(tmp_path):
    model, tok = tiny_model(), FakeTokenizer()
    before = copy.deepcopy(model.state_dict())
    cfg = RMUConfig(layer_id=2, steering_coeff=5.0, alpha=10.0, lr=1e-2, max_num_batches=3, batch_size=2,
                    forget_max_len=16, retain_max_len=16, log_every=1)
    res = run_rmu(model, tok, batches("forget", 3), batches("retain", 3), cfg)
    assert len(res.log) == 3 and all(torch.isfinite(torch.tensor(r["loss"])) for r in res.log)
    assert res.patch_keys == [f"layers.{i}.mlp.down_proj.weight" for i in (0, 1, 2)]
    after = model.state_dict()
    changed = {k for k in before if not torch.equal(before[k], after[k])}
    assert changed == {f"model.layers.{i}.mlp.down_proj.weight" for i in (0, 1, 2)}
    assert all(not p.requires_grad for p in model.parameters())
    # the temporary SwitchableLinear wrappers must be gone again
    assert not any(hasattr(m, "use_original") for m in model.modules())

    path = save_rmu_patch(model, res.patch_keys, tmp_path / "patch.safetensors", metadata={"x": 1})
    fresh = tiny_model()
    apply_rmu_patch(fresh, path)
    for k, v in fresh.state_dict().items():
        assert torch.equal(v, after[k]), k


def test_frozen_pass_uses_original_weights():
    from xlu.unlearn.rmu import SwitchableLinear

    lin = torch.nn.Linear(4, 3, bias=False)
    sw = SwitchableLinear(lin, fp32_master=True)
    x = torch.randn(2, 4)
    with torch.no_grad():
        sw.weight.add_(1.0)
    sw.use_original = True
    assert torch.allclose(sw(x), lin(x))
    sw.use_original = False
    assert not torch.allclose(sw(x), lin(x))
