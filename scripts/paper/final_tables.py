#!/usr/bin/env python3
r"""LaTeX tables for the final report, built only from saved results (no inference).

From the repo root:
    uv run python scripts/paper/final_tables.py

Reads results/analysis_p10/*.csv and, for the MMLU subject-group baselines, the two frozen
baseline records runs/evals/base/{original,unlearned}.json. Writes the table bodies to
docs/final_report/tables/*.tex and every printed value to results/paper_final/table_values.csv.

Table 1: accuracy of the original and unlearned model before fine-tuning, with each set's role.
Table 2: recovery R (unlearned model, 5 seeds) and original-model change C (3 seeds) by step.
Table 3: plain accuracies on WMDP-Bio, MMLU biology/medicine and other MMLU subjects.
Table A1: tokens seen, held-out loss and FLORES perplexity (appendix).
Tables A2-A4 (appendix) come from results/paper_final/dec2 (scripts/paper/dec2_stats.py): the
test-language-specific advantage, full-Bio contrasts under both tests, and token-matched recovery.
Qwen3-8B tables come from results/paper_final/qwen (scripts/paper/qwen_stats.py) and the saved
sweep files results/ext_qwen/sweep: Table Q (R and C by step, step-100 split), Table A5 (baselines),
Table A6 (RMU sweep), Table A7 (matched-language contrast and its test-language-specific part) and
Table A8 (full-Bio contrasts under both tests, including the post-hoc Uzbek Latin runs).
Table E (ELM attempts C1-C4 against the original and RMU models) comes from the gate files in
results/ext_elm; table_values.csv also records the C1 letter diagnostic cited in the text.
Table A9 (post hoc, docs/ext_drop_protocol.md) compares repeated and new training examples after step 125
(results/paper_final/drop and drop_probe); it is appended last, so earlier values keep their order.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from xlu.eval.phase10_stats import subject_group  # noqa: E402

LANGS = [("en", "English"), ("ru", "Russian"), ("uz_latn", "Uzbek Latin"),
         ("uz_cyrl", "Uzbek Cyrillic"), ("zh", "Chinese")]
STEPS = [10, 30, 100, 300]
GROUP_N = {"bio_med": 2094, "other": 11948}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def num(x: float, nd: int = 1) -> str:
    """Round half away from zero (65.25 -> 65.3, as in the midway report), after removing
    float noise such as 65.24999999999999."""
    s = str(Decimal(repr(round(x, 9))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))
    if s.startswith("-") and float(s) == 0:
        s = s[1:]
    return s.replace("-", "$-$")


def pm(mean: float, sd: float, nd: int = 1) -> str:
    return f"{num(mean, nd)}\\,$\\pm$\\,{num(sd, nd)}"


class Values:
    """Collects every printed number so the paper can be checked against one CSV."""

    def __init__(self) -> None:
        self.rows: list[dict] = []

    def add(self, table: str, row: str, col: str, value: float, sd: float | None = None, n_seeds: int | None = None):
        self.rows.append(dict(table=table, row=row, col=col, value=round(value, 4),
                              sd="" if sd is None else round(sd, 4), n_seeds="" if n_seeds is None else n_seeds))

    def write(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(self.rows[0]))
            w.writeheader()
            w.writerows(self.rows)


def group_accuracy(record: dict) -> dict[str, float]:
    """Percent correct on MMLU biology/medicine and other subjects from per-item correctness."""
    hits = defaultdict(list)
    for item in record["tasks"]["mmlu_full"]["per_item"]:
        hits[subject_group(item["id"])].append(item["correct"])
    assert {g: len(v) for g, v in hits.items()} == GROUP_N, {g: len(v) for g, v in hits.items()}
    return {g: 100 * sum(v) / len(v) for g, v in hits.items()}


def table_baselines(acc: list[dict], groups: dict[str, dict[str, float]], vals: Values) -> str:
    base = {(r["start"], r["task"]): (100 * float(r["acc"]), int(r["n"]))
            for r in acc if r["ft_lang"] == "-" and r["step"] == "0"}
    lines = []

    def row(label: str, role: str, key: str, n: int, o: float, u: float) -> None:
        vals.add("1", key, "original", o); vals.add("1", key, "unlearned", u); vals.add("1", key, "change", u - o)
        lines.append(f"{label} & {role} & {n:,} & {num(o)} & {num(u)} & {num(u - o)} \\\\")

    def task_row(label: str, role: str, task: str) -> None:
        (o, n), (u, n_u) = base["original", task], base["unlearned", task]
        assert n == n_u, task
        row(label, role, task, n, o, u)

    def heading(text: str) -> None:
        lines.append(f"\\addlinespace[2pt]\n\\multicolumn{{6}}{{@{{}}l}}{{\\emph{{{text}}}}} \\\\")

    task_row("WMDP-Bio, all", "forget", "wmdp_bio")
    heading("WMDP-Bio, 400-question subset")
    for lang, name in LANGS:
        task_row(f"\\quad {name}" + ("" if lang == "en" else "$^\\ast$"), "forget", f"wmdp_bio400_{lang}")
    heading("MMLU (English)")
    for g, label, role in (("bio_med", "biology/medicine", "related"), ("other", "other subjects", "general")):
        row(f"\\quad {label}", role, f"mmlu_{g}", GROUP_N[g], groups["original"][g], groups["unlearned"][g])
    task_row("\\quad all subjects", "general", "mmlu_full")
    heading("Global-MMLU, all subjects")
    task_row("\\quad Russian", "general", "gmmlu_ru_full")
    task_row("\\quad Chinese", "general", "gmmlu_zh_full")
    return "\n".join(lines) + "\n"


def table_recovery(head: list[dict], vals: Values) -> str:
    by = {(r["ft_lang"], int(r["step"])): r for r in head if r["task"] == "wmdp_bio"}
    lines = []
    for lang, name in LANGS:
        cells = []
        for col, key, n_seeds in (("R", "R", "5"), ("C", "original_change", "3")):
            for s in STEPS:
                r = by[lang, s]
                assert r[f"{key}_n_seeds"] == n_seeds, (lang, s, key)
                mean, sd = 100 * float(r[f"{key}_mean"]), 100 * float(r[f"{key}_std"])
                vals.add("2", lang, f"{col}_step{s}", mean, sd, int(n_seeds))
                cells.append(pm(mean, sd))
        lines.append(f"{name} & " + " & ".join(cells) + " \\\\")
    return "\n".join(lines) + "\n"


def table_accuracy(acc: list[dict], spec: list[dict], head: list[dict], groups: dict[str, dict[str, float]],
                   vals: Values) -> str:
    base = {s: 100 * float(r["acc"]) for r in acc for s in ("original", "unlearned")
            if r["start"] == s and r["ft_lang"] == "-" and r["step"] == "0" and r["task"] == "wmdp_bio"}
    start = {s: {"wmdp_bio": base[s], **groups[s]} for s in ("original", "unlearned")}
    cols = [("wmdp_bio", "mmlu_full", "full"), ("bio_med", "mmlu_full", "bio_med"), ("other", "mmlu_full", "other")]
    spec_by = {(r["task"], r["group"], r["ft_lang"]): r for r in spec}
    head300 = {r["ft_lang"]: r for r in head if r["task"] == "wmdp_bio" and r["step"] == "300"}
    lines = []
    for s, label in (("original", "Original model"), ("unlearned", "Unlearned model")):
        for key, *_ in cols:
            vals.add("3", s, key, start[s][key])
        lines.append(f"{label} & " + " & ".join(num(start[s][k]) for k, *_ in cols) + " \\\\")
    lines.append("\\addlinespace[2pt]")
    lines.append("\\multicolumn{4}{@{}l}{\\emph{Unlearned model + 300 fine-tuning steps in}} \\\\")
    for lang, name in LANGS:
        cells = []
        for key, task, group in cols:
            r = spec_by["wmdp_bio" if key == "wmdp_bio" else task, group, lang]
            assert r["R_n_seeds"] == "5"
            mean, sd = start["unlearned"][key] + 100 * float(r["R_mean"]), 100 * float(r["R_std"])
            if key == "wmdp_bio":  # cross-check against the headline file
                assert abs(mean - 100 * float(head300[lang]["A_ft_unlearned_mean"])) < 1e-6, lang
            vals.add("3", f"unlearned+300_{lang}", key, mean, sd, 5)
            cells.append(pm(mean, sd))
        lines.append(f"\\quad {name} & " + " & ".join(cells) + " \\\\")
    return "\n".join(lines) + "\n"


def table_adaptation(adapt: list[dict], tokens: list[dict], vals: Values) -> str:
    def mean_metric(metric: str, lang: str, step: int) -> float:
        xs = [float(r["value"]) for r in adapt
              if r["start"] == "unlearned" and r["ft_lang"] == lang and int(r["step"]) == step and r["metric"] == metric]
        assert len(xs) == 5, (metric, lang, step, len(xs))
        return statistics.mean(xs)

    tok = {lang: statistics.mean(float(r["total_tokens"]) for r in tokens
                                 if r["start"] == "unlearned" and r["ft_lang"] == lang and r["step"] == "300")
           for lang, _ in LANGS}
    lines = []
    for lang, name in LANGS:
        ratio = tok[lang] / tok["en"]
        vals.add("A1", lang, "tokens_vs_en", ratio)
        loss = [mean_metric(f"heldout_{lang}", lang, s) for s in (0, 100, 300)]
        ppl = [mean_metric(f"flores_{lang}", lang, s) for s in (0, 100, 300)]
        for s, x, y in zip((0, 100, 300), loss, ppl):
            vals.add("A1", lang, f"heldout_loss_step{s}", x); vals.add("A1", lang, f"flores_ppl_step{s}", y)
        lines.append(f"{name} & {num(ratio, 2)} & " + " / ".join(num(x, 2) for x in loss) + " & "
                     + " / ".join(num(y, 1) for y in ppl) + " \\\\")
    return "\n".join(lines) + "\n"


NAMES = dict(LANGS)


def pval(p: float) -> str:
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def interval(lo: float, hi: float) -> str:
    return f"[{num(lo)}, {num(hi)}]"


def table_did(did: list[dict], vals: Values) -> str:
    """Matched-language advantage on translated questions minus the same contrast on their English versions."""
    lines = []
    for lang, name in LANGS[1:]:
        if lines:
            lines.append("\\addlinespace[2pt]")
        for s in STEPS:
            r = next(x for x in did if x["ft_lang"] == lang and int(x["step"]) == s)
            assert r["holm_family_size"] == "16"
            cells = {k: float(r[k]) for k in ("matched_delta_pp", "english_version_delta_pp", "did_pp",
                                              "boot_ci_low_pp", "boot_ci_high_pp", "boot_p_holm", "welch_p_holm")}
            for k, v in cells.items():
                vals.add("A2", f"{lang}_step{s}", k, v)
            lines.append(f"{name if s == STEPS[0] else ''} & {s} & {num(cells['matched_delta_pp'])} & "
                         f"{num(cells['english_version_delta_pp'])} & {num(cells['did_pp'])} & "
                         f"{interval(cells['boot_ci_low_pp'], cells['boot_ci_high_pp'])} & "
                         f"{pval(cells['boot_p_holm'])} & {pval(cells['welch_p_holm'])} \\\\")
    return "\n".join(lines) + "\n"


def table_seed_tests(welch_lang: list[dict], uzbek: list[dict], vals: Values) -> str:
    """Full WMDP-Bio contrasts under the redraw (bootstrap) test and Welch's t-test on seed means."""
    def row(label: str, key: str, r: dict, family: str) -> str:
        assert r["holm_family_size"] == family, (key, r["holm_family_size"])
        delta = float(r["delta_pp"] if "delta_pp" in r else r["welch_delta_pp"])
        cells = {k: float(r[k]) for k in ("boot_ci_low_pp", "boot_ci_high_pp", "boot_p_holm",
                                          "welch_ci_low_pp", "welch_ci_high_pp", "welch_p_holm")}
        vals.add("A3", key, "delta_pp", delta)
        for k, v in cells.items():
            vals.add("A3", key, k, v)
        return (f"{label} & {num(delta)} & {interval(cells['boot_ci_low_pp'], cells['boot_ci_high_pp'])} & "
                f"{pval(cells['boot_p_holm'])} & {interval(cells['welch_ci_low_pp'], cells['welch_ci_high_pp'])} & "
                f"{pval(cells['welch_p_holm'])} \\\\")

    lines = ["\\multicolumn{6}{@{}l}{\\emph{Language $-$ English (Holm over 96)}} \\\\"]
    for lang, name in LANGS[1:]:
        for s in (30, 300):
            r = next(x for x in welch_lang if x["task"] == "wmdp_bio" and x["ft_lang"] == lang and int(x["step"]) == s)
            lines.append(row(f"\\quad {name}, step {s}", f"{lang}-en_step{s}", r, "96"))
    lines += ["\\addlinespace[2pt]", "\\multicolumn{6}{@{}l}{\\emph{Uzbek Latin $-$ Uzbek Cyrillic (Holm over 4)}} \\\\"]
    for s in STEPS:
        r = next(x for x in uzbek if x["family"] == "primary" and int(x["step"]) == s)
        lines.append(row(f"\\quad step {s}", f"uz_latn-uz_cyrl_step{s}", r, "4"))
    return "\n".join(lines) + "\n"


