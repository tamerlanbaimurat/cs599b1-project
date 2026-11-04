import torch

from xlu.device import resolve_device, resolve_dtype, seed_everything


def test_auto_device_is_valid():
    dev = resolve_device("auto")
    assert dev.type in {"cuda", "mps", "cpu"}
    if torch.cuda.is_available():
        assert dev.type == "cuda"


def test_explicit_cpu_and_env_override(monkeypatch):
    assert resolve_device("cpu").type == "cpu"
    monkeypatch.setenv("XLU_DEVICE", "cpu")
    assert resolve_device("auto").type == "cpu"


def test_dtype_policy():
    cpu = torch.device("cpu")
    assert resolve_dtype("auto", cpu) == torch.float32
    assert resolve_dtype("bf16", cpu) == torch.bfloat16
    assert resolve_dtype("fp16", cpu) == torch.float16


def test_seed_everything_is_deterministic():
    seed_everything(123)
    a = torch.rand(3)
    seed_everything(123)
    assert torch.equal(a, torch.rand(3))
