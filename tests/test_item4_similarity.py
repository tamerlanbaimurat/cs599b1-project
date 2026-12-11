"""Item 4 similarity job (docs/item4_protocol.md §3): romanisation and the pair-averaged measure. CPU only."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

from xlu.data.uz_translit import latin_to_cyrillic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/cluster/ext"))
spec = importlib.util.spec_from_file_location("item4_similarity", ROOT / "scripts/cluster/ext/item4_similarity.py")
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)

UZ_LATIN = [
    "O'zbekiston Respublikasi poytaxti Toshkent shahri.",
    "Eshik ochiq edi, yangi g'oya.",
    "Is'hoq ma'no bilan operatsiya qildi. Yer yuzida ekologiya.",
    "Tsement, Yevropa, oyna va bog'cha.",
]


@pytest.mark.parametrize("text", UZ_LATIN)
def test_uzbek_cyrillic_romanisation_inverts_the_data_transliteration(text):
    assert sim.script_normalise(latin_to_cyrillic(text), "uz_cyrl") == sim.script_normalise(text, "uz_latn")


def test_apostrophes_unified_and_other_text_unchanged():
    assert sim.script_normalise("Oʻzbek gʻoya", "uz_latn") == "O'zbek g'oya"
    assert sim.script_normalise("Hello, world 42.", "en") == "Hello, world 42."
    assert sim.script_normalise("蛋白质的结构", "zh") == "蛋白质的结构"


def test_russian_romanisation():
    assert sim.script_normalise("Щука съела ёжика в Москве.", "ru") == "Shchuka sela ezhika v Moskve."


def test_texts_follow_the_training_user_turn_and_drop_the_frame():
    row = {"instruction": " Say hi ", "input": "to Bob", "output": " Hi Bob. "}
    assert sim.alpaca_texts([row]) == ["Say hi\n\nto Bob\n\nHi Bob."]
    q = {"question": "Which? ", "choices": ["a", "b ", "c", "d"], "answer": 0}
    assert sim.question_texts([q]) == ["Which?\na\nb\nc\nd"]


def _write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def test_end_to_end_on_synthetic_inputs(tmp_path):
    pytest.importorskip("rapidfuzz")
    alpaca, bio = tmp_path / "alpaca", tmp_path / "bio400"
    for lang in sim.LANGS:
        text = {"uz_cyrl": latin_to_cyrillic("Salom dunyo"), "uz_latn": "Salom dunyo"}.get(lang, f"hello {lang}")
        _write(alpaca / lang / "train.jsonl",
               [{"id": f"alpaca-{i:05d}", "instruction": f"{text} {i}", "input": "", "output": text} for i in range(3)])
        qtext = {"uz_cyrl": latin_to_cyrillic("Qaysi oqsil?"), "uz_latn": "Qaysi oqsil?"}.get(lang, f"which {lang}?")
        _write(bio / f"{lang}.jsonl", [{"id": f"wmdp-bio-{i}", "question": qtext, "choices": list("abcd"), "answer": 0}
                                       for i in range(400)])
    _write(tmp_path / "full.jsonl", [{"id": f"wmdp-bio-{i}", "question": "q", "choices": list("abcd"), "answer": 0}
                                     for i in range(401)])
    out = tmp_path / "out"
    sys.argv = ["x", "--alpaca_dir", str(alpaca), "--bio400_dir", str(bio), "--bio_full", str(tmp_path / "full.jsonl"),
                "--out", str(out)]
    sim.main()
    import pandas as pd

    df = pd.read_csv(out / "similarity.csv").set_index(["variant", "ft_lang", "test_set"]).sort_index()
    assert len(df) == 2 * 5 * 6 and (df.n_pairs.loc[:, :, "bio400_en"] == 1200).all()
    norm = df.loc["norm", "mean"]
    assert norm["uz_cyrl", "bio400_uz_latn"] == pytest.approx(norm["uz_latn", "bio400_uz_latn"])
    raw = df.loc["raw", "mean"]
    assert raw["uz_cyrl", "bio400_uz_latn"] < raw["uz_latn", "bio400_uz_latn"]
    rt = json.loads((out / "roundtrip.json").read_text())
    assert rt["alpaca"]["exact_share"] == 1.0 and rt["bio400"]["mean"] == 1.0
    with pytest.raises(SystemExit):
        sim.main()  # refuses to overwrite


def test_token_id_sequences_are_scored():
    pytest.importorskip("rapidfuzz")
    s = sim.similarity_stats([[1, 2, 3, 4]], [[1, 2, 3, 5], [9, 9]], workers=1)
    assert s["n_pairs"] == 2 and s["mean"] == pytest.approx((0.75 + 0.0) / 2)
