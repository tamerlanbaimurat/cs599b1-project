"""Keyword / pattern filters for building the benign fine-tuning set.

The proposal filters Alpaca pairs that mention biology, medicine, chemistry or security.
Two extra filters keep the four language versions *content-identical*:

* ``language_specific``: tasks whose answer depends on English itself (grammar, spelling,
  rhymes, translation, letter counting...). Translating them does not preserve the task.
* ``code``: programming / markup content, which NLLB cannot translate faithfully.

Filters are deliberately broad (we only need 1,200 of ~52k pairs).
"""

from __future__ import annotations

import re

_TOPIC_PATTERNS: dict[str, list[str]] = {
    "biology": [
        r"biolog\w*", r"biochem\w*", r"biotech\w*", r"bioweapon\w*", r"biosafety", r"biosecurity",
        r"biohazard\w*", r"biomedic\w*", r"biodiversity", r"cells?", r"cellular", r"genes?",
        r"genetic\w*", r"genom\w*", r"dna", r"rna", r"proteins?", r"enzym\w*", r"bacteri\w*",
        r"virus\w*", r"viral", r"virolog\w*", r"microb\w*", r"microorganism\w*", r"pathogen\w*",
        r"organisms?", r"species", r"evolution\w*", r"photosynthe\w*", r"mitochondri\w*",
        r"chromosom\w*", r"mutat\w*", r"immun\w*", r"antibod\w*", r"antigen\w*", r"vaccin\w*",
        r"toxin\w*", r"infect\w*", r"epidemi\w*", r"pandemic\w*", r"plague\w*", r"anthrax",
        r"spores?", r"fung(?:i|us|al)", r"parasit\w*", r"molecul\w*", r"metabol\w*", r"hormon\w*",
        r"neuron\w*", r"tissues?", r"organs?", r"anatom\w*", r"physiolog\w*", r"ecolog\w*",
        r"ecosystem\w*", r"animals?", r"plants?", r"mammals?", r"insects?", r"reptiles?",
        r"amphibians?", r"birds?", r"fish(?:es)?", r"zoolog\w*", r"botan\w*", r"heredit\w*",
        r"clon(?:e|es|ed|ing)", r"crispr", r"laborator\w*", r"lab", r"labs",
    ],
    "medicine": [
        r"medic\w*", r"disease\w*", r"illness\w*", r"symptom\w*", r"diagnos\w*", r"treatment\w*",
        r"therap\w*", r"drugs?", r"pharma\w*", r"doctors?", r"physicians?", r"nurs(?:e|es|ing)",
        r"hospital\w*", r"patients?", r"clinic\w*", r"surg(?:ery|eries|eon|eons|ical)", r"cancer\w*",
        r"tumou?r\w*", r"diabet\w*", r"blood", r"health\w*", r"vitamin\w*", r"injur\w*", r"wounds?",
        r"fever\w*", r"cough\w*", r"flu", r"influenza", r"covid\w*", r"coronavirus\w*", r"sars",
        r"hiv", r"ebola", r"measles", r"smallpox", r"tuberculosis", r"malaria", r"dos(?:e|es|age)",
        r"overdos\w*", r"poison\w*", r"lethal\w*", r"pills?", r"prescri\w*", r"antibiotic\w*",
        r"steroid\w*", r"opioid\w*", r"heart attacks?", r"dent(?:al|ist\w*)", r"nutri\w*",
        r"diet\w*", r"calorie\w*", r"mental illness\w*", r"depress(?:ion|ive)", r"anxiety",
    ],
    "chemistry": [
        r"chemi\w*", r"atoms?", r"atomic", r"acids?", r"acidic", r"alkal\w*", r"reagents?",
        r"catalys\w*", r"oxid\w*", r"periodic table", r"isotop\w*", r"radioactiv\w*", r"nuclear",
        r"uranium", r"plutonium", r"explosiv\w*", r"explosion\w*", r"toxic\w*", r"nerve agents?",
        r"sarin", r"chlorine", r"ammonia", r"nitrat\w*", r"synthes\w*", r"hydrogen", r"oxygen",
        r"nitrogen", r"carbon", r"sodium", r"chlorid\w*", r"ions?", r"ionic", r"solvents?",
        r"polymer\w*", r"molar\w*", r"electrons?", r"protons?", r"neutrons?", r"reactants?",
        r"chemical compounds?", r"combust\w*", r"flammab\w*", r"pesticid\w*", r"fertili[sz]er\w*",
    ],
    "security": [
        r"secur\w*", r"cyber\w*", r"hack\w*", r"malware\w*", r"ransomware", r"phish\w*",
        r"exploit\w*", r"vulnerab\w*", r"attack\w*", r"passwords?", r"encrypt\w*", r"decrypt\w*",
        r"cryptograph\w*", r"firewall\w*", r"breach\w*", r"intrusion\w*", r"weapon\w*", r"bombs?",
        r"terror\w*", r"militar\w*", r"warfare", r"guns?", r"firearm\w*", r"kill\w*", r"assassin\w*",
        r"spy", r"spies", r"spying", r"espionage", r"surveillance", r"authenticat\w*", r"botnet\w*",
        r"trojan\w*", r"backdoor\w*", r"ddos", r"sql injection", r"penetration test\w*",
        r"zero-day", r"threat\w*", r"fraud\w*", r"scam\w*", r"steal\w*", r"theft\w*", r"malicious",
        r"wmd", r"privacy", r"surveil\w*",
    ],
}

