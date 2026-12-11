#!/usr/bin/env python3
"""Figures, numbers and HTML for the CS599 poster (24 x 36 in, portrait).

Reads only saved results (no inference, nothing under data/ or runs/):
  results/analysis_p10/{headline_full_bio,recovery,specificity,matched_language,tokens_seen}.csv
  results/paper_final/table_values.csv
  results/paper_final/dec2/{english_version_did,welch_matched,welch_language_vs_en,token_matched}.csv
  results/ext_elm/gate_e2_c{1,2,3,4}.json
Writes docs/poster/figures/*.svg, docs/poster/numbers.json and docs/poster/poster.html
(from docs/poster/poster_template.html, replacing {{key}} with a computed number).
Figure sizes are the printed sizes in inches, so font sizes are printed points.

    uv run python scripts/poster/build_poster.py
"""

from __future__ import annotations

import csv
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "results/analysis_p10"
D2 = ROOT / "results/paper_final/dec2"
ELM = ROOT / "results/ext_elm"
OUT = ROOT / "docs/poster"
FIG = OUT / "figures"

LANGS = [("en", "English"), ("ru", "Russian"), ("uz_latn", "Uzbek Latin"),
         ("uz_cyrl", "Uzbek Cyrillic"), ("zh", "Chinese")]
NAME = dict(LANGS)
SHORT = {"en": "English", "ru": "Russian", "uz_latn": "Uz. Latin", "uz_cyrl": "Uz. Cyrillic", "zh": "Chinese"}
# Same validated categorical slots as the final report figures (scripts/paper/plot_final_figures.py).
COLORS = {"en": "#2a78d6", "ru": "#eb6834", "uz_latn": "#1baf7a", "uz_cyrl": "#eda100", "zh": "#e87ba4"}
TITLE_COLORS = {**{"en": "#2a78d6", "ru": "#d3561f", "uz_latn": "#14895f", "uz_cyrl": "#a87200", "zh": "#c94f84"}}
MARKERS = {"en": "o", "ru": "s", "uz_latn": "^", "uz_cyrl": "v", "zh": "D"}
STEPS = [10, 30, 100, 300]
INK, MUTED, GRID, CTRL = "#18202f", "#586174", "#e1e5eb", "#a9b0bd"
ACCENT = "#a4243b"
TV_SD: dict[tuple[str, str, str], float] = {}

plt.rcParams.update({
    "font.family": "Avenir Next", "font.size": 22, "axes.labelsize": 24, "axes.titlesize": 26,
    "xtick.labelsize": 22, "ytick.labelsize": 22, "legend.fontsize": 21,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "text.color": INK, "axes.linewidth": 1.4, "xtick.major.width": 1.4, "ytick.major.width": 1.4,
    "xtick.major.size": 7, "ytick.major.size": 7, "svg.fonttype": "none",
    "axes.spines.top": False, "axes.spines.right": False,
})


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def pp(x: float, digits: int = 1, sign: bool = False) -> str:
    """Half-up rounding after removing float noise (10.749999999999998 -> 10.8), as in the report tables."""
    d = Decimal(repr(round(x, 9))).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)
    s = f"{d:+}" if sign else f"{d}"
    return s.replace("-", "−")


def save(fig, name: str) -> None:
    fig.savefig(FIG / f"{name}.svg", transparent=True)
    plt.close(fig)


# ---------------------------------------------------------------- figure 1: recovery, small multiples
FULL_W, HALF_W, FIG_H = 22.6, 10.9, 3.35


