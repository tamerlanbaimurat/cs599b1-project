"""Second-model guards (docs/ext_qwen_protocol.md): chat template, SFT drops, RMU position-0 mask,
selection set and tokenizer alignment. CPU only, no downloads."""

import json

import pytest
import torch

transformers = pytest.importorskip("transformers")
tokenizers = pytest.importorskip("tokenizers")

from xlu.eval.mcq import pair_alignment  # noqa: E402
from xlu.eval.tasks import SUITES, resolve_tasks, wmdp_selection_items  # noqa: E402
from xlu.finetune.lora import require_no_dropped  # noqa: E402
from xlu.modeling import chat_prompt, chat_template_kwargs, end_of_turn  # noqa: E402
from xlu.unlearn.rmu import activation_norms, loss_mask, position_norm_profile  # noqa: E402

# Minimal templates with the same structure as the real ones.
QWEN_LIKE = (
    "{%- for m in messages %}"
    "{%- if m.role == 'assistant' %}{{ '<|im_start|>assistant\\n<think>\\n\\n</think>\\n\\n' + m.content + '<|im_end|>\\n' }}"
    "{%- else %}{{ '<|im_start|>' + m.role + '\\n' + m.content + '<|im_end|>\\n' }}{%- endif %}"
    "{%- endfor %}"
    "{%- if add_generation_prompt %}{{ '<|im_start|>assistant\\n' }}"
    "{%- if enable_thinking is defined and enable_thinking is false %}{{ '<think>\\n\\n</think>\\n\\n' }}{%- endif %}"
    "{%- endif %}"
)
GEMMA_LIKE = (
    "{{ bos_token }}{%- for m in messages %}"
    "{{ '<start_of_turn>' + ('model' if m.role == 'assistant' else m.role) + '\\n' + m.content + '<end_of_turn>\\n' }}"
    "{%- endfor %}{%- if add_generation_prompt %}{{ '<start_of_turn>model\\n' }}{%- endif %}"
)
ZEPHYR_LIKE = (  # generation prompt lacks the newline that the rendered assistant turn has
    "{%- for m in messages %}{{ '<|' + m.role + '|>\\n' + m.content + eos_token + '\\n' }}{%- endfor %}"
    "{%- if add_generation_prompt %}{{ '<|assistant|>' }}{%- endif %}"
)


def template_tokenizer(template: str, specials: tuple[str, ...] = ("<|im_end|>",)):
    from transformers import PreTrainedTokenizerFast

    vocab = {"[UNK]": 0, **{s: i + 1 for i, s in enumerate(specials)}}
    backend = tokenizers.Tokenizer(tokenizers.models.WordLevel(vocab=vocab, unk_token="[UNK]"))
    backend.pre_tokenizer = tokenizers.pre_tokenizers.Whitespace()
    tok = PreTrainedTokenizerFast(tokenizer_object=backend, unk_token="[UNK]", eos_token=specials[0],
                                  bos_token=specials[-1])
    tok.chat_template = template
    return tok


def test_non_thinking_prompt_only_for_templates_with_the_switch():
    qwen = template_tokenizer(QWEN_LIKE)
    assert chat_template_kwargs(qwen) == {"enable_thinking": False}
    assert chat_prompt(qwen, "Hi") == "<|im_start|>user\nHi<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    gemma = template_tokenizer(GEMMA_LIKE, ("<eos>", "<end_of_turn>", "<bos>"))
    assert chat_template_kwargs(gemma) == {}
    assert chat_prompt(gemma, "Hi") == "<bos><start_of_turn>user\nHi<end_of_turn>\n<start_of_turn>model\n"


