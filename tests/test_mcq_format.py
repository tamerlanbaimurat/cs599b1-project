from xlu.eval.mcq import MCQTask, encode_pair


class CharTokenizer:
    """Character-level stand-in tokenizer with a BOS id of 1."""

    def __call__(self, text):
        class Out:
            pass

        o = Out()
        o.input_ids = [1] + [ord(c) for c in text]
        return o


def test_prompt_matches_lm_eval_template():
    item = {"id": "x", "question": "  What is 2+2? ", "choices": ["3", "4", "5", "6"], "answer": 1}
    task = MCQTask(name="t", items=[item], description="The following are multiple choice questions (with answers) about math.\n\n")
    expected = (
        "The following are multiple choice questions (with answers) about math.\n\n"
        "What is 2+2?\nA. 3\nB. 4\nC. 5\nD. 6\nAnswer:"
    )
    assert task.prompt(item) == expected


def test_per_item_description_and_answer_prefix():
    item = {"id": "y", "question": "Q", "choices": ["a", "b", "c", "d"], "answer": 0}
    task = MCQTask(name="t", items=[item], per_item_description={"y": "D\n\n"}, answer_prefix="Ответ:")
    assert task.prompt(item) == "D\n\nQ\nA. a\nB. b\nC. c\nD. d\nОтвет:"


def test_encode_pair_moves_trailing_space():
    tok = CharTokenizer()
    ctx, cont = encode_pair(tok, "Answer: ", "A")
    assert ctx == [1] + [ord(c) for c in "Answer:"]
    assert cont == [ord(" "), ord("A")]