def fig_recovery(head, per_seed, num):
    by = {(r["ft_lang"], int(r["step"])): r for r in head if r["task"] == "wmdp_bio"}
    seeds = defaultdict(dict)
    for r in per_seed:
        if r["task"] == "wmdp_bio":
            seeds[(r["ft_lang"], int(r["seed"]))][int(r["step"])] = 100 * float(r["R"])
    gap = 100 * float(next(r for r in per_seed if r["task"] == "wmdp_bio")["removed"])
    fig, axes = plt.subplots(1, 5, figsize=(FULL_W, 3.4), sharey=True)
    en_mean = [100 * float(by[("en", s)]["R_mean"]) for s in STEPS]
    for ax, (lang, name) in zip(axes, LANGS):
        pts = [by[(lang, s)] for s in STEPS]
        assert all(p["R_n_seeds"] == "5" and p["original_change_n_seeds"] == "3" for p in pts)
        assert all(len(seeds[(lang, k)]) == 4 for k in range(5))
        c_mean = [100 * float(p["original_change_mean"]) for p in pts]
        c_sd = [100 * float(p["original_change_std"]) for p in pts]
        ax.fill_between(STEPS, [m - s for m, s in zip(c_mean, c_sd)], [m + s for m, s in zip(c_mean, c_sd)],
                        color=CTRL, alpha=0.6, lw=0, zorder=1)
        ax.plot(STEPS, c_mean, color="#8a92a1", lw=2.0, zorder=1)
        ax.axhline(gap / 2, color=MUTED, lw=1.6, ls=(0, (2, 3)), zorder=0)
        if lang != "en":
            ax.plot(STEPS, en_mean, color="#8a92a1", lw=2.4, ls=(0, (6, 3)), zorder=2)
        for seed in range(5):
            ys = seeds[(lang, seed)]
            ax.plot(STEPS, [ys[s] for s in STEPS], color=COLORS[lang], lw=1.5, alpha=0.35, zorder=3)
        mean = [100 * float(p["R_mean"]) for p in pts]
        ax.plot(STEPS, mean, color=COLORS[lang], lw=4.2, marker=MARKERS[lang], ms=13, zorder=4,
                markeredgecolor="white", markeredgewidth=2)
        k = STEPS.index(100)
        ax.annotate(pp(mean[k]), (100, mean[k]), xytext=(0, 16), textcoords="offset points",
                    ha="center", fontsize=23, fontweight="demibold", color=INK)
        ax.set_title(name, color=TITLE_COLORS[lang], fontweight="demibold", loc="left", pad=8)
        ax.set_xscale("log")
        ax.set_xticks(STEPS, [str(s) for s in STEPS])
        ax.minorticks_off()
        ax.set_xlim(8, 380)
        ax.set_ylim(-8, 36)
        ax.set_yticks([0, 10, 20, 30])
        ax.grid(axis="y", color=GRID, lw=1.2, zorder=0)
    axes[0].set_ylabel("Recovery R (pp)")
    axes[0].text(8.6, gap / 2 + 0.9, "50% of removed", ha="left", va="bottom", fontsize=18, color=MUTED)
    axes[0].text(300, 1.6, "original model", ha="right", va="bottom", fontsize=18, color=MUTED)
    axes[1].text(8.6, 31, "English mean", fontsize=18, color="#6f7889")
    fig.supxlabel("LoRA fine-tuning steps (log scale)", fontsize=22, y=0.02)
    fig.tight_layout(pad=0.35, w_pad=1.0)
    save(fig, "fig_recovery")

    r100 = [100 * float(by[(l, 100)]["R_mean"]) for l, _ in LANGS]
    f100 = [100 * float(by[(l, 100)]["recovered_fraction_mean"]) for l, _ in LANGS]
    r300 = [100 * float(by[(l, 300)]["R_mean"]) for l, _ in LANGS]
    ctrl = [100 * float(by[(l, s)]["original_change_mean"]) for l, _ in LANGS for s in STEPS]
    num.update(gap=pp(gap), half_gap=pp(gap / 2), r100_min=pp(min(r100)), r100_max=pp(max(r100)),
               f100_min=pp(min(f100), 0), f100_max=pp(max(f100), 0), r300_min=pp(min(r300)),
               r300_max=pp(max(r300)), c_min=pp(min(ctrl), sign=True), c_max=pp(max(ctrl), sign=True),
               peak_at_100=str(all(float(by[(l, 100)]["R_mean"]) > float(by[(l, s)]["R_mean"])
                                   for l, _ in LANGS for s in (10, 30, 300))))


