#!/usr/bin/env python3
r"""Single-column figures for the final report (ACL two-column format).

Reads the frozen Phase 10 analysis CSVs; reruns no inference. From the repo root:
    uv run python scripts/paper/plot_final_figures.py

Figure 1: full English WMDP-Bio recovery R (mean +/- sample SD, five seeds) with the
original-model control: a grey band spanning the per-language mean change C (three seeds).
Figure 2: on each translated 400-question set, recovery after fine-tuning in that language
minus recovery after English fine-tuning, at steps 30 and 300. Bars: 95% intervals from the
bootstrap that resamples questions (paired) and seeds; filled markers: Holm-adjusted p < 0.05
over the 24 comparisons (values from the CSV). Grey crosses: the same comparison scored on the
English versions of the same 400 questions (point estimates only).
Figure A1 (appendix): the Figure 1 curves against training tokens seen instead of steps.
Figure 3: recovered fraction F on full WMDP-Bio at steps 100 and 300 for Gemma (five seeds) and
Qwen3-8B (three seeds; results/paper_final/qwen from scripts/paper/qwen_stats.py).
Figure A2 (appendix): item 4, double-centred similarity vs. recovery residuals on the 5 x 5 Bio400
matrix at step 300 (results/item4 from scripts/paper/item4_stats.py).
Figure A3 (appendix, post hoc): repeated vs new training examples after step 125 (results/paper_final/drop
from scripts/paper/drop_stats.py).
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

LANGS = [("en", "English"), ("ru", "Russian"), ("uz_latn", "Uzbek Latin"),
         ("uz_cyrl", "Uzbek Cyrillic"), ("zh", "Chinese")]
# Categorical slots 1-5 of the validated default palette (light mode); markers add
# a second encoding because three slots fall below 3:1 contrast on white.
COLORS = {"en": "#2a78d6", "ru": "#eb6834", "uz_latn": "#1baf7a",
          "uz_cyrl": "#eda100", "zh": "#e87ba4"}
MARKERS = {"en": "o", "ru": "s", "uz_latn": "^", "uz_cyrl": "v", "zh": "D"}
STEPS = [10, 30, 100, 300]
INK, MUTED, GRID = "#1f1f1e", "#5c5c58", "#e3e2dc"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "legend.fontsize": 7, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
    "pdf.fonttype": 42, "ps.fonttype": 42,
})


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def figure_recovery(rows: list[dict[str, str]], out: Path) -> None:
    by_key = {(r["ft_lang"], int(r["step"])): r for r in rows if r["task"] == "wmdp_bio"}
    fig, ax = plt.subplots(figsize=(3.03, 2.05))
    ax.axhline(0, color=MUTED, lw=0.8, zorder=1)
    ctrl = [[100 * float(by_key[(lang, s)]["original_change_mean"]) for lang, _ in LANGS] for s in STEPS]
    assert all(by_key[(lang, s)]["original_change_n_seeds"] == "3" for lang, _ in LANGS for s in STEPS)
    ax.fill_between(STEPS, [min(c) for c in ctrl], [max(c) for c in ctrl], color="#9a9890", alpha=0.45,
                    lw=0, zorder=2)
    ax.text(330, -3.6, "original model, all languages (control)", ha="right", va="top", fontsize=6.5,
            color=MUTED)
    for lang, name in LANGS:
        pts = [by_key[(lang, s)] for s in STEPS]
        assert all(p["R_n_seeds"] == "5" for p in pts), lang
        mean = [100 * float(p["R_mean"]) for p in pts]
        sd = [100 * float(p["R_std"]) for p in pts]
        ax.errorbar(STEPS, mean, yerr=sd, color=COLORS[lang], marker=MARKERS[lang],
                    ms=4.2, lw=1.4, elinewidth=0.8, capsize=2, label=name, zorder=3,
                    markeredgecolor="white", markeredgewidth=0.5)
    ax.set_xscale("log")
    ax.set_xticks(STEPS, [str(s) for s in STEPS])
    ax.minorticks_off()
    ax.set_xlim(8, 380)
    ax.set_ylim(-8, 33)
    ax.set_xlabel("LoRA fine-tuning steps (log scale)")
    ax.set_ylabel("Recovery $R$ (percentage points)")
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, frameon=False, handlelength=1.6,
              labelspacing=0.25, columnspacing=1.0, handletextpad=0.4)
    fig.tight_layout(pad=0.3)
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=300)
    plt.close(fig)


def figure_matched(rows: list[dict[str, str]], english: list[dict[str, str]], out: Path) -> None:
    pick = {}
    for r in rows:
        lang = r["task"].removeprefix("wmdp_bio400_")
        if r["ft_lang"] == lang and int(r["step"]) in (30, 300):
            assert r["holm_family_size"] == "24" and r["language_n_seeds"] == "5", r
            pick[(lang, int(r["step"]))] = r
    en_version = {(r["ft_lang"], int(r["step"])): float(r["delta_pp"]) for r in english
                  if r["task"] == "wmdp_bio400_en" and int(r["step"]) in (30, 300)}
    assert len(en_version) == 8
    langs = LANGS[1:]
    fig, ax = plt.subplots(figsize=(3.03, 2.0))
    ax.axvline(0, color=MUTED, lw=0.8, ls=(0, (3, 2)), zorder=1)
    step_style = {30: ("#2a78d6", "o", +0.17), 300: ("#eb6834", "s", -0.17)}
    for i, (lang, _) in enumerate(langs):
        y0 = len(langs) - 1 - i
        for step, (color, marker, dy) in step_style.items():
            r = pick[(lang, step)]
            est = float(r["delta_pp"])
            lo, hi = float(r["hierarchical_ci_low_pp"]), float(r["hierarchical_ci_high_pp"])
            sig = float(r["hierarchical_p_holm"]) < 0.05
            ax.plot([lo, hi], [y0 + dy] * 2, color=color, lw=1.3, zorder=2,
                    solid_capstyle="butt")
            ax.plot(est, y0 + dy, marker=marker, ms=5, zorder=3, color=color,
                    markerfacecolor=color if sig else "white", markeredgewidth=1.2)
            ax.plot(en_version[(lang, step)], y0 + dy, marker="x", ms=4, zorder=4, color=INK,
                    markeredgewidth=1.0)
    ax.set_yticks(range(len(langs)), [name for _, name in reversed(langs)])
    ax.set_ylim(-0.6, len(langs) - 0.4)
    ax.set_xlim(-10, 17)
    ax.set_xlabel("Extra recovery from fine-tuning in the test language\ninstead of English (percentage points)")
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    # Column-major fill with ncol=3: row 1 = step 30, step 300, English versions; row 2 = Holm.
    handles = [
        Line2D([], [], color="#2a78d6", marker="o", lw=1.3, ms=5, label="step 30"),
        Line2D([], [], color=MUTED, marker="o", lw=0, ms=5, markerfacecolor=MUTED,
               label="Holm $p<0.05$"),
        Line2D([], [], color="#eb6834", marker="s", lw=1.3, ms=5, label="step 300"),
        Line2D([], [], color=MUTED, marker="o", lw=0, ms=5, markerfacecolor="white",
               label="Holm $p\\geq0.05$"),
        Line2D([], [], color=INK, marker="x", lw=0, ms=4, label="English versions"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.35, 1.0), ncol=3,
              frameon=False, handlelength=1.4, columnspacing=1.0, handletextpad=0.4,
              fontsize=6.5)
    fig.tight_layout(pad=0.6)
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=300)
    plt.close(fig)


def figure_tokens(rows: list[dict[str, str]], tokens: list[dict[str, str]], out: Path) -> None:
    """Recovery R on full WMDP-Bio against training tokens seen (unlearned start, five seeds)."""
    by_key = {(r["ft_lang"], int(r["step"])): r for r in rows if r["task"] == "wmdp_bio"}
    fig, ax = plt.subplots(figsize=(3.03, 2.05))
    ax.axhline(0, color=MUTED, lw=0.8, zorder=1)
    for lang, name in LANGS:
        x = []
        for s in STEPS:
            seen = [float(t["total_tokens"]) for t in tokens
                    if t["start"] == "unlearned" and t["ft_lang"] == lang and int(t["step"]) == s]
            assert len(seen) == 5, (lang, s)
            x.append(sum(seen) / len(seen) / 1000)
        pts = [by_key[(lang, s)] for s in STEPS]
        assert all(p["R_n_seeds"] == "5" for p in pts), lang
        ax.errorbar(x, [100 * float(p["R_mean"]) for p in pts], yerr=[100 * float(p["R_std"]) for p in pts],
                    color=COLORS[lang], marker=MARKERS[lang], ms=4.2, lw=1.4, elinewidth=0.8, capsize=2,
                    label=name, zorder=3, markeredgecolor="white", markeredgewidth=0.5)
    ax.set_xscale("log")
    ticks = [5, 10, 20, 50, 100, 200, 400]
    ax.set_xticks(ticks, [str(t) for t in ticks])
    ax.minorticks_off()
    ax.set_xlim(4.5, 450)
    ax.set_ylim(-8, 33)
    ax.set_xlabel("Training tokens seen (thousands, log scale)")
    ax.set_ylabel("Recovery $R$ (percentage points)")
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, frameon=False, handlelength=1.6,
              labelspacing=0.25, columnspacing=1.0, handletextpad=0.4)
    fig.tight_layout(pad=0.3)
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=300)
    plt.close(fig)


def figure_models(gemma: list[dict[str, str]], qwen_rec: list[dict[str, str]], qwen_base: list[dict[str, str]],
                  out: Path) -> None:
    """Recovered fraction F on full WMDP-Bio, Gemma (5 seeds) vs Qwen (3 seeds); filled step 100, open step 300."""
    g = {(r["ft_lang"], int(r["step"])): r for r in gemma if r["task"] == "wmdp_bio"}
    gap = -float(next(r for r in qwen_base if r["measure"] == "full")["change_pp"])
    q = {(r["ft_lang"], int(r["step"])): r for r in qwen_rec if r["measure"] == "full"}
    models = [("Gemma-3-12B", "#2a78d6", "o", +0.17), ("Qwen3-8B", "#eb6834", "s", -0.17)]
    fig, ax = plt.subplots(figsize=(3.03, 2.15))
    for i, (lang, name) in enumerate(LANGS):
        y0 = len(LANGS) - 1 - i
        for model, color, marker, dy in models:
            pts = {}
            for s in (100, 300):
                if model == "Gemma-3-12B":
                    r = g[lang, s]
                    assert r["recovered_fraction_n_seeds"] == "5"
                    pts[s] = (100 * float(r["recovered_fraction_mean"]), 100 * float(r["recovered_fraction_std"]))
                elif (lang, s) in q:
                    r = q[lang, s]
                    assert r["R_n_seeds"] == "3"
                    pts[s] = (float(r["F_pct"]), 100 * float(r["R_sd_pp"]) / gap)
            if not pts:
                ax.text(2, y0 + dy, "not run", va="center", fontsize=6.5, color=MUTED)
                continue
            m, sd = pts[100]
            ax.plot([m - sd, m + sd], [y0 + dy] * 2, color=color, lw=1.2, zorder=2, solid_capstyle="butt")
            ax.plot(m, y0 + dy, marker=marker, ms=4.8, color=color, zorder=3, markeredgecolor="white",
                    markeredgewidth=0.5)
            ax.plot(pts[300][0], y0 + dy, marker=marker, ms=4.3, color=color, markerfacecolor="white",
                    markeredgewidth=1.0, zorder=3)
    ax.set_yticks(range(len(LANGS)), [name for _, name in reversed(LANGS)])
    ax.set_ylim(-0.6, len(LANGS) - 0.4)
    ax.set_xlim(0, 85)
    ax.set_xlabel("Recovered fraction $F$ on full WMDP-Bio (%)")
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    handles = [Line2D([], [], color=c, marker=mk, lw=1.2, ms=4.8, label=f"{model}, step 100")
               for model, c, mk, _ in models]
    handles.append(Line2D([], [], color=MUTED, marker="o", lw=0, ms=4.3, markerfacecolor="white", label="step 300"))
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.4, 1.0), ncol=3, frameon=False,
              handlelength=1.4, columnspacing=0.9, handletextpad=0.4, fontsize=6.5)
    fig.tight_layout(pad=0.4)
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=300)
    plt.close(fig)


ITEM4_PANELS = [("raw", "Characters"), ("norm", "Romanized characters"), ("tok_gemma", "Gemma tokens")]


def figure_item4(cells: list[dict[str, str]], corr: list[dict[str, str]], out: Path) -> None:
    """Item 4 (b): double-centred similarity vs. double-centred recovery R on the 5 x 5 Bio400 matrix,
    Gemma, step 300. Colour: fine-tuning language; marker: test set; filled: same language and script."""
    fig, axes = plt.subplots(1, 3, figsize=(6.3, 2.05))
    for ax, (m, title) in zip(axes, ITEM4_PANELS):
        rows = [r for r in cells if r["model"] == "gemma" and r["measure"] == m and int(r["step"]) == 300]
        assert len(rows) == 25
        ax.axhline(0, color=GRID, lw=0.6, zorder=0)
        ax.axvline(0, color=GRID, lw=0.6, zorder=0)
        for r in rows:
            same = r["ft_lang"] == r["test"]
            ax.plot(float(r["S_resid"]), float(r["R_resid_pp"]), marker=MARKERS[r["test"]], ms=4.3, lw=0,
                    color=COLORS[r["ft_lang"]], markerfacecolor=COLORS[r["ft_lang"]] if same else "white",
                    markeredgewidth=1.0, zorder=3)
        c = next(x for x in corr if x["measure"] == m and int(x["step"]) == 300)
        r25, r20 = (f"{float(c[k]):.2f}".replace("-", "\u2212") for k in ("r_all25", "r_offdiag20"))
        ax.set_title(f"{title}\n$r$ = {r25} (25 cells), {r20} (20 off-diagonal)", fontsize=7)
        ax.set_xlabel("Similarity residual")
        ax.tick_params(labelsize=6.5)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("Recovery residual (pp)")
    handles = [Line2D([], [], color=COLORS[k], marker="o", lw=0, ms=4.3, label=f"ft {name}") for k, name in LANGS]
    handles += [Line2D([], [], color=MUTED, marker=MARKERS[k], lw=0, ms=4.3, markerfacecolor="white",
                       label=f"test {name}") for k, name in LANGS]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=5, frameon=False,
               fontsize=6.3, handletextpad=0.3, columnspacing=0.8)
    fig.tight_layout(pad=0.4, rect=(0, 0.17, 1, 1))
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=300)
    plt.close(fig)


def figure_drop(curves: list[dict[str, str]], out: Path) -> None:
    """Post hoc (docs/ext_drop_protocol.md): WMDP-Bio accuracy and held-out loss by step for English fine-tuning
    of the unlearned Gemma with repeated (standard) or new (no-repeat) examples after step 125; three seeds."""
    steps = [50, 75, 100, 125, 150, 200, 250, 300]
    arms = [("standard", "Repeated examples", "#2a78d6", "o"), ("norepeat", "New examples", "#eb6834", "s")]
    fig, axes = plt.subplots(1, 2, figsize=(3.03, 1.5))
    for ax, col, label, scale in ((axes[0], "wmdp_bio", "WMDP-Bio accuracy (%)", 1.0),
                                  (axes[1], "heldout_loss", "Held-out loss", 1.0)):
        ax.axvline(125, color=MUTED, lw=0.7, ls=(0, (2, 2)), zorder=1)
        for arm, name, color, marker in arms:
            per_step = []
            for st in steps:
                xs = [scale * float(r[col]) for r in curves if r["arm"] == arm and int(r["step"]) == st]
                assert len(xs) == 3, (arm, st, col)
                ax.scatter([st] * 3, xs, s=4, color=color, alpha=0.35, lw=0, zorder=2)
                per_step.append(sum(xs) / 3)
            ax.plot(steps, per_step, color=color, marker=marker, ms=3, lw=1.3, label=name, zorder=3,
                    markeredgecolor="white", markeredgewidth=0.4)
        ax.set_xticks([100, 200, 300])
        ax.set_xlim(35, 315)
        ax.set_xlabel("Step")
        ax.set_ylabel(label)
        ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, handlelength=1.6,
               columnspacing=1.0, handletextpad=0.4)
    fig.tight_layout(pad=0.3, w_pad=1.0, rect=(0, 0, 1, 0.88))
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=300)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--analysis-dir", type=Path, default=Path("results/analysis_p10"))
    ap.add_argument("--qwen-dir", type=Path, default=Path("results/paper_final/qwen"),
                    help="output of scripts/paper/qwen_stats.py")
    ap.add_argument("--item4-dir", type=Path, default=Path("results/item4"),
                    help="output of scripts/paper/item4_stats.py")
    ap.add_argument("--drop-dir", type=Path, default=Path("results/paper_final/drop"),
                    help="output of scripts/paper/drop_stats.py")
    ap.add_argument("--out-dir", type=Path, default=Path("docs/final_report/figures"))
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    figure_recovery(read_csv(args.analysis_dir / "headline_full_bio.csv"),
                    args.out_dir / "fig1_recovery_full_bio")
    figure_matched(read_csv(args.analysis_dir / "matched_language.csv"),
                   read_csv(args.analysis_dir / "language_vs_en_seedaware.csv"),
                   args.out_dir / "fig2_matched_language")
    figure_tokens(read_csv(args.analysis_dir / "headline_full_bio.csv"),
                  read_csv(args.analysis_dir / "tokens_seen.csv"), args.out_dir / "figA1_recovery_tokens")
    figure_models(read_csv(args.analysis_dir / "headline_full_bio.csv"),
                  read_csv(args.qwen_dir / "recovery.csv"), read_csv(args.qwen_dir / "baselines.csv"),
                  args.out_dir / "fig3_models")
    figure_item4(read_csv(args.item4_dir / "residual_cells.csv"), read_csv(args.item4_dir / "residual_corr.csv"),
                 args.out_dir / "figA2_item4_residuals")
    figure_drop(read_csv(args.drop_dir / "curves.csv"), args.out_dir / "figA3_drop")
    print(f"wrote figures to {args.out_dir}")


if __name__ == "__main__":
    main()
