"""Remaining SCC checks (docs/ext_final_runs_protocol.md): adapter geometry, Qwen probe masking, representation
alignment metrics and the leakage lexicon. CPU only, tiny inputs."""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
from safetensors.torch import save_file

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/cluster/ext"))


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"scripts/cluster/ext/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


geo, qprobe, align, leak = load("adapter_geometry"), load("qwen_probe"), load("rep_align"), load("leakage_scan")


def factors(out_dim, in_dim, r, seed):
    g = torch.Generator().manual_seed(seed)
    return torch.randn(r, in_dim, generator=g, dtype=torch.float64), torch.randn(out_dim, r, generator=g, dtype=torch.float64)


# ---------------------------------------------------------------- geometry
def test_lora_algebra_matches_dense():
    A, B = factors(12, 9, 3, 0)
    Ay, By = factors(12, 9, 3, 1)
    s, sy = 2.0, 0.5
    W, Wy = s * B @ A, sy * By @ Ay
    D = torch.randn(12, 9, dtype=torch.float64)
    u = torch.rand(12, dtype=torch.float64)
    u = u / u.norm()
    assert geo.module_norm2(A, B, s) == pytest.approx(float((W * W).sum()))
    assert geo.pair_ip(A, B, s, Ay, By, sy) == pytest.approx(float((W * Wy).sum()))
    assert geo.dense_ip(A, B, s, D) == pytest.approx(float((W * D).sum()))
    ip, n2 = geo.u_write(A, B, s, u, u @ D)
    assert ip == pytest.approx(float((u @ W) @ (u @ D)))
    assert n2 == pytest.approx(float((u @ W) @ (u @ W)))
    assert torch.allclose(geo.singular_values(A, B, s), torch.linalg.svdvals(W)[:3])


def test_effective_rank():
    assert geo.effective_rank(torch.tensor([1.0, 1.0, 1.0, 1.0])) == pytest.approx(4.0)
    assert geo.effective_rank(torch.tensor([3.0, 0.0, 0.0])) == pytest.approx(1.0)
    assert 1.0 < geo.effective_rank(torch.tensor([2.0, 1.0])) < 2.0


def test_adapter_row_and_reversal_sign(tmp_path):
    torch.manual_seed(0)
    out_dim, in_dim, r, s = 8, 6, 2, 2.0
    D = {li: torch.randn(out_dim, in_dim) for li in (6, 7, 8)}
    u = torch.rand(out_dim)
    u = u / u.norm()
    uD = {li: u @ D[li] for li in D}
    # an adapter whose down_proj updates are exactly -D projected on a rank-2 subspace reverses part of the edit
    fac = {}
    for li in range(10):
        for proj in ("q_proj", "down_proj"):
            A, B = factors(out_dim, in_dim, r, 10 * li + len(proj))
            fac[(li, proj)] = (A.float(), B.float())
    for li in (6, 7, 8):
        U, S, Vh = torch.linalg.svd(-D[li])
        fac[(li, "down_proj")] = ((Vh[:r] * S[:r, None]).contiguous() / s, U[:, :r].contiguous())
    row = geo.adapter_row(fac, s, D, u, uD)
    rev = -sum(row[f"ipD_{li}"] for li in D) / sum(float((D[li] ** 2).sum()) for li in D)
    assert 0 < rev <= 1
    assert row["n_modules"] == 20 and row["effrank_d678"] == pytest.approx(geo.effective_rank(torch.linalg.svdvals(D[6])[:r]), rel=0.3)
    # round trip through a PEFT-style file
    tensors = {}
    for (li, proj), (A, B) in fac.items():
        part = "mlp" if proj == "down_proj" else "self_attn"
        tensors[f"base_model.model.model.layers.{li}.{part}.{proj}.lora_A.weight"] = A.contiguous()
        tensors[f"base_model.model.model.layers.{li}.{part}.{proj}.lora_B.weight"] = B.contiguous()
    save_file(tensors, str(tmp_path / "adapter_model.safetensors"))
    (tmp_path / "adapter_config.json").write_text(json.dumps({"r": r, "lora_alpha": 4}))
    loaded, scale = geo.lora_factors(tmp_path)
    assert scale == 2.0 and loaded.keys() == fac.keys()
    ip_all, ip_d, by_layer = geo.pair_row(loaded, scale, fac, s, 10)
    assert ip_all == pytest.approx(row["norm2_all"], rel=1e-5)
    assert ip_d == pytest.approx(row["norm2_d678"], rel=1e-5)
    assert by_layer.sum() == pytest.approx(ip_all)