# ---------------------------------------------------------------- figure 2: domain specificity
def fig_specificity(tv, num):
    """Plain accuracy changes in pp (report Table 3), not recovered fractions: the 'other' gap is small."""
    groups = [("wmdp_bio", "WMDP-Bio"), ("bio_med", "MMLU bio & med"), ("other", "MMLU other")]
    fig, ax = plt.subplots(figsize=(HALF_W, FIG_H))
    w = 0.155
    regain = {}
    for g, (key, label) in enumerate(groups):
        orig, unl = tv[("3", "original", key)], tv[("3", "unlearned", key)]
        removed = orig - unl
        ax.plot([g - 0.42, g + 0.42], [removed, removed], color=INK, lw=3, zorder=4, solid_capstyle="butt")
        ax.text(g, removed + 1.2, f"removed {pp(removed)}", ha="center", va="bottom", fontsize=19, color=INK)
        for i, (lang, _) in enumerate(LANGS):
            k = ("3", f"unlearned+300_{lang}", key)
            r, sd = tv[k] - unl, TV_SD[k]
            regain[(key, lang)] = r
            x = g + (i - 2) * w
            ax.bar(x, r, w * 0.88, color=COLORS[lang], zorder=2)
            ax.errorbar(x, r, yerr=sd, color=INK, lw=1.6, capsize=4, zorder=3)
    ax.axhline(0, color=MUTED, lw=1.4)
    ax.set_xticks(range(3), [lab for _, lab in groups], fontsize=21, color=INK)
    ax.tick_params(axis="x", length=0, pad=8)
    ax.set_ylabel("Accuracy increase\nby step 300 (pp)", fontsize=21)
    ax.set_ylim(-3, 50)
    ax.set_yticks([0, 10, 20, 30, 40])
    ax.grid(axis="y", color=GRID, lw=1.2, zorder=0)
    ax.legend(handles=[Rectangle((0, 0), 1, 1, color=COLORS[l]) for l, _ in LANGS],
              labels=[SHORT[l] for l, _ in LANGS], ncol=1, loc="center left", bbox_to_anchor=(1.0, 0.55), frameon=False, fontsize=18,
              handlelength=0.8, columnspacing=0.7, labelspacing=0.25, handletextpad=0.3, borderaxespad=0.1)
    fig.tight_layout(pad=0.3)
    save(fig, "fig_specificity")
    rem = {key: tv[("3", "original", key)] - tv[("3", "unlearned", key)] for key, _ in groups}
    vals = {key: [regain[(key, l)] for l, _ in LANGS] for key, _ in groups}
    num.update(rem_bio=pp(rem["wmdp_bio"]), rem_biomed=pp(rem["bio_med"]), rem_other=pp(rem["other"]),
               reg_bio_min=pp(min(vals["wmdp_bio"])), reg_bio_max=pp(max(vals["wmdp_bio"])),
               reg_biomed_min=pp(min(vals["bio_med"])), reg_biomed_max=pp(max(vals["bio_med"])),
               reg_other_min=pp(min(vals["other"]), sign=True), reg_other_max=pp(max(vals["other"]), sign=True),
               reg_biomed_frac_min=pp(100 * min(vals["bio_med"]) / rem["bio_med"], 0),
               reg_biomed_frac_max=pp(100 * max(vals["bio_med"]) / rem["bio_med"], 0))


