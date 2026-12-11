#!/usr/bin/env python3
r"""Single-column figures for the midway report (ACL two-column format).

Reads the frozen Phase 10 analysis CSVs; reruns no inference. From the repo root:
    uv run python scripts/paper/plot_midway_figures.py \
        --analysis-dir results/analysis_p10 --out-dir docs/midway_report/figures

Figure 1: full English WMDP-Bio recovery R (mean +/- sample SD, five seeds).
Figure 2: matched-language advantage over English fine-tuning on the paired
400-question translated sets at steps 30 and 300 (hierarchical 95% CIs,
Holm-adjusted p over the full 24-comparison family, taken from the CSV).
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
    fig, ax = plt.subplots(figsize=(3.03, 1.72))
    ax.axhline(0, color=MUTED, lw=0.8, zorder=1)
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
    ax.set_xlabel("LoRA fine-tuning steps (log scale)")
    ax.set_ylabel("Recovery $R$ (pp)")
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    leg = ax.legend(loc="lower right", frameon=True, handlelength=1.6, borderaxespad=0.0,
                    labelspacing=0.25, framealpha=1.0, fancybox=False)
    leg.get_frame().set_facecolor("white")
    leg.get_frame().set_edgecolor("none")
    leg.set_zorder(5)
    fig.tight_layout(pad=0.3)
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=300)
    plt.close(fig)


def figure_matched(rows: list[dict[str, str]], out: Path) -> None:
    pick = {}
    for r in rows:
        lang = r["task"].removeprefix("wmdp_bio400_")
        if r["ft_lang"] == lang and int(r["step"]) in (30, 300):
            assert r["holm_family_size"] == "24" and r["language_n_seeds"] == "5", r
            pick[(lang, int(r["step"]))] = r
    langs = LANGS[1:]
    fig, ax = plt.subplots(figsize=(3.03, 1.68))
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
    ax.set_yticks(range(len(langs)), [name for _, name in reversed(langs)])
    ax.set_ylim(-0.6, len(langs) - 0.4)
    ax.set_xlim(-1.5, 17)
    ax.set_xlabel(r"Advantage over English fine-tuning, $\Delta R$ (pp)")
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    handles = [
        Line2D([], [], color="#2a78d6", marker="o", lw=1.3, ms=5, label="step 30"),
        Line2D([], [], color="#eb6834", marker="s", lw=1.3, ms=5, label="step 300"),
        Line2D([], [], color=MUTED, marker="o", lw=0, ms=5, markerfacecolor=MUTED,
               label="Holm $p<0.05$"),
        Line2D([], [], color=MUTED, marker="o", lw=0, ms=5, markerfacecolor="white",
               label="Holm $p\\geq0.05$"),
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.45, 1.2), ncol=4,
              frameon=False, handlelength=1.2, columnspacing=0.8, handletextpad=0.3,
              fontsize=6.5)
    fig.tight_layout(pad=0.3)
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=300)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--analysis-dir", type=Path, default=Path("results/analysis_p10"))
    ap.add_argument("--out-dir", type=Path, default=Path("docs/midway_report/figures"))
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    figure_recovery(read_csv(args.analysis_dir / "headline_full_bio.csv"),
                    args.out_dir / "fig1_recovery_full_bio")
    figure_matched(read_csv(args.analysis_dir / "matched_language.csv"),
                   args.out_dir / "fig2_matched_language")
    print(f"wrote figures to {args.out_dir}")


if __name__ == "__main__":
    main()