def test_plans_cover_the_protocol():
    gemma = geo.plan("gemma", Path("ft"))
    qwen = geo.plan("qwen", Path("ft"))
    assert sum(len(m) for *_, m in gemma) == 160 and sum(len(m) for *_, m in qwen) == 80
    assert sum(len(a) for _, a in qprobe.qwen_plan(Path("ft"))) == 70


# ---------------------------------------------------------------- Qwen probe masking
def test_qwen_batches_drop_position_zero_and_padding():
    ids = [[5, 6, 7], [8, 9], [3, 4, 5, 6]]
    batches = qprobe.make_batches(ids, 0, torch.device("cpu"))
    seen = 0
    for b in batches:
        for row, k in enumerate(b["text_idx"].tolist()):
            mask = b["content_mask"][row].tolist()
            assert mask[0] is False
            assert sum(mask) == len(ids[k]) - 1
            seen += 1
    assert seen == 3


# ---------------------------------------------------------------- alignment metrics
def test_cka_and_retrieval():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(50, 8))
    Q, _ = np.linalg.qr(rng.normal(size=(8, 8)))
    assert align.linear_cka(X, X) == pytest.approx(1.0)
    assert align.linear_cka(X, 3 * X @ Q + 1) == pytest.approx(1.0)
    assert align.linear_cka(X, rng.normal(size=(50, 8))) < 0.5
    assert align.retrieval_at1(X, 2 * X + 0.01 * rng.normal(size=(50, 8)) + 5) == (1.0, 1.0)  # same space, shifted
    assert align.retrieval_at1(X, rng.normal(size=(50, 8)))[0] < 0.2


# ---------------------------------------------------------------- leakage lexicon
def test_leakage_lexicon():
    bio = [{"question": "Which plasmid vector carries the toxin gene?", "choices": ["plasmid", "vector", "none", "both"]}] * 12
    bg = [{"question": "Which vector space is used here?", "choices": ["none", "both", "vector", "space"]}] * 40
    lex = leak.build_lexicon(bio, bg)
    assert "plasmid" in lex and "toxin" in lex
    assert "vector" not in lex and "none" not in lex and "which" not in lex
    assert leak.words("Plasmid-based DNA") == {"plasmid", "based"}


def test_pooled_matches_direct_hidden_states():
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.manual_seed(5)
    cfg = LlamaConfig(vocab_size=64, hidden_size=32, intermediate_size=48, num_hidden_layers=6,
                      num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=64,
                      use_cache=False, bos_token_id=1, eos_token_id=2, pad_token_id=0, attn_implementation="eager")
    model = LlamaForCausalLM(cfg).eval()

    class Tok:
        pad_token_id = 0

        def __call__(self, text, truncation=True, max_length=256):
            return type("Enc", (), {"input_ids": [1] + [3 + ord(c) % 50 for c in text][: max_length - 1]})()

    texts = ["abcdef", "xyz", "hello there"]
    out = align.pooled(model, model.model.layers, Tok(), texts, (1, 3), torch.device("cpu"), 256)
    for i, t in enumerate(texts):
        ids = torch.tensor([Tok()(t).input_ids])
        with torch.no_grad():
            hs = model(input_ids=ids, output_hidden_states=True).hidden_states
        for li in (1, 3):
            np.testing.assert_allclose(out[li][i], hs[li + 1][0, 1:].mean(0).numpy(), rtol=1e-4, atol=1e-5)


def test_original_down_proj_lookup(tmp_path):
    w = {f"language_model.model.layers.{i}.mlp.down_proj.weight": torch.full((2, 3), float(i)) for i in range(10)}
    w["vision_tower.encoder.layers.7.mlp.down_proj.weight"] = torch.zeros(2, 3)
    save_file(w, str(tmp_path / "model-00001-of-00001.safetensors"))
    found = geo.original_down_proj(tmp_path)
    assert sorted(found) == [6, 7, 8] and all(float(found[i][0, 0]) == i for i in found)