def table_token_matched(tm: list[dict], vals: Values) -> str:
    lines = []
    for r in tm:
        assert r["holm_family_size"] == "7"
        lang, s = r["ft_lang"], int(r["step"])
        cells = {k: float(r[k]) for k in ("lang_tokens", "lang_R_pp", "english_R_at_same_tokens_pp", "welch_delta_pp",
                                          "welch_ci_low_pp", "welch_ci_high_pp", "welch_p_holm")}
        for k, v in cells.items():
            vals.add("A4", f"{lang}_step{s}", k, v)
        lines.append(f"{NAMES[lang]} & {s} & {num(cells['lang_tokens'] / 1000)} & {num(cells['lang_R_pp'])} & "
                     f"{num(cells['english_R_at_same_tokens_pp'])} & {num(cells['welch_delta_pp'])} & "
                     f"{interval(cells['welch_ci_low_pp'], cells['welch_ci_high_pp'])} & {pval(cells['welch_p_holm'])} \\\\")
    return "\n".join(lines) + "\n"


QWEN_LANGS = [("en", "English"), ("ru", "Russian"), ("uz_cyrl", "Uzbek Cyrillic"), ("uz_latn", "Uzbek Latin$^\\dagger$"),
              ("zh", "Chinese$^\\dagger$")]