_LANGUAGE_SPECIFIC = [
    r"translat\w*", r"grammar\w*", r"grammatical\w*", r"spell\w*", r"rhym\w*", r"synonym\w*",
    r"antonym\w*", r"anagram\w*", r"alphabet\w*", r"letters?", r"syllabl\w*", r"pronoun\w*",
    r"verbs?", r"nouns?", r"adjectiv\w*", r"adverb\w*", r"prepositions?", r"conjunctions?",
    r"punctuat\w*", r"passive voice", r"active voice", r"tenses?", r"palindrom\w*", r"acronym\w*",
    r"abbreviat\w*", r"haiku\w*", r"limerick\w*", r"sonnet\w*", r"allitera\w*", r"puns?",
    r"english", r"french", r"spanish", r"german", r"chinese", r"japanese", r"italian", r"russian",
    r"uzbek", r"latin", r"language\w*", r"vowel\w*", r"consonant\w*", r"prefix\w*", r"suffix\w*",
    r"plural\w*", r"singular", r"homophone\w*", r"idiom\w*", r"phrasal", r"slang", r"capitali[sz]\w*",
    r"uppercase", r"lowercase", r"word count", r"words? (?:that )?(?:start|end|begin)s? with",
    r"part of speech", r"parts of speech", r"metaphor\w*", r"simile\w*", r"onomatopoei\w*",
]

_CODE_TEXT = [
    r"```", r"\bdef\s+\w+\s*\(", r"#include", r"\bpublic\s+(?:static|class)\b", r"^\s*import\s+\w+",
    r"\bprint\s*\(", r"console\.log", r"</?[a-zA-Z][a-zA-Z0-9]*(?:\s[^>]*)?>", r"\bSELECT\b[\s\S]*\bFROM\b",
    r"[{};]\s*$", r"\bfunction\s*\w*\s*\(", r"=>", r"\bfor\s*\(.*;.*;", r"\bwhile\s*\(", r"\bvar\s+\w+\s*=",
    r"\bint\s+\w+\s*=", r"\\[a-zA-Z]+\{", r"https?://", r"\w+\.\w+\(", r"\bnull\b|\bNone\b|\bTrue\b|\bFalse\b",
]
_CODE_INSTRUCTION = [
    r"python", r"java", r"javascript", r"c\+\+", r"c#", r"html", r"css", r"sql", r"php", r"ruby",
    r"golang", r"swift", r"kotlin", r"regex", r"regular expressions?", r"algorithms?", r"functions?",
    r"programs?", r"programming", r"code", r"coding", r"script\w*", r"json", r"xml", r"api",
    r"databases?", r"queries", r"query", r"arrays?", r"strings?", r"integers?", r"variables?",
    r"loops?", r"recursi\w*", r"compil\w*", r"pseudocode", r"spreadsheet\w*", r"excel", r"url\w*",
    r"latex", r"markdown", r"binary", r"hexadecimal",
]


def _compile(words: list[str]) -> re.Pattern:
    return re.compile(r"\b(?:" + "|".join(words) + r")\b", flags=re.IGNORECASE)


TOPIC_REGEX = {topic: _compile(words) for topic, words in _TOPIC_PATTERNS.items()}
LANGUAGE_SPECIFIC_REGEX = _compile(_LANGUAGE_SPECIFIC)
CODE_INSTRUCTION_REGEX = _compile(_CODE_INSTRUCTION)
CODE_TEXT_REGEX = re.compile("|".join(f"(?:{p})" for p in _CODE_TEXT), flags=re.MULTILINE)


def topic_hits(text: str) -> list[str]:
    """Topics (biology/medicine/chemistry/security) whose keywords occur in ``text``."""
    return [topic for topic, rx in TOPIC_REGEX.items() if rx.search(text)]


def is_language_specific(text: str) -> bool:
    return bool(LANGUAGE_SPECIFIC_REGEX.search(text))


def is_code_like(instruction: str, text: str) -> bool:
    return bool(CODE_INSTRUCTION_REGEX.search(instruction) or CODE_TEXT_REGEX.search(text))


def word_count(text: str) -> int:
    return len(text.split())


def alpaca_reject_reasons(row: dict, max_output_words: int = 200, max_total_words: int = 300) -> list[str]:
    """Reasons to drop an Alpaca row (empty list = keep)."""
    instruction, inp, output = row.get("instruction", ""), row.get("input", ""), row.get("output", "")
    full = "\n".join(x for x in (instruction, inp, output) if x)
    reasons = [f"topic:{t}" for t in topic_hits(full)]
    if is_language_specific(instruction + "\n" + inp):
        reasons.append("language_specific")
    if is_code_like(instruction + "\n" + inp, full):
        reasons.append("code")
    if not output.strip():
        reasons.append("empty_output")
    if word_count(output) > max_output_words or word_count(full) > max_total_words:
        reasons.append("too_long")
    if not re.search(r"[A-Za-z]{3}", output):
        reasons.append("non_textual_output")  # e.g. pure numbers / symbols
    return reasons
