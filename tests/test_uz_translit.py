import pytest

from xlu.data.uz_translit import latin_to_cyrillic

PAIRS = [
    ("O‘zbekiston", "Ўзбекистон"),
    ("O'zbekiston", "Ўзбекистон"),
    ("Oʻzbekiston", "Ўзбекистон"),  # U+02BB, the official modifier letter
    ("Toshkent", "Тошкент"),
    ("yo‘l", "йўл"),
    ("dunyo", "дунё"),
    ("yaxshi", "яхши"),
    ("yer", "ер"),
    ("eshik", "эшик"),
    ("ma'no", "маъно"),
    ("sun'iy", "сунъий"),
    ("mas'uliyat", "масъулият"),
    ("g‘alaba", "ғалаба"),
    ("choy", "чой"),
    ("shahar", "шаҳар"),
    ("SHAHAR", "ШАҲАР"),
    ("Is'hoq", "Исҳоқ"),
    ("o‘qituvchi", "ўқитувчи"),
    ("qishloq", "қишлоқ"),
    ("xalq", "халқ"),
    ("yuz", "юз"),
    ("poeziya", "поэзия"),
    ("dieta", "диета"),
    ("tsivilizatsiya", "цивилизация"),
    ("operatsiya", "операция"),
    ("revolyutsion", "революцион"),
    ("o‘tsa", "ўтса"),
    ("ming", "минг"),
    ("yong‘oq", "ёнғоқ"),
    ("qayerda", "қаерда"),
    ("bayram", "байрам"),
    ("mo''jiza", "мўъжиза"),
    ("Yangi yil", "Янги йил"),
    ("Bugun havo yaxshi.", "Бугун ҳаво яхши."),
    ("AQSh", "АҚШ"),
]


@pytest.mark.parametrize("latin,cyrillic", PAIRS)
def test_words(latin, cyrillic):
    assert latin_to_cyrillic(latin) == cyrillic


def test_non_letters_untouched():
    s = "2024-yil, 15 % — «test» (3.5)"
    out = latin_to_cyrillic(s)
    assert out.startswith("2024-йил, 15 % — «тест» (3.5)")


def test_quote_apostrophes_at_word_edges_are_kept():
    # an apostrophe used as a quotation mark (not between letters) must not become ъ
    assert latin_to_cyrillic("'kitob'") == "'китоб'"


def test_idempotent_on_cyrillic():
    s = "Ўзбекистон Республикаси"
    assert latin_to_cyrillic(s) == s