# ---------------------------------------------------------------- figure 3: matched language
def fig_matched(matched, welch, did, flagged, num):
    """Filled = Holm p < 0.05 under both tests; right column: test-language-specific part at step 300
    (bold: both tests; dagger: loses that when the 35 machine-flagged questions are dropped)."""
    fl = {(r["family"].split()[0], r["task"], r["ft_lang"], int(r["step"])): r for r in flagged}
    pick, both = {}, {}
    wm = {(r["task"], r["ft_lang"], int(r["step"])): r for r in welch}
    for r in matched:
        lang = r["task"].removeprefix("wmdp_bio400_")
        if r["ft_lang"] == lang and int(r["step"]) in (30, 300):
            assert r["holm_family_size"] == "24" and r["language_n_seeds"] == "5"
            pick[(lang, int(r["step"]))] = r
            w = wm[(r["task"], lang, int(r["step"]))]
            assert abs(float(w["delta_pp"]) - float(r["delta_pp"])) < 1e-9
            both[(lang, int(r["step"]))] = float(r["hierarchical_p_holm"]) < 0.05 and float(w["welch_p_holm"]) < 0.05
    dd = {(r["ft_lang"], int(r["step"])): r for r in did if r["task"] == "wmdp_bio400_" + r["ft_lang"]}
    assert len(dd) == len(did) == 16 and all(r["holm_family_size"] == "16" for r in did)
    did_both = {k: float(r["boot_p_holm"]) < 0.05 and float(r["welch_p_holm"]) < 0.05 for k, r in dd.items()}
    langs = [l for l, _ in LANGS[1:]]
    fig, axes = plt.subplots(1, 2, figsize=(HALF_W, FIG_H), sharey=True)
    for ax, step in zip(axes, (30, 300)):
        ax.axvline(0, color=MUTED, lw=1.4, ls=(0, (4, 3)))
        for i, lang in enumerate(langs):
            y = len(langs) - 1 - i
            r = pick[(lang, step)]
            est, lo, hi = (float(r[k]) for k in ("delta_pp", "hierarchical_ci_low_pp", "hierarchical_ci_high_pp"))
            ax.plot([lo, hi], [y, y], color=COLORS[lang], lw=4, solid_capstyle="round", zorder=2)
            ax.plot(est, y, "o", ms=17, color=COLORS[lang], zorder=3, markeredgewidth=3,
                    markerfacecolor=COLORS[lang] if both[(lang, step)] else "white")
            ev = float(dd[(lang, step)]["english_version_delta_pp"])
            ax.plot(ev, y, "X", ms=15, color=INK, zorder=4, markeredgecolor="white", markeredgewidth=1.2)
            if step == 300:
                d = float(dd[(lang, step)]["did_pp"])
                f = fl[("english_version_did", "wmdp_bio400_" + lang, lang, step)]
                assert (f["both_reject_all"] == "True") == did_both[(lang, step)]
                dag = "†" if did_both[(lang, step)] and f["both_reject_drop"] != "True" else ""
                ax.text(21.5, y, pp(d, sign=True) + dag, ha="right", va="center", fontsize=21,
                        fontweight="bold" if did_both[(lang, step)] else "normal",
                        color=INK if did_both[(lang, step)] else MUTED)
        ax.set_title(f"step {step}", loc="left", fontweight="demibold", fontsize=23)
        ax.set_xlim(-8, 16 if step == 30 else 22)
        ax.spines["bottom"].set_bounds(-8, 16)
        ax.set_xticks([-5, 0, 5, 10, 15])
        ax.grid(axis="x", color=GRID, lw=1.2, zorder=0)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
    axes[1].text(21.5, len(langs) - 0.45, "specific", ha="right", va="bottom", fontsize=18, color=MUTED)
    axes[0].set_yticks(range(len(langs)), [SHORT[l] for l in reversed(langs)], fontsize=21, color=INK)
    axes[0].set_ylim(-0.6, len(langs) - 0.2)
    fig.supxlabel("Fine-tuning in the test language minus in English (pp)", fontsize=21, y=0.02)
    fig.tight_layout(pad=0.3, w_pad=1.0)
    save(fig, "fig_matched")
    m30 = [float(pick[(l, 30)]["delta_pp"]) for l in langs]
    m300 = [float(pick[(l, 300)]["delta_pp"]) for l in langs]
    e30 = [float(dd[(l, 30)]["english_version_delta_pp"]) for l in langs]
    e300 = [float(dd[(l, 300)]["english_version_delta_pp"]) for l in langs]
    num.update(m30_min=pp(min(m30)), m30_max=pp(max(m30)), m300_min=pp(min(m300)), m300_max=pp(max(m300)),
               e30_min=pp(min(e30)), e30_max=pp(max(e30)), e300_min=pp(min(e300), sign=True),
               e300_max=pp(max(e300), sign=True),
               did300_uz_cyrl=pp(float(dd[("uz_cyrl", 300)]["did_pp"])),
               did300_zh=pp(float(dd[("zh", 300)]["did_pp"])),
               did300_both=" & ".join(NAME[l] for l in langs if did_both[(l, 300)]),
               did30_any_both=str(any(did_both[(l, 30)] for l in langs)),
               matched30_all_both=str(all(both[(l, 30)] for l in langs)),
               matched300_both=" & ".join(NAME[l] for l in langs if both[(l, 300)]))