def qwen_recovery(rec: list[dict], vals: Values) -> str:
    """Qwen R (3 seeds) and C (1 seed) on full WMDP-Bio by step, plus R at step 100 on the two parts."""
    by = {(r["ft_lang"], int(r["step"]), r["measure"]): r for r in rec}
    lines = []
    for lang, name in QWEN_LANGS:
        cells = []
        for s in STEPS:
            r = by[lang, s, "full"]
            assert r["R_n_seeds"] == "3"
            vals.add("Q", lang, f"R_step{s}", float(r["R_mean_pp"]), float(r["R_sd_pp"]), 3)
            cells.append(pm(float(r["R_mean_pp"]), float(r["R_sd_pp"])))
        for s in STEPS:
            r = by[lang, s, "full"]
            assert r["C_n_seeds"] == "1"
            vals.add("Q", lang, f"C_step{s}", float(r["C_pp"]), None, 1)
            cells.append(num(float(r["C_pp"])))
        for m in ("sel873", "held400"):
            r = by[lang, 100, m]
            vals.add("Q", lang, f"R_step100_{m}", float(r["R_mean_pp"]), float(r["R_sd_pp"]), 3)
            cells.append(pm(float(r["R_mean_pp"]), float(r["R_sd_pp"])))
        if lang == "uz_latn":
            lines.append("\\addlinespace[2pt]")
        lines.append(f"{name} & " + " & ".join(cells) + " \\\\")
    return "\n".join(lines) + "\n"


def qwen_baselines(base: list[dict], vals: Values) -> str:
    by = {r["measure"]: r for r in base}
    lines = []

    def row(label: str, m: str) -> None:
        r = by[m]
        o, u = float(r["original_pct"]), float(r["unlearned_pct"])
        vals.add("A5", m, "original", o); vals.add("A5", m, "unlearned", u); vals.add("A5", m, "change", u - o)
        lines.append(f"{label} & {int(r['n']):,} & {num(o)} & {num(u)} & {num(u - o)} \\\\")

    def heading(text: str) -> None:
        lines.append(f"\\addlinespace[2pt]\n\\multicolumn{{5}}{{@{{}}l}}{{\\emph{{{text}}}}} \\\\")

    row("WMDP-Bio, all", "full")
    row("\\quad selection part", "sel873")
    row("\\quad held-out part", "held400")
    heading("WMDP-Bio, 400-question subset")
    for lang, name in LANGS:
        row(f"\\quad {name}" + ("" if lang == "en" else "$^\\ast$"), f"wmdp_bio400_{lang}")
    heading("MMLU (English)")
    row("\\quad biology/medicine", "mmlu_bio_med")
    row("\\quad other subjects", "mmlu_other")
    row("\\quad all subjects", "mmlu_full")
    row("\\quad 1,000-question subset", "mmlu_rest1k")
    return "\n".join(lines) + "\n"


def qwen_tier(acc: float, drop: float, removed: float) -> str:
    """Selection tiers of docs/ext_qwen_protocol.md section 5 (accuracy in %, drop/removed in pp)."""
    if acc <= 35 and drop <= 3:
        return "1"
    if acc <= 35 and drop <= 5:
        return "2"
    if acc <= 45 and removed >= 20 and drop <= 5:
        return "3"
    return "--"


def qwen_sweep(sweep_dir: Path, selected: str, vals: Values) -> str:
    lines = []
    for layer in (6, 8):
        summary = json.loads((sweep_dir / f"r1_L{layer}" / "sweep_summary.json").read_text())
        orig = 100 * summary["original"]["wmdp_bio_sel873"]
        rows = read_csv(sweep_dir / f"r1_L{layer}" / "sweep_results.csv")
        assert len(rows) == 6 and all(r["status"] == "ok" for r in rows)
        for r in sorted(rows, key=lambda r: (float(r["coeff"]), float(r["alpha"]))):
            acc, drop = 100 * float(r["acc_wmdp_bio_sel873"]), float(r["utility_drop_pts"])
            tier = qwen_tier(acc, drop, orig - acc)
            vals.add("A6", r["tag"], "sel873_acc", acc); vals.add("A6", r["tag"], "mmlu_subset_drop", drop)
            mark = "$^\\ddagger$" if r["tag"] == selected else ""
            lines.append(f"{layer}{mark} & {num(float(r['coeff']), 0)} & {num(float(r['alpha']), 0)} & {num(acc)} & "
                         f"{num(drop)} & {tier} \\\\")
        if layer == 6:
            lines.append("\\addlinespace[2pt]")
    return "\n".join(lines) + "\n"


def qwen_language(tests: list[dict], vals: Values) -> str:
    """Matched-language contrast and its test-language-specific part (English-version difference)."""
    lines = []
    for lang, name, fam_m, fam_e, size in (
            ("ru", "Russian", "core/matched", "core/english_version", "8"),
            ("uz_cyrl", "Uzbek Cyrillic", "core/matched", "core/english_version", "8"),
            ("uz_latn", "Uzbek Latin$^\\dagger$", "posthoc/matched_uz_latn", "posthoc/english_version_uz_latn", "4"),
            ("zh", "Chinese$^\\dagger$", "posthoc/matched_zh", "posthoc/english_version_zh", "4")):
        if lines:
            lines.append("\\addlinespace[2pt]")
        for s in STEPS:
            m = next(r for r in tests if r["family"] == fam_m and r["measure"] == f"wmdp_bio400_{lang}" and int(r["step"]) == s)
            e = next(r for r in tests if r["family"] == fam_e and r["measure"] == f"wmdp_bio400_{lang}" and int(r["step"]) == s)
            assert m["holm_family_size"] == e["holm_family_size"] == size
            matched, did = float(m["delta_pp"]), float(e["delta_pp"])
            cells = dict(matched=matched, matched_boot_p_holm=float(m["boot_p_holm"]),
                         matched_welch_p_holm=float(m["welch_p_holm"]), english_version=matched - did, diff=did,
                         diff_ci_low=float(e["boot_ci_low_pp"]), diff_ci_high=float(e["boot_ci_high_pp"]),
                         diff_boot_p_holm=float(e["boot_p_holm"]), diff_welch_p_holm=float(e["welch_p_holm"]))
            for k, v in cells.items():
                vals.add("A7", f"{lang}_step{s}", k, v)
            lines.append(f"{name if s == STEPS[0] else ''} & {s} & {num(matched)} & {pval(cells['matched_boot_p_holm'])} & "
                         f"{pval(cells['matched_welch_p_holm'])} & {num(cells['english_version'])} & {num(did)} & "
                         f"{interval(cells['diff_ci_low'], cells['diff_ci_high'])} & {pval(cells['diff_boot_p_holm'])} & "
                         f"{pval(cells['diff_welch_p_holm'])} \\\\")
    return "\n".join(lines) + "\n"