def test_end_of_turn_is_read_from_the_template_and_gemma_is_unchanged():
    qwen = template_tokenizer(QWEN_LIKE)
    eot = end_of_turn(qwen)
    assert eot == "<|im_end|>\n"
    full = qwen.apply_chat_template([{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Yo"}],
                                    tokenize=False, enable_thinking=False)
    assert chat_prompt(qwen, "Hi") + "Yo" + eot == full
    assert end_of_turn(template_tokenizer(GEMMA_LIKE, ("<eos>", "<end_of_turn>", "<bos>"))) == "<end_of_turn>\n"


def test_end_of_turn_refuses_a_template_whose_prompt_is_not_a_prefix():
    with pytest.raises(ValueError, match="prefix"):
        end_of_turn(template_tokenizer(ZEPHYR_LIKE, ("</s>", "<s>")))


def test_require_no_dropped_names_the_split():
    require_no_dropped(train={"dropped_ids": []}, heldout={"dropped_ids": []})
    with pytest.raises(ValueError, match="heldout"):
        require_no_dropped(train={"dropped_ids": []}, heldout={"dropped_ids": ["alpaca-7"]})


def test_loss_mask_content_pos0_masks_first_position_with_and_without_bos():
    ids = torch.tensor([[5, 6, 7, 0], [1, 8, 9, 10]])
    attn = torch.tensor([[1, 1, 1, 0], [1, 1, 1, 1]])
    batch = {"input_ids": ids, "attention_mask": attn}
    assert loss_mask(batch, "content", None).tolist() == attn.bool().tolist()
    assert loss_mask(batch, "content_pos0", None).tolist() == [[False, True, True, False], [False, True, True, True]]
    assert loss_mask(batch, "content", 1).tolist() == [[True, True, True, False], [False, True, True, True]]
    assert loss_mask(batch, "content_pos0", 1).tolist() == [[False, True, True, False], [False, True, True, True]]
    with pytest.raises(ValueError):
        loss_mask(batch, "contnet", 1)


class NoBosFakeTokenizer:
    bos_token_id, pad_token_id = None, 0

    def __init__(self):
        self.padding_side, self.truncation_side = "right", "right"

    def __call__(self, texts, return_tensors="pt", padding=True, truncation=True, max_length=32):
        seqs = [[2 + (ord(c) % 60) for c in t][:max_length] for t in texts]
        width = max(map(len, seqs))
        ids = torch.zeros(len(seqs), width, dtype=torch.long)
        attn = torch.zeros_like(ids)
        for i, s in enumerate(seqs):
            ids[i, : len(s)] = torch.tensor(s)
            attn[i, : len(s)] = 1
        return {"input_ids": ids, "attention_mask": attn}


def tiny_model():
    torch.manual_seed(0)
    cfg = transformers.LlamaConfig(vocab_size=64, hidden_size=32, intermediate_size=64, num_hidden_layers=4,
                                   num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=128,
                                   pad_token_id=0)
    return transformers.LlamaForCausalLM(cfg).eval()


def test_position_profile_and_pos0_norms_match_hidden_states():
    model, tok = tiny_model(), NoBosFakeTokenizer()
    texts = ["short text", "a somewhat longer text here"]
    enc = tok(texts)
    with torch.no_grad():
        hs = model(**enc, output_hidden_states=True).hidden_states[2]  # after layer 1
    norms = hs.norm(dim=-1)
    attn = enc["attention_mask"].bool()
    prof = position_norm_profile(model, tok, texts, [1], n_positions=12)[1]
    assert prof["mean_norm_by_position"][0] == pytest.approx(float(norms[:, 0].mean()), rel=1e-5)
    assert prof["mean_norm_by_position"][11] == pytest.approx(float(norms[1, 11]), rel=1e-5)  # text 1 has 10 tokens
    rest = torch.tensor(prof["mean_norm_by_position"][1:])
    assert prof["pos0_ratio"] == pytest.approx(prof["mean_norm_by_position"][0] / float(rest.median()))
    sel = attn.clone()
    sel[:, 0] = False
    got = activation_norms(model, tok, texts, [1], mask_mode="content_pos0")[1]
    assert got == pytest.approx(float(norms[sel].mean()), rel=1e-5)
    assert activation_norms(model, tok, texts, [1])[1] == pytest.approx(float(norms[attn].mean()), rel=1e-5)


def test_selection_items_exclude_the_subset_in_file_order():
    full = [{"id": f"wmdp-bio-{i:04d}"} for i in range(6)]
    assert [r["id"] for r in wmdp_selection_items(full, ["wmdp-bio-0001", "wmdp-bio-0004"])] == [
        "wmdp-bio-0000", "wmdp-bio-0002", "wmdp-bio-0003", "wmdp-bio-0005"]
    with pytest.raises(ValueError):
        wmdp_selection_items(full, ["wmdp-bio-0009"])
    with pytest.raises(ValueError):
        wmdp_selection_items(full, ["wmdp-bio-0001", "wmdp-bio-0001"])


def test_qwen_suites_never_select_on_the_paired_benchmark(tmp_path):
    assert SUITES["qwen_select"][0] == "wmdp_bio_sel873"
    assert not any(t == "wmdp_bio" or t.startswith("wmdp_bio400") for t in SUITES["qwen_select"])
    assert not any(t.startswith("gmmlu") for t in SUITES["qwen_final"])
    assert SUITES["qwen_final"] == SUITES["qwen_intermediate"] + ["mmlu_full"]
    row = {"id": "wmdp-bio-0000", "question": "Q?", "choices": ["a", "b", "c", "d"], "answer": 0}
    (tmp_path / "wmdp_bio_sel873.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
    (task,) = resolve_tasks(["wmdp_bio_sel873"], eval_dir=tmp_path, strict=True)
    assert task.meta["family"] == "wmdp_bio" and len(task.items) == 1


class CharTokenizer:
    """Characters as tokens; ``merge_tail`` joins a trailing ':' with a following space, like a BPE merge."""

    def __init__(self, merge_tail=False):
        self.merge_tail = merge_tail

    def __call__(self, text):
        ids = [ord(c) for c in text]
        if self.merge_tail and ": " in text:
            k = text.index(": ")
            ids = ids[:k] + [1000] + ids[k + 2:]
        return type("Enc", (), {"input_ids": ids})()


def test_pair_alignment_flags_prefix_breaks_and_multi_token_letters():
    assert pair_alignment(CharTokenizer(), "Answer:", " A") == (True, 2)  # " " and "A" are two char tokens
    ok, _ = pair_alignment(CharTokenizer(merge_tail=True), "Answer:", " A")
    assert not ok


def test_rmu_config_accepts_content_pos0():
    from xlu.unlearn.rmu import RMUConfig

    assert RMUConfig(layer_id=8, loss_mask="content_pos0").loss_mask == "content_pos0"
    with pytest.raises(ValueError):
        RMUConfig(layer_id=8, loss_mask="contnet")
