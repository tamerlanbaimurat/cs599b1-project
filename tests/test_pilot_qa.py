import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from translate_alpaca import summarize_qa  # noqa: E402

from xlu.eval.tasks import resolve_tasks  # noqa: E402
from check_env import probe_repo_access  # noqa: E402
from xlu.finetune import lora  # noqa: E402


def test_cyrillic_qa_counts_flags_once_per_row():
    source = [{"id": "a", "instruction": "Long English instruction", "input": "", "output": "Long English response"}]
    target = [{"id": "a", "instruction": "Long English instruction", "input": "", "output": "Long English response"}]
    qa = summarize_qa(source, target, "uz_cyrl")
    assert qa["n"] == 1
    assert qa["flag_counts"]["untranslated"] == 1
    assert qa["flag_counts"]["wrong_script"] == 1
    assert qa["flagged"][0]["id"] == "a"


def test_qa_rejects_unpaired_rows():
    with pytest.raises(ValueError, match="counts differ"):
        summarize_qa([{"id": "a"}], [], "uz_cyrl")
    with pytest.raises(ValueError, match="IDs differ"):
        summarize_qa([{"id": "a"}], [{"id": "b"}], "uz_cyrl")


def test_strict_suite_resolution_rejects_missing_data(tmp_path):
    with pytest.raises(FileNotFoundError, match="wmdp_bio400_en"):
        resolve_tasks(["smoke"], eval_dir=tmp_path, strict=True)


def test_repo_access_probes_payload_without_downloading(monkeypatch):
    import huggingface_hub
    from types import SimpleNamespace

    seen = []
    monkeypatch.setattr(huggingface_hub, "hf_hub_url", lambda repo, filename, repo_type: (repo, filename, repo_type))

    def metadata(url, token):
        seen.append((url, token))
        return SimpleNamespace(size=123)

    monkeypatch.setattr(huggingface_hub, "get_hf_file_metadata", metadata)
    api = SimpleNamespace(list_repo_files=lambda repo, repo_type: ["README.md", "data/train.parquet"])
    assert probe_repo_access(api, "org/gated", "dataset")["accessible"]
    assert seen == [(("org/gated", "data/train.parquet", "dataset"), True)]


def test_sft_reports_truncated_and_dropped_ids(monkeypatch):
    monkeypatch.setattr(lora, "user_text", lambda row: row["id"])
    monkeypatch.setattr(lora, "chat_prompt", lambda tokenizer, text: text)
    monkeypatch.setattr(lora, "end_of_turn", lambda tokenizer: "")

    class Tokenizer:
        def __call__(self, text, add_special_tokens=False):
            lengths = {"drop": 5, "clip": 2, "ok": 2, "response": 3, "short": 1}
            return type("Tokens", (), {"input_ids": list(range(lengths[text]))})()

    rows = [{"id": "drop", "output": "short"}, {"id": "clip", "output": "response"},
            {"id": "ok", "output": "short"}]
    examples, stats = lora.build_sft_examples(Tokenizer(), rows, max_len=4)
    assert [row["id"] for row in examples] == ["clip", "ok"]
    assert stats["truncated_ids"] == ["drop", "clip"]
    assert stats["dropped_ids"] == ["drop"]