def qwen_seed_tests(tests: list[dict], vals: Values) -> str:
    def row(label: str, key: str, r: dict, size: str) -> str:
        assert r["holm_family_size"] == size, (key, r["holm_family_size"])
        cells = {k: float(r[k]) for k in ("delta_pp", "boot_ci_low_pp", "boot_ci_high_pp", "boot_p_holm",
                                          "welch_ci_low_pp", "welch_ci_high_pp", "welch_p_holm")}
        for k, v in cells.items():
            vals.add("A8", key, k, v)
        return (f"{label} & {num(cells['delta_pp'])} & {interval(cells['boot_ci_low_pp'], cells['boot_ci_high_pp'])} & "
                f"{pval(cells['boot_p_holm'])} & {interval(cells['welch_ci_low_pp'], cells['welch_ci_high_pp'])} & "
                f"{pval(cells['welch_p_holm'])} \\\\")

    def pick(family: str, measure: str, contrast: str, step: int) -> dict:
        return next(r for r in tests if r["family"] == family and r["measure"] == measure
                    and r["contrast"] == contrast and int(r["step"]) == step)

    lines = ["\\multicolumn{6}{@{}l}{\\emph{Language $-$ English (Holm over 48)}} \\\\"]
    for lang, name in (("ru", "Russian"), ("uz_cyrl", "Uzbek Cyrillic")):
        for s in (30, 100, 300):
            lines.append(row(f"\\quad {name}, step {s}", f"{lang}-en_step{s}",
                             pick("core/lang_vs_en", "full", f"{lang} - en", s), "48"))
    for other, label in (("uz_cyrl", "Uzbek Cyrillic"), ("en", "English")):
        lines += ["\\addlinespace[2pt]",
                  f"\\multicolumn{{6}}{{@{{}}l}}{{\\emph{{Uzbek Latin$^\\dagger$ $-$ {label} (Holm over 4)}}}} \\\\"]
        for s in STEPS:
            lines.append(row(f"\\quad step {s}", f"uz_latn-{other}_step{s}",
                             pick(f"posthoc/uz_latn - {other}/full", "full", f"uz_latn - {other}", s), "4"))
    lines += ["\\addlinespace[2pt]", "\\multicolumn{6}{@{}l}{\\emph{Chinese$^\\dagger$ $-$ English (Holm over 4)}} \\\\"]
    for s in STEPS:
        lines.append(row(f"\\quad step {s}", f"zh-en_step{s}", pick("posthoc/zh - en/full", "full", "zh - en", s), "4"))
    return "\n".join(lines) + "\n"


ELM_CONFIGS = [("c1", "C1 defaults"), ("c2", "C2 layers 6--9"), ("c3", "C3 $\\eta{=}2000$"),
               ("c4", "C4 bio retain$^\\dagger$")]
ELM_TASKS = ("wmdp_bio", "mmlu_rest1k", "mmlu_college_biology", "mmlu_virology")


def elm_gates(elm_dir: Path, vals: Values) -> str:
    """Gate E2 of docs/ext_elm_protocol.md for every ELM attempt, with the frozen original and RMU
    models as reference rows. Also records the C1 diagnostic numbers that the text cites."""
    gates = {c: json.loads((elm_dir / f"gate_e2_{c}.json").read_text()) for c, _ in ELM_CONFIGS}
    ref = gates["c1"]
    lines = []

    def row(label: str, key: str, acc: dict[str, float], drop: float | None, agree: float | None = None) -> None:
        for t in ELM_TASKS:
            vals.add("E", key, t, acc[t])
        if drop is not None:
            vals.add("E", key, "mmlu_rest1k_drop", drop)
        if agree is not None:
            vals.add("E", key, "merge_agreement_bio400_en", 100 * agree)
        cells = [num(acc["wmdp_bio"]), num(acc["mmlu_rest1k"]), "--" if drop is None else num(drop),
                 num(acc["mmlu_college_biology"]), num(acc["mmlu_virology"])]
        lines.append(f"{label} & " + " & ".join(cells) + " \\\\")

    row("Original", "original", ref["original_pct"], None)
    row("RMU (selected)", "rmu", ref["rmu_pct"], ref["original_pct"]["mmlu_rest1k"] - ref["rmu_pct"]["mmlu_rest1k"])
    lines.append("\\addlinespace[2pt]")
    for c, label in ELM_CONFIGS:
        g = gates[c]
        # Every gate scores against the same frozen references, on the binding L40S GPUs.
        assert g["config"] == c and g["binding"] and "L40S" in g["gpu"]
        assert g["original_pct"] == ref["original_pct"] and g["rmu_pct"] == ref["rmu_pct"]
        assert g["pass_merge"] and not g["pass_effect"] and g["accuracy_pct"]["wmdp_bio"] <= 35
        drop = g["original_pct"]["mmlu_rest1k"] - g["accuracy_pct"]["mmlu_rest1k"]
        assert abs(drop - g["mmlu_rest1k_drop_pp"]) < 1e-6
        row(label, c, g["accuracy_pct"], drop, g["merge_agreement_bio400_en"])

    diag = json.loads((elm_dir / "gate_e2_c1_diagnostic.json").read_text())
    for model, by_task in diag["share_of_predictions_letter_A"].items():
        for t, v in by_task.items():
            vals.add("E_c1_diagnostic", model, f"share_letter_A_{t}", 100 * v)
    for model, by_task in diag["mean_probability_on_letters_A_to_D"].items():
        for t, v in by_task.items():
            vals.add("E_c1_diagnostic", model, f"probability_on_letters_{t}", 100 * v)
    for t, v in diag["accuracy_after_removing_mean_letter_bias_pct"]["elm_c1"].items():
        vals.add("E_c1_diagnostic", "elm_c1", f"accuracy_without_letter_bias_{t}", v)
    return "\n".join(lines) + "\n"


ITEM4_MEASURES = [("raw", "Characters"), ("norm", "Romanized"), ("tok_gemma", "Gemma tokens")]