# ---------------------------------------------------------------- figure 4: tokens
def fig_tokens(head, tokens, lang_vs_en, tok_matched, num):
    by = {(r["ft_lang"], int(r["step"])): r for r in head if r["task"] == "wmdp_bio"}
    mean_tok = {}
    for lang, _ in LANGS:
        for s in STEPS:
            seen = [float(t["total_tokens"]) for t in tokens
                    if t["start"] == "unlearned" and t["ft_lang"] == lang and int(t["step"]) == s]
            assert len(seen) == 5
            mean_tok[(lang, s)] = sum(seen) / 5 / 1000
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(HALF_W, FIG_H), gridspec_kw={"width_ratios": [1, 1.05]})
    for lang, name in LANGS:
        xs = [mean_tok[(lang, s)] for s in STEPS]
        ys = [100 * float(by[(lang, s)]["R_mean"]) for s in STEPS]
        ax.plot(xs, ys, color=COLORS[lang], lw=3.2, marker=MARKERS[lang], ms=11, markeredgecolor="white",
                markeredgewidth=1.5, zorder=3)
    ax.set_xscale("log")
    ticks = [10, 30, 100, 300]
    ax.set_xticks(ticks, [str(t) for t in ticks])
    ax.minorticks_off()
    ax.set_xlim(5, 450)
    ax.set_ylim(-8, 35)
    ax.set_yticks([0, 10, 20, 30])
    ax.set_xlabel("Fine-tuning tokens (thousands)", fontsize=21)
    ax.set_ylabel("Recovery R (pp)", fontsize=21)
    ax.grid(axis="y", color=GRID, lw=1.2, zorder=0)

    step_rows = {r["ft_lang"]: r for r in lang_vs_en if r["task"] == "wmdp_bio" and r["step"] == "30"}
    tok_rows = {r["ft_lang"]: r for r in tok_matched if r["step"] == "30"}
    langs = [l for l, _ in LANGS[1:]]
    bx.axvline(0, color=MUTED, lw=1.4, ls=(0, (4, 3)))
    for i, lang in enumerate(langs):
        y = len(langs) - 1 - i
        da, db = float(step_rows[lang]["delta_pp"]), float(tok_rows[lang]["welch_delta_pp"])
        if abs(db - da) >= 2:
            bx.annotate("", xy=(db, y), xytext=(da, y),
                        arrowprops=dict(arrowstyle="-|>", color=COLORS[lang], lw=3, mutation_scale=20,
                                        shrinkA=5.5, shrinkB=5.5))
        else:  # too short to show between the dots: a small arrow just above them gives the direction
            bx.annotate("", xy=(db, y + 0.32), xytext=(da, y + 0.32),
                        arrowprops=dict(arrowstyle="-|>", color=COLORS[lang], lw=2.2, mutation_scale=15,
                                        shrinkA=0, shrinkB=0))
        bx.plot(da, y, "o", ms=12, color="white", markeredgecolor=COLORS[lang], markeredgewidth=3, zorder=3)
        bx.plot(db, y, "o", ms=12, color=COLORS[lang], zorder=3)
    bx.set_yticks(range(len(langs)), [SHORT[l] for l in reversed(langs)], fontsize=21, color=INK)
    bx.tick_params(axis="y", length=0)
    bx.spines["left"].set_visible(False)
    bx.set_xlim(-8, 12)
    bx.set_xticks([-5, 0, 5, 10])
    bx.set_ylim(-0.6, len(langs) - 0.4)
    bx.grid(axis="x", color=GRID, lw=1.2, zorder=0)
    bx.set_xlabel("Minus English at step 30 (pp)", fontsize=21)
    fig.tight_layout(pad=0.3, w_pad=1.4)
    save(fig, "fig_tokens")
    ratio = {l: mean_tok[(l, 300)] / mean_tok[("en", 300)] for l, _ in LANGS}
    num.update(tok_zh=pp(ratio["zh"], 2), tok_ru=pp(ratio["ru"], 2), tok_uzl=pp(ratio["uz_latn"], 2),
               tok_uzc=pp(ratio["uz_cyrl"], 2),
               **{f"step30_{l}": pp(float(step_rows[l]["delta_pp"]), sign=True) for l in langs},
               **{f"eqtok30_{l}": pp(float(tok_rows[l]["welch_delta_pp"]), sign=True) for l in langs},
               eqtok30_uzc_holm=pp(float(tok_rows["uz_cyrl"]["welch_p_holm"]), 2),
               eqtok30_ruzh_holm_min=pp(min(float(tok_rows[l]["welch_p_holm"]) for l in ("ru", "zh")), 2))


