from xlu.data.translate import quality_flags, reassemble, segment, split_sentences


def roundtrip(text):
    pieces = segment(text)
    return reassemble(pieces, [p.body for p in pieces])


def test_roundtrip_preserves_text():
    texts = [
        "One sentence.",
        "First sentence. Second one! Third? Yes.",
        "Line one.\n\n1. Item one.\n2. Item two. More text.\n- bullet\n",
        "Dr. Smith met J. K. Rowling in the U.S. They talked.",
        "  indented line\ntrailing newline\n",
        "",
    ]
    for t in texts:
        assert roundtrip(t) == t


def test_abbreviations_do_not_split():
    sents = [s for s, _ in split_sentences("Dr. Smith arrived. He sat down.")]
    assert sents == ["Dr. Smith arrived.", "He sat down."]


def test_list_markers_are_not_translated():
    pieces = segment("1. Buy bread.\n2. Call Anna.")
    assert [p.prefix for p in pieces] == ["1. ", "2. "]
    assert [p.body for p in pieces] == ["Buy bread.", "Call Anna."]


def test_quality_flags():
    assert "untranslated" in quality_flags("This is a long sentence.", "This is a long sentence.", "ru")
    assert "wrong_script" in quality_flags("This is a long sentence.", "Eto dlinnoe predlozhenie.", "ru")
    assert quality_flags("Hello there, friend.", "Привет, друг мой.", "ru") == []