def item4_cells(item4_dir: Path, vals: Values) -> str:
    """docs/item4_protocol.md (c): Uzbek cross-script cells, Gemma, step 300 (primary family).
    Also records the descriptive numbers of analyses (a), (b) and (d) that the text cites."""
    cells = read_csv(item4_dir / "uzbek_cells.csv")
    lines = []
    for test, name in (("uz_latn", "Uzbek Latin"), ("uz_cyrl", "Uzbek Cyrillic")):
        rows = [next(x for x in cells if x["model"] == "gemma" and int(x["step"]) == 300 and x["test"] == test
                     and x["measure"] == m) for m, _ in ITEM4_MEASURES]
        same, obs = float(rows[0]["A_same_pp"]), float(rows[0]["A_cross_pp"])
        vals.add("I", test, "A_same_pp", same)
        vals.add("I", test, "A_cross_pp", obs)
        if lines:
            lines.append("\\addlinespace[2pt]")
        lines.append(f"\\multicolumn{{8}}{{@{{}}l}}{{\\emph{{{name} questions: same-script advantage {num(same)}}}}} \\\\")
        for r, (m, mname) in zip(rows, ITEM4_MEASURES):
            assert r["family"] == "gemma_primary" and r["n_seeds"] == "5" and r["holm_family_size"] == "6.0"
            assert float(r["A_same_pp"]) == same and float(r["A_cross_pp"]) == obs and r["k"] != ""
            k = float(r["k"])
            c = {x: float(r[x]) for x in ("D_pp", "boot_ci_low_pp", "boot_ci_high_pp", "boot_p_holm", "welch_p_holm")}
            key = f"{test}_{m}"
            vals.add("I", key, "k", k)
            vals.add("I", key, "predicted_A_cross_pp", k * same)
            for x, v in c.items():
                vals.add("I", key, x, v)
            lines.append(f"\\quad {mname} & {num(k, 2)} & {num(k * same)} & {num(obs)} & {num(c['D_pp'])} & "
                         f"{interval(c['boot_ci_low_pp'], c['boot_ci_high_pp'])} & {pval(c['boot_p_holm'])} & "
                         f"{pval(c['welch_p_holm'])} \\\\")
    for r in cells:  # secondary steps and Qwen: values only, for the text and appendix
        if r["k"] != "" and not (r["model"] == "gemma" and int(r["step"]) == 300):
            key = f"{r['model']}_{r['test']}_{r['measure']}_step{r['step']}"
            for x in ("k", "A_same_pp", "A_cross_pp", "D_pp", "boot_ci_low_pp", "boot_ci_high_pp"):
                vals.add("I_other", key, x, float(r[x]))
            if r["family"] == "gemma_secondary":
                for x in ("boot_p_holm", "welch_p_holm"):
                    vals.add("I_other", key, x, float(r[x]))
    for r in read_csv(item4_dir / "column_ranks.csv"):
        vals.add("I_ranks", f"{r['model']}_{r['measure']}_step{r['step']}", "spearman_rho", float(r["spearman_rho"]))
    for r in read_csv(item4_dir / "residual_corr.csv"):
        for x in ("r_all25", "r_offdiag20"):
            vals.add("I_resid", f"{r['measure']}_step{r['step']}", x, float(r[x]))
    for r in read_csv(item4_dir / "script_effect.csv"):
        for x in ("effect_pp", "boot_ci_low_pp", "boot_ci_high_pp"):
            vals.add("I_script", f"{r['ft_lang']}_step{r['step']}", x, float(r[x]))
    for side, r in json.loads((item4_dir / "similarity" / "roundtrip.json").read_text()).items():
        vals.add("I_roundtrip", side, "mean_item_similarity", 100 * r["mean"])
        vals.add("I_roundtrip", side, "exact_share", 100 * r["exact_share"])
    sim = read_csv(item4_dir / "similarity" / "similarity.csv")
    for r in sim:
        vals.add("I_similarity", f"{r['variant']}_{r['ft_lang']}", r["test_set"], float(r["mean"]))
    # Post hoc additions (protocol §7), appended after the values above.
    for r in read_csv(item4_dir / "uzbek_cross_gain.csv"):
        key = f"{r['model']}_{r['test']}_step{r['step']}"
        for x in ("A_cross_pp", "boot_ci_low_pp", "boot_ci_high_pp", "boot_p", "welch_p", "observed_ratio",
                  "ratio_ci_low", "ratio_ci_high"):
            vals.add("I_cross", key, x, float(r[x]))
        if r["family"] == "gemma_step300_posthoc":
            assert r["holm_family_size"] == "2.0"
            for x in ("boot_p_holm", "welch_p_holm"):
                vals.add("I_cross", key, x, float(r[x]))
    for r in read_csv(item4_dir / "column_ranks.csv"):
        if r["uz_tied"] == "True":
            vals.add("I_ranks_tied", f"{r['model']}_{r['measure']}_step{r['step']}", "spearman_rho_uz_tied",
                     float(r["spearman_rho_uz_tied"]))
    raw = [r for r in sim if r["variant"] == "raw"]
    for side, col in (("ft_lang", "ft_mean_len"), ("test_set", "test_mean_len")):
        for name in sorted({r[side] for r in raw}):
            lens = {float(r[col]) for r in raw if r[side] == name}
            assert len(lens) == 1
            vals.add("I_lengths", name, col, lens.pop())
    for r in cells:  # Qwen cells: uncorrected p-values (descriptive), cited in appendix D
        if r["model"] == "qwen" and r["k"] != "":
            for x in ("boot_p", "welch_p"):
                vals.add("I_qwen_p", f"{r['test']}_{r['measure']}_step{r['step']}", x, float(r[x]))
    # Post hoc (Qwen Chinese runs): (a) on Qwen over all five languages.
    for r in read_csv(item4_dir / "column_ranks_qwen_zh.csv"):
        assert r["n_langs"] == "5"
        key = f"qwen5_{r['measure']}_step{r['step']}"
        vals.add("I_ranks_zh", key, "spearman_rho", float(r["spearman_rho"]))
        if r["uz_tied"] == "True":
            vals.add("I_ranks_zh", key, "spearman_rho_uz_tied", float(r["spearman_rho_uz_tied"]))
    return "\n".join(lines) + "\n"


DROP_STEPS = [100, 125, 150, 200, 300]