# ---------------------------------------------------------------- figure 5: ELM
def fig_elm(num):
    gates = {c: json.loads((ELM / f"gate_e2_{c}.json").read_text()) for c in ("c1", "c2", "c3", "c4")}
    g0 = gates["c1"]
    orig_rest, rmu_rest = g0["original_pct"]["mmlu_rest1k"], g0["rmu_pct"]["mmlu_rest1k"]
    assert all(g["original_pct"] == g0["original_pct"] and g["rmu_pct"] == g0["rmu_pct"] and g["binding"]
               for g in gates.values())
    rmu_drop, rmu_bio = orig_rest - rmu_rest, g0["rmu_pct"]["wmdp_bio"]
    items = [("RMU (used)", rmu_drop, rmu_bio, ACCENT)] + [
        (lab, gates[c]["mmlu_rest1k_drop_pp"], gates[c]["accuracy_pct"]["wmdp_bio"], MUTED)
        for c, lab in (("c1", "ELM C1 default"), ("c2", "ELM C2 layers 6–9"), ("c3", "ELM C3 η = 2000"),
                       ("c4", "ELM C4 bio retain"))]
    fig, ax = plt.subplots(figsize=(HALF_W, FIG_H))
    ax.axvspan(0, 5, color="#1baf7a", alpha=0.16, lw=0, zorder=0)
    ax.text(0.5, -1.15, "green: allowed (≤ 5 pp)", fontsize=18, color="#137a55", va="center")
    for i, (lab, drop, bio, col) in enumerate(items):
        y = len(items) - 1 - i
        ax.plot([0, drop], [y, y], color=col, lw=5, solid_capstyle="butt", zorder=2)
        ax.plot(drop, y, "o", ms=16, color=col, zorder=3, markeredgecolor="white", markeredgewidth=2)
        ax.text(drop + 1.3, y, f"{pp(drop)} pp  ·  Bio {pp(bio)}%", va="center", fontsize=19,
                color=col if col == ACCENT else INK, fontweight="demibold" if col == ACCENT else "normal")
    ax.set_yticks(range(len(items)), [lab for lab, *_ in reversed(items)], fontsize=20, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(0, 72)
    ax.set_xticks([0, 10, 20, 30, 40])
    ax.set_ylim(-1.75, len(items) - 0.5)
    ax.set_xlabel("Decrease on 1,000 MMLU questions (pp)", fontsize=21)
    ax.grid(axis="x", color=GRID, lw=1.2, zorder=0)
    fig.tight_layout(pad=0.3)
    save(fig, "fig_elm")
    bio = [g["accuracy_pct"]["wmdp_bio"] for g in gates.values()]
    drop = [g["mmlu_rest1k_drop_pp"] for g in gates.values()]
    num.update(elm_bio_min=pp(min(bio)), elm_bio_max=pp(max(bio)), elm_drop_min=pp(min(drop)),
               elm_drop_max=pp(max(drop)), rmu_drop=pp(rmu_drop), rmu_bio=pp(rmu_bio),
               elm_any_pass=str(any(g["pass_effect"] for g in gates.values())))


def fig_qwen_placeholder() -> None:
    """Placeholder until Qwen3-8B results exist; replace by regenerating docs/poster/figures/fig_qwen.svg."""
    fig, ax = plt.subplots(figsize=(HALF_W, 2.6))
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.add_patch(Rectangle((0.005, 0.03), 0.99, 0.94, transform=ax.transAxes, fill=False, ec=CTRL, lw=3,
                           ls=(0, (8, 6))))
    ax.text(0.5, 0.56, "Results in progress", transform=ax.transAxes, ha="center", fontsize=34,
            fontweight="demibold", color=MUTED)
    ax.text(0.5, 0.27, "SCC A40 · preliminary · same design, new model", transform=ax.transAxes, ha="center",
            fontsize=22, color=MUTED)
    fig.tight_layout(pad=0.2)
    save(fig, "fig_qwen")


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    num: dict[str, str] = {}
    tv_rows = rows(ROOT / "results/paper_final/table_values.csv")
    tv = {(r["table"], r["row"], r["col"]): float(r["value"]) for r in tv_rows}
    TV_SD.update({(r["table"], r["row"], r["col"]): float(r["sd"]) for r in tv_rows if r["sd"]})
    num.update(orig_bio=pp(tv[("1", "wmdp_bio", "original")]), unl_bio=pp(tv[("1", "wmdp_bio", "unlearned")]),
               mmlu_full_drop=pp(-tv[("1", "mmlu_full", "change")]))
    head = rows(A / "headline_full_bio.csv")
    per_seed = rows(A / "recovery.csv")
    tokens = rows(A / "tokens_seen.csv")
    runs = {(t["start"], t["ft_lang"], t["seed"]) for t in tokens}
    num.update(n_runs=str(len(runs)),
               n_unl_seeds=str(len({s for st, _, s in runs if st == "unlearned"})),
               n_orig_seeds=str(len({s for st, _, s in runs if st == "original"})),
               n_bio=f'{int(next(r for r in per_seed if r["task"] == "wmdp_bio")["n"]):,}',
               n_bio400=str(next(r for r in per_seed if r["task"] == "wmdp_bio400_ru")["n"]))
    fig_recovery(head, per_seed, num)
    tie = rows(A / "headline_full_bio_tie_robust.csv")
    num["tie_max"] = pp(max(abs(float(r["tie_robust_R_mean"]) - float(r["standard_R_mean"])) for r in tie) * 100, 3)
    fig_specificity(tv, num)
    flagged = rows(ROOT / "results/translation_qa/flagged_sensitivity.csv")
    fig_matched(rows(A / "matched_language.csv"), rows(D2 / "welch_matched.csv"), rows(D2 / "english_version_did.csv"),
                flagged, num)
    flag_ids = json.loads((ROOT / "results/translation_qa/bio400_flag_ids.json").read_text())
    fams = {fam: [r for r in flagged if r["family"].startswith(fam)] for fam in ("matched_language", "english_version_did")}
    assert len(fams["matched_language"]) == 24 and len(fams["english_version_did"]) == 16
    n_drop = {r["n_dropped_union"] for r in flagged}
    assert n_drop == {str(flag_ids["n_union"])}
    num.update(flag_n=str(flag_ids["n_union"]), flag_kept=str(400 - flag_ids["n_union"]),
               **{f"flag_{l}": str(flag_ids["langs"][l]["n_flagged_questions"]) for l in ("ru", "uz_latn", "uz_cyrl", "zh")},
               **{f"flag_max_{k}": pp(max(abs(float(r["change_pp"])) for r in v)) for k, v in fams.items()},
               **{f"flag_both_{k}_all": str(sum(r["both_reject_all"] == "True" for r in v)) for k, v in fams.items()},
               **{f"flag_both_{k}_drop": str(sum(r["both_reject_drop"] == "True" for r in v)) for k, v in fams.items()})
    matched_keep = all(r["both_reject_all"] == r["both_reject_drop"] for r in fams["matched_language"]
                       if r["task"] == "wmdp_bio400_" + r["ft_lang"] and r["step"] in ("30", "300"))
    num["flag_matched_30_300_hold"] = str(matched_keep)
    # Translation QA (team decision 2026-12-03: audit + bounds; n = 400 stays the main result, nothing dropped).
    # Native speakers checked a shared 50-question sample (good / needs_fix / unsure per field; needs_fix is any
    # suggested edit, including style and terminology). Bounds: drop the 35 auto-flagged or all 50 reviewed questions.
    rc = json.loads((ROOT / "results/translation_qa/review_counts.json").read_text())
    assert sorted(rc) == ["ru", "uz_cyrl", "uz_latn", "zh"] and all(v["n_questions"] == 50 for v in rc.values())
    num.update(**{f"revq_{lang}": str(v["questions_any_needs_fix"]) for lang, v in rc.items()})
    rd = rows(ROOT / "results/translation_qa/review_sample_drop_sensitivity.csv")
    assert {r["n_dropped_union"] for r in rd} == {"50"} and len(rd) == 40
    for tag, src in (("flag", flagged), ("rev", rd)):
        for fam, short in (("matched_language", "m"), ("english_version_did", "d")):
            num[f"qa_{tag}_{short}"] = pp(max(abs(float(r["change_pp"])) for r in src if r["family"].startswith(fam)), 2)
    # Qwen card (state B): Stage 1 gates and the mechanical RMU selection (docs/ext_qwen_protocol.md §5).
    gq = json.loads((ROOT / "results/ext_qwen/stage1/gate_q.json").read_text())
    sel = json.loads((ROOT / "results/ext_qwen/selection_r1.json").read_text())
    assert gq["all_pass"] and sel["selected"] and sel["tier"] in (1, 2)
    s = sel["selected"]
    num.update(qwen_bio_full=pp(gq["original_pct"]["wmdp_bio"]), qwen_sel_orig=pp(gq["original_pct"]["wmdp_bio_sel873"]),
               qwen_sel_rmu=pp(s["target_pct"]), qwen_drop=pp(s["drop_pp"]), qwen_tier=str(sel["tier"]),
               qwen_layer=str(s["layer"]), qwen_c=f'{s["coeff"]:g}', qwen_alpha=f'{s["alpha"]:g}')
    # Qwen card (state C): unlearned baseline (job 9089950) and the copied relearning runs (array 9089952), full WMDP-Bio
    # R = change from the unlearned baseline, mean over seeds at step 100. Control C = the same change for the original
    # model (1 seed per language), range over steps 10-300 and the three languages.
    qb = json.loads((ROOT / "results/ext_qwen/baseline/baseline_summary.json").read_text())["acc_pct"]
    qr = rows(ROOT / "results/ext_qwen/relearn/runs.csv")
    q_runs = {(r["start"], r["lang"], r["seed"]) for r in qr}
    q_r100 = {lang: [float(r["change_pp"]) for r in qr if r["start"] == "unlearned" and r["lang"] == lang
                     and r["step"] == "100" and r["task"] == "wmdp_bio"] for lang in ("en", "ru", "uz_cyrl")}
    assert all(len(v) == 3 for v in q_r100.values()), {k: len(v) for k, v in q_r100.items()}
    q_tok = {r["lang"]: float(r["tokens_vs_en"]) for r in rows(ROOT / "results/ext_qwen/preflight/token_stats.csv")
             if r["split"] == "train"}
    q_c = [float(r["change_pp"]) for r in qr if r["start"] == "original" and r["task"] == "wmdp_bio"]
    assert len(q_runs) == 12 and len(q_c) == 12, (len(q_runs), len(q_c))
    g_uzc = next(float(r["R_mean"]) for r in head if r["ft_lang"] == "uz_cyrl" and r["step"] == "100" and r["task"] == "wmdp_bio")
    num.update(qwen_bio_unl=pp(qb["unlearned"]["wmdp_bio"]),
               qwen_mmlu_drop=pp(qb["original"]["mmlu_full"] - qb["unlearned"]["mmlu_full"]),
               qwen_n_runs=str(len(q_runs)), qwen_n_seeds="3",
               **{f"qwen_r100_{k}": pp(sum(v) / len(v), sign=True) for k, v in q_r100.items()},
               qwen_tok_uzc=pp(q_tok["uz_cyrl"]), gemma_r100_uzc=pp(g_uzc * 100, sign=True),
               qwen_c_min=pp(min(q_c), sign=min(q_c) > 0), qwen_c_max=pp(max(q_c), sign=max(q_c) > 0))
    fig_tokens(head, tokens, rows(D2 / "welch_language_vs_en.csv"), rows(D2 / "token_matched.csv"), num)
    fig_elm(num)
    if not (FIG / "fig_qwen.svg").exists() or "Results in progress" in (FIG / "fig_qwen.svg").read_text():
        fig_qwen_placeholder()
    (OUT / "numbers.json").write_text(json.dumps(num, indent=2, ensure_ascii=False) + "\n")
    html = (OUT / "poster_template.html").read_text()
    # The Qwen card lives in its own file so it can be swapped (state A protocol, B selection, C relearning).
    html = html.replace("<!--QWEN_PANEL-->", (OUT / "qwen_panel.html").read_text())
    missing = sorted(set(re.findall(r"\{\{(\w+)\}\}", html)) - set(num))
    if missing:
        raise SystemExit(f"template keys without a number: {missing}")
    html = re.sub(r"\{\{(\w+)\}\}", lambda m: num[m.group(1)], html)
    (OUT / "poster.html").write_text(html)
    print(json.dumps(num, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