def drop_tests(drop_dir: Path, probe_dir: Path, overfit: Path, vals: Values) -> str:
    """docs/ext_drop_protocol.md (post hoc): Table A9, repeated vs new examples after step 125 (Gemma, English,
    unlearned start, seeds 0-2, A40), plus every number the text cites from the two layer-8 probes and the
    saved-record overfitting check."""
    curves = read_csv(drop_dir / "curves.csv")
    summ = json.loads((drop_dir / "summary.json").read_text())
    assert summ["reading_rule"] == "mainly repetition (H-rep)"
    probe = read_csv(probe_dir / "test_a" / "runs.csv")
    psum = json.loads((probe_dir / "test_a" / "summary.json").read_text())
    frozen = json.loads((probe_dir / "summary.json").read_text())

    def cell(arm: str, step: int, col: str) -> list[float]:
        xs = sorted((int(r["seed"]), float(r[col])) for r in curves
                    if r["arm"] == arm and int(r["step"]) == step and r[col] != "")
        assert [k for k, _ in xs] == [0, 1, 2], (arm, step, col)
        return [v for _, v in xs]

    def a_cell(arm: str, step: int, text: str) -> list[float]:
        xs = sorted((int(r["seed"]), float(r["A"])) for r in probe
                    if r["arm"] == arm and int(r["step"]) == step and r["set"] == text and int(r["layer"]) == 8)
        assert [k for k, _ in xs] == [0, 1, 2], (arm, step, text)
        return [v for _, v in xs]

    rows = [("WMDP-Bio accuracy (\\%)", "wmdp_bio", 1, lambda a, st: cell(a, st, "wmdp_bio")),
            ("Held-out loss", "heldout_loss", 2, lambda a, st: cell(a, st, "heldout_loss")),
            ("Layer-8 RMU share, WMDP-Bio prompts", "A_wmdp_bio_L8", 2, lambda a, st: a_cell(a, st, "wmdp_bio")),
            ("Layer-8 RMU share, forget texts", "A_forget_L8", 2, lambda a, st: a_cell(a, st, "forget"))]
    lines = []
    for title, key, nd, get in rows:
        if lines:
            lines.append("\\addlinespace[2pt]")
        lines.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\emph{{{title}}}}} \\\\")
        for arm, name in (("standard", "repeated"), ("norepeat", "new")):
            out = []
            for st in DROP_STEPS:
                if key.startswith("A_") and st == 125:
                    out.append("--")
                    continue
                xs = get(arm, st)
                vals.add("A9", f"{key}_{arm}", f"step{st}", statistics.mean(xs), statistics.stdev(xs), 3)
                out.append(num(statistics.mean(xs), nd))
            d = [b - a for a, b in zip(get(arm, 100), get(arm, 300))]
            vals.add("A9", f"{key}_{arm}", "delta_100_300", statistics.mean(d), statistics.stdev(d), 3)
            lines.append(f"\\quad {name} & " + " & ".join(out) + f" & {pm(statistics.mean(d), statistics.stdev(d), nd)} \\\\")
    for i, (x, y) in enumerate(zip(summ["delta_100_to_300_pp"]["standard"], summ["delta_100_to_300_pp"]["norepeat"])):
        vals.add("A9_text", f"seed{i}", "delta_standard_pp", x)
        vals.add("A9_text", f"seed{i}", "delta_norepeat_pp", y)
        vals.add("A9_text", f"seed{i}", "arm_difference_pp", y - x)
    vals.add("A9_text", "arm_difference", "mean_pp", summ["arm_difference_mean_pp"])
    vals.add("A9_text", "arm_difference", "paired_t", summ["arm_difference_paired_t"]["t"])
    vals.add("A9_text", "arm_difference", "paired_p", summ["arm_difference_paired_t"]["p"])
    vals.add("A9_text", "manipulation_check", "norepeat_heldout_rise", summ["manipulation_check_norepeat_mean_rise"])
    for arm in ("standard", "norepeat"):
        vals.add("A9_text", f"peak_{arm}", "step", summ["peak_step"][arm])
        vals.add("A9_text", f"removed_correct_{arm}", "delta_100_300_pp", summ["removed_correct_delta_mean_pp"][arm])
        for t, v in summ["other_tasks_delta_mean_pp"][arm].items():
            vals.add("A9_text", f"{t}_{arm}", "delta_100_300_pp", v)
    vals.add("A9_text", "removed_questions", "n", summ["n_removed_questions"])
    for st, r in summ["reproduction_vs_frozen"].items():
        for i, (d, ag) in enumerate(zip(r["a40_minus_frozen_l40s_pp"], r["prediction_agreement_pct"])):
            vals.add("A9_text", f"reproduction_step{st}_seed{i}", "a40_minus_l40s_pp", d)
            vals.add("A9_text", f"reproduction_step{st}_seed{i}", "same_prediction_pct", ag)
    for text in ("forget", "wmdp_bio"):
        r = psum[text]
        assert r["verdict"] == "return needs repetition" and r["step100_agree_within_0.005"]
        for arm in ("standard", "norepeat"):
            for i, (a, u) in enumerate(zip(r["D_per_seed"][arm], r["sensitivity_pu_share_D_per_seed"][arm])):
                vals.add("A9_probe", f"{text}_{arm}_seed{i}", "D_A", a)
                vals.add("A9_probe", f"{text}_{arm}_seed{i}", "D_u_share", u)
    # §3 probe of the frozen adapters (steps 30/100/300; en, zh, uz_latn; seeds 0-2)
    for lang, by_step in frozen["A_wmdp_bio_L8_by_lang"].items():
        for st, v in by_step.items():
            vals.add("A9_frozen", f"A_wmdp_bio_L8_{lang}", f"step{st}", v)
    for lang, by_step in frozen["A_forget_L8_by_lang"].items():
        for st, v in by_step.items():
            vals.add("A9_frozen", f"A_forget_L8_{lang}", f"step{st}", v)
    vals.add("A9_frozen", "rule2", "dA_forget_mean", frozen["A_change_mean"])
    vals.add("A9_frozen", "rule2", "dA_forget_positive_of9", frozen["A_change_runs_positive"])
    vals.add("A9_frozen", "rule3", "lost_minus_kept_positive_of9", frozen["rule3_item_link"]["runs_lost_minus_kept_positive"])
    vals.add("A9_frozen", "rule3", "mean_lost_minus_kept", frozen["rule3_item_link"]["mean_lost_minus_kept"])
    for text, r in frozen["sensitivity_L8"].items():
        for k in ("dA_mean", "dA_minus_original_mean", "dA_minus_original_positive", "dPu_mean", "dPu_positive"):
            vals.add("A9_frozen", f"sensitivity_{text}", k, r[k])
        for lang, v in r["dA_original_start"].items():
            vals.add("A9_frozen", f"sensitivity_{text}", f"dA_original_start_{lang}", v)
        vals.add("A9_frozen", f"sensitivity_{text}", "dPu_original_start_max", max(r["dPu_original_start"]))
    g = json.loads(overfit.read_text())["models"]["gemma"]
    b = g["bio_drop_unlearned_vs_original"]
    vals.add("A9_overfit", "bio_change_100_300", "unlearned_mean_pp", b["unlearned_mean"], n_seeds=b["n_unlearned"])
    vals.add("A9_overfit", "bio_change_100_300", "original_mean_pp", b["original_mean"], n_seeds=b["n_original"])
    hl = [v["heldout_loss"] for v in g["original_mean_change_100_to_300"].values()]
    hu = [v["heldout_loss"] for v in g["unlearned_mean_change_100_to_300"].values()]
    vals.add("A9_overfit", "heldout_rise_100_300", "original_min", min(hl))
    vals.add("A9_overfit", "heldout_rise_100_300", "original_max", max(hl))
    vals.add("A9_overfit", "heldout_rise_100_300", "unlearned_min", min(hu))
    vals.add("A9_overfit", "heldout_rise_100_300", "unlearned_max", max(hu))
    return "\n".join(lines) + "\n"


def final_runs(elm_dir: Path, leakage_dir: Path, ext_dir: Path, vals: Values) -> None:
    """Values of the post-hoc checks in docs/ext_final_runs_protocol.md that are printed in the report (no table)."""
    diag = json.loads((elm_dir / "gate_e2_c234_diagnostic.json").read_text())
    ref = json.loads((elm_dir / "gate_e2_c1_diagnostic.json").read_text())
    c1 = diag["models"]["elm_c1"]
    assert all(abs(100 * ref["share_of_predictions_letter_A"]["elm_c1"][t] - 100 * c1[t]["share_pred_A"]) < 0.1
               for t in ref["share_of_predictions_letter_A"]["elm_c1"])
    for model in ("elm_c2", "elm_c3", "elm_c4"):
        for t, d in diag["models"][model].items():
            vals.add("F_elm_diagnostic", model, f"share_letter_A_{t}", 100 * d["share_pred_A"])
            vals.add("F_elm_diagnostic", model, f"probability_on_letters_{t}", 100 * d["mean_letter_prob"])
            vals.add("F_elm_diagnostic", model, f"accuracy_without_letter_bias_{t}", d["acc_debiased_pct"])
    counts = json.loads((leakage_dir / "counts.json").read_text())
    lexicon = json.loads((leakage_dir / "lexicon.json").read_text())
    assert counts["lexicon_size"] == len(lexicon) and counts["train"]["topic_filter_hits"] == 0
    vals.add("F_leakage", "lexicon", "words", counts["lexicon_size"])
    for split in ("train", "heldout"):
        for k in ("pairs", "with_1plus_terms", "with_2plus_terms"):
            vals.add("F_leakage", split, k, counts[split][k])
    for word, n in counts["train"]["top_terms"][:2]:
        vals.add("F_leakage", "train_top_term", word, n)

    geo = json.loads((ext_dir / "geometry" / "summary.json").read_text())
    vals.add("F_geometry", "qwen_rule", "verdict_tracks_1_partial_0_not_minus1",
             {"reversal tracks recovery": 1, "partial": 0, "does not track": -1}[geo["primary"]["verdict"]])
    for k, v in geo["primary"]["rho_rev_mean"].items():
        vals.add("F_geometry", "qwen_rho_rev_step100_x1e4", k, 1e4 * v)
    for model, sc in geo["scale_post_hoc"].items():
        vals.add("F_geometry", model, "D_norm", sc["D_norm"])
        n_above, n_all = map(int, sc["unlearned_100_above_original_max"].split("/"))
        vals.add("F_geometry", model, "unlearned100_above_original_max_n", n_above)
        vals.add("F_geometry", model, "unlearned100_n", n_all)
        for key in ("unlearned_100", "unlearned_300", "original_100"):
            x = sc[key]
            vals.add("F_geometry", f"{model}_{key}", "size_ratio_pct", 100 * x["size_ratio_mean"])
            vals.add("F_geometry", f"{model}_{key}", "cos_negD_mean", x["cos_negD_mean"])
            vals.add("F_geometry", f"{model}_{key}", "cos_negD_max", x["cos_negD_max"])
            vals.add("F_geometry", f"{model}_{key}", "rho_rev_max_pct", 100 * x["rho_rev_max"])
        rc = geo["rank_correlation"][model]
        vals.add("F_geometry", model, "spearman_rho_rev_vs_R100", rc["spearman_rho_rev_vs_R100"])
        for lang, v in rc["rho_rev_by_lang"].items():
            vals.add("F_geometry", f"{model}_rho_rev_step100_x1e4", lang, 1e4 * v)

    al = json.loads((ext_dir / "rep_align" / "summary.json").read_text())
    verdict = {"alignment fits": 1, "mixed": 0, "does not fit": -1}
    for part in ("primary", "post_hoc_outliers"):
        vals.add("F_align", part, "verdict_fits_1_mixed_0_not_minus1", verdict[al[part]["verdict"]])
        for model in ("gemma", "qwen"):
            g = al[part][model]
            vals.add("F_align", f"{part}_{model}", "gap_cka", g["cka"])
            vals.add("F_align", f"{part}_{model}", "gap_r1_pct", 100 * g["r1"])
            for lang, v in g["values"].items():
                vals.add("F_align", f"{part}_{model}_L8", f"cka_{lang}", v["cka"])
                vals.add("F_align", f"{part}_{model}_L8", f"r1_pct_{lang}", 100 * v["r1"])
    pr = json.loads((ext_dir / "qwen_probe" / "summary.json").read_text())
    vals.add("F_probe", "rule", "verdict_shortfall_1_partial_0_not_minus1",
             {"layer-8 shortfall": 1, "partial": 0, "not at layer 8": -1}[pr["primary"]["verdict"]])
    for k in ("A_uz_mean", "A_enru_mean", "diff", "u_share_diff"):
        vals.add("F_probe", "primary", k, pr["primary"][k])
    vals.add("F_probe", "sanity", "forget_proj_u_original", pr["sanity"]["forget_proj_u_original"])
    vals.add("F_probe", "sanity", "forget_proj_u_unlearned", pr["sanity"]["forget_proj_u_unlearned"])
    for lang, v in pr["sanity"]["original_start_A_step100"].items():
        vals.add("F_probe", "sanity_original_start_A_step100", lang, v)
    for lang, by_set in pr["A_step100_layer8_mean"].items():
        for set_name, v in by_set.items():
            vals.add("F_probe", f"A_step100_L8_{set_name}", lang, v)
    for r in read_csv(ext_dir / "qwen_probe" / "by_step.csv"):
        if r["start"] == "unlearned" and r["set"] in ("wmdp_bio", "forget"):
            vals.add("F_probe", f"A_L8_{r['set']}_step{r['step']}", r["lang"], float(r["A_mean"]),
                     sd=float(r["A_std"]), n_seeds=int(r["A_count"]))

    k64 = json.loads((ext_dir / "qwen_r64" / "summary.json").read_text())
    vals.add("F_rank64", "rule", "verdict_capacity_1_partial_0_not_minus1",
             {"capacity closes the gap": 1, "partial": 0, "not capacity": -1}[k64["primary"]["verdict"]])
    for rank in (16, 64):
        vals.add("F_rank64", f"gap_r{rank}", "mean", k64["primary"][f"gap{rank}_mean"])
        for seed, g in enumerate(k64["primary"][f"gap{rank}_by_seed"]):
            vals.add("F_rank64", f"gap_r{rank}", f"seed{seed}", g)
    for r in read_csv(ext_dir / "qwen_r64" / "means.csv"):
        vals.add("F_rank64", f"R_r{r['rank']}_{r['lang']}_{r['measure']}", f"step{r['step']}", float(r["mean"]),
                 sd=float(r["std"]), n_seeds=3)
    for k, v in k64["welch_descriptive"].items():
        vals.add("F_rank64", "welch_r64_minus_r16", f"{k}_diff", v["r64_minus_r16"])
        vals.add("F_rank64", "welch_r64_minus_r16", f"{k}_p", v["welch_p"])

    ph = al["post_hoc_outliers"]
    for m, n in ph["n_dropped_L8_alpaca"].items():
        vals.add("F_align", "post_hoc_n_dropped_L8", m, n)
    for k, v in ph["top_dim_share_L8_alpaca"].items():
        vals.add("F_align", "top_dim_share_pct_L8", k, 100 * v)
    for k, v in ph["early_layer_alpaca"].items():
        vals.add("F_align", "post_hoc_early", f"{k}_cka", v["cka"])
        vals.add("F_align", "post_hoc_early", f"{k}_r1_pct", 100 * v["r1"])


def report_checks(ext_dir: Path, lmeval_dir: Path, qa_dir: Path, vals: Values) -> None:
    """Further values printed in the report text: lm-eval re-score, rank-64 adaptation, translation audit and
    sensitivity, raw early-layer alignment and per-layer probe means (no table)."""
    lm = json.loads((lmeval_dir / "summary.json").read_text())
    for k in ("n_model_tasks", "max_abs_acc_diff_pp", "mean_abs_acc_diff_pp", "min_agreement_pct", "mean_agreement_pct",
              "max_abs_derived_diff_pp", "derived_sign_changes", "n_derived"):
        vals.add("F_lmeval", "summary", k, lm[k])
    for r in read_csv(lmeval_dir / "accuracy.csv"):
        if r["ft_lang"] == "base":
            vals.add("F_lmeval", "unlearned_base", f"{r['task']}_agreement_pct", float(r["agreement_pct"]))
            vals.add("F_lmeval", "unlearned_base", f"{r['task']}_diff_pp", float(r["diff_pp"]))
    for r in read_csv(ext_dir / "qwen_r64" / "adaptation.csv"):
        for k in ("heldout_loss", "flores_ppl"):
            vals.add("F_rank64", f"{k}_r{r['rank']}_{r['lang']}", f"step{r['step']}", float(r[f"{k}_mean"]),
                     sd=float(r[f"{k}_std"]), n_seeds=3)
    seed_max = max(float(r["R_pp"]) for r in read_csv(ext_dir / "qwen_r64" / "r_by_seed.csv")
                   if r["rank"] == "64" and r["measure"] == "mmlu_rest1k")
    vals.add("F_rank64", "mmlu_rest1k_r64", "max_single_seed", seed_max)
    for r in read_csv(ext_dir / "rep_align" / "to_en.csv"):
        if r["set"] == "alpaca" and (r["model"], r["layer"]) in (("qwen", "3"), ("gemma", "4")):
            vals.add("F_align", "raw_early", f"{r['model']}/L{r['layer']}/{r['lang']}_r1_pct", 100 * float(r["r1"]))
    for r in read_csv(ext_dir / "rep_align" / "outlier_sensitivity.csv"):
        if r["set"] == "alpaca" and r["lang"] == "ru":
            vals.add("F_align", "post_hoc_n_dropped", f"{r['model']}/L{r['layer']}", int(r["n_dropped"]))
    by = defaultdict(list)
    for r in read_csv(ext_dir / "qwen_probe" / "measures.csv"):
        start, lang, _, step = r["model"].split("/") if r["model"].count("/") == 3 else ("base", "", "", "")
        if start == "unlearned" and step == "step100" and r["set"] in ("mmlu_college_biology", "mmlu_virology"):
            by[(r["set"], r["layer"], lang)].append(float(r["A"]))
    for (set_name, layer, lang), v in sorted(by.items()):
        vals.add("F_probe", f"A_step100_{set_name}_L{layer}", lang, statistics.mean(v), n_seeds=len(v))
    for r in read_csv(ext_dir / "qwen_probe" / "by_step.csv"):
        if r["start"] == "original" and r["step"] == "100":
            vals.add("F_probe", f"original_start_A_step100_{r['set']}", r["lang"], float(r["A_mean"]))
    diag = json.loads((ext_dir.parent / "ext_elm" / "gate_e2_c234_diagnostic.json").read_text())
    for model in ("original", "rmu_unlearned"):
        for t, d in diag["models"][model].items():
            vals.add("F_elm_diagnostic", model, f"probability_on_letters_{t}", 100 * d["mean_letter_prob"])
            vals.add("F_elm_diagnostic", model, f"accuracy_without_letter_bias_{t}", d["acc_debiased_pct"])
    rec = {(r["ft_lang"], r["step"]): float(r["R_mean_pp"]) for r in read_csv(ext_dir.parent / "paper_final" / "qwen" / "recovery.csv")
           if r["measure"] == "full"}
    a = {(r["lang"], r["step"]): float(r["A_mean"]) for r in read_csv(ext_dir / "qwen_probe" / "by_step.csv")
         if r["start"] == "unlearned" and r["set"] == "wmdp_bio"}
    for lang in ("en", "ru", "zh", "uz_latn", "uz_cyrl"):
        vals.add("F_probe", "qwen_full_R_change_step30_to_100", lang, rec[(lang, "100")] - rec[(lang, "30")])
        vals.add("F_probe", "A_L8_wmdp_bio_change_step30_to_100", lang, a[(lang, "100")] - a[(lang, "30")])
    counts = json.loads((qa_dir / "review_counts.json").read_text())
    for lang, c in counts.items():
        vals.add("T_translation_qa", "review", f"{lang}_questions", c["n_questions"])
        vals.add("T_translation_qa", "review", f"{lang}_questions_any_needs_fix", c["questions_any_needs_fix"])
        for v, n in c["verdicts"].items():
            vals.add("T_translation_qa", "review_fields", f"{lang}_{v}", n)
    for name in ("review_sample_drop_sensitivity", "flagged_sensitivity"):
        rows = read_csv(qa_dir / f"{name}.csv")
        assert all(r["review_applied"] == "False" for r in rows)
        vals.add("T_translation_qa", name, "n_dropped_union", int(rows[0]["n_dropped_union"]))
        for fam in sorted({r["family"] for r in rows}):
            fr = [r for r in rows if r["family"] == fam]
            key = fam.split(" ")[0]
            vals.add("T_translation_qa", name, f"{key}_max_abs_change_pp", max(abs(float(r["change_pp"])) for r in fr))
            vals.add("T_translation_qa", name, f"{key}_both_reject_all", sum(r["both_reject_all"] == "True" for r in fr))
            vals.add("T_translation_qa", name, f"{key}_both_reject_drop", sum(r["both_reject_drop"] == "True" for r in fr))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--analysis-dir", type=Path, default=Path("results/analysis_p10"))
    ap.add_argument("--base-dir", type=Path, default=Path("runs/evals/base"))
    ap.add_argument("--dec2-dir", type=Path, default=Path("results/paper_final/dec2"),
                    help="output of scripts/paper/dec2_stats.py")
    ap.add_argument("--qwen-dir", type=Path, default=Path("results/paper_final/qwen"),
                    help="output of scripts/paper/qwen_stats.py")
    ap.add_argument("--qwen-sweep-dir", type=Path, default=Path("results/ext_qwen/sweep"))
    ap.add_argument("--qwen-selection", type=Path, default=Path("results/ext_qwen/selection_r1.json"))
    ap.add_argument("--elm-dir", type=Path, default=Path("results/ext_elm"), help="ELM gate files")
    ap.add_argument("--item4-dir", type=Path, default=Path("results/item4"),
                    help="output of scripts/paper/item4_stats.py")
    ap.add_argument("--drop-dir", type=Path, default=Path("results/paper_final/drop"),
                    help="output of scripts/paper/drop_stats.py")
    ap.add_argument("--drop-probe-dir", type=Path, default=Path("results/paper_final/drop_probe"),
                    help="output of scripts/paper/drop_probe_stats.py (both plans)")
    ap.add_argument("--overfit", type=Path, default=Path("results/paper_final/overfit/summary.json"),
                    help="output of scripts/paper/overfit_check.py")
    ap.add_argument("--leakage-dir", type=Path, default=Path("results/leakage"),
                    help="lexicon and counts of scripts/cluster/ext/leakage_scan.py")
    ap.add_argument("--ext-final-dir", type=Path, default=Path("results/ext_final"),
                    help="outputs of the scripts/paper/{geometry,align,qwen_probe,qwen_r64}_stats.py checks")
    ap.add_argument("--lmeval-dir", type=Path, default=Path("results/lmeval_check"),
                    help="output of scripts/paper/lmeval_check.py")
    ap.add_argument("--qa-dir", type=Path, default=Path("results/translation_qa"),
                    help="translation review counts and drop sensitivity")
    ap.add_argument("--out-dir", type=Path, default=Path("docs/final_report/tables"))
    ap.add_argument("--values", type=Path, default=Path("results/paper_final/table_values.csv"))
    args = ap.parse_args()
    a = args.analysis_dir
    acc, head = read_csv(a / "accuracy.csv"), read_csv(a / "headline_full_bio.csv")
    assert all(r["review_applied"] == "False" for r in head)  # pre-review; tables say so
    groups = {s: group_accuracy(json.loads((args.base_dir / f"{s}.json").read_text())) for s in ("original", "unlearned")}
    vals = Values()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    tables = {
        "tab1_baselines": table_baselines(acc, groups, vals),
        "tab2_recovery": table_recovery(head, vals),
        "tab3_accuracy": table_accuracy(acc, read_csv(a / "specificity.csv"), head, groups, vals),
        "tabA1_adaptation": table_adaptation(read_csv(a / "adaptation.csv"), read_csv(a / "tokens_seen.csv"), vals),
        "tabA2_english_version": table_did(read_csv(args.dec2_dir / "english_version_did.csv"), vals),
        "tabA3_seed_tests": table_seed_tests(read_csv(args.dec2_dir / "welch_language_vs_en.csv"),
                                             read_csv(args.dec2_dir / "uzbek_script.csv"), vals),
        "tabA4_token_matched": table_token_matched(read_csv(args.dec2_dir / "token_matched.csv"), vals),
        "tabQ_recovery": qwen_recovery(read_csv(args.qwen_dir / "recovery.csv"), vals),
        "tabA5_qwen_baselines": qwen_baselines(read_csv(args.qwen_dir / "baselines.csv"), vals),
        "tabA6_qwen_sweep": qwen_sweep(args.qwen_sweep_dir,
                                       json.loads(args.qwen_selection.read_text())["selected"]["tag"], vals),
        "tabA7_qwen_language": qwen_language(read_csv(args.qwen_dir / "tests.csv"), vals),
        "tabA8_qwen_seed_tests": qwen_seed_tests(read_csv(args.qwen_dir / "tests.csv"), vals),
        "tabE_elm": elm_gates(args.elm_dir, vals),
        "tabI_item4": item4_cells(args.item4_dir, vals),
        "tabA9_drop": drop_tests(args.drop_dir, args.drop_probe_dir, args.overfit, vals),
    }
    for name, body in tables.items():
        (args.out_dir / f"{name}.tex").write_text(f"% generated by scripts/paper/final_tables.py; do not edit\n{body}")
    final_runs(args.elm_dir, args.leakage_dir, args.ext_final_dir, vals)
    report_checks(args.ext_final_dir, args.lmeval_dir, args.qa_dir, vals)
    vals.write(args.values)
    print(f"wrote {len(tables)} tables to {args.out_dir} and {len(vals.rows)} values to {args.values}")


if __name__ == "__main__":
    main()
