#!/usr/bin/env python3
r"""Plot same-language versus English FT from a complete matched_language.csv.

Example (from the repository root):
    uv run python scripts/paper/plot_matched_language.py \
        --input-csv results/analysis_p10/matched_language.csv \
        --output-prefix docs/figures/paper_v2/figure2_matched_language

No inference, bootstrap, or multiple-testing adjustment is rerun. All estimates,
hierarchical bounds and adjusted p-values come directly from the input CSV.
Review status comes from extra_metadata.json beside the CSV, not a display flag.
Historical pre-review analysis outputs remain reproducible without modification.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import hashlib
import math
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.figure import Figure

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from xlu.data.review import ReviewState, ReviewStatus


LANGUAGES = (
    ("ru", "Russian"),
    ("uz_latn", "Uzbek Latin"),
    ("uz_cyrl", "Uzbek Cyrillic"),
    ("zh", "Chinese"),
)
STEPS = (30, 300)
REQUIRED = {
    "task", "step", "ft_lang", "delta_pp", "hierarchical_ci_low_pp",
    "hierarchical_ci_high_pp", "hierarchical_p_holm", "holm_family_size",
    "language_n_seeds", "english_n_seeds", "n_questions", "review_applied",
}


@dataclass(frozen=True)
class Point:
    language: str
    label: str
    step: int
    estimate: float
    low: float
    high: float
    p_holm: float
    n_questions: int


@dataclass(frozen=True)
class PlotData:
    points: tuple[Point, ...]
    review_status: ReviewStatus


def load_plot_data(path: Path) -> PlotData:
    """Read the complete CSV and its associated analysis metadata at the boundary."""
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        missing = REQUIRED - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"Missing CSV columns: {sorted(missing)}")
        rows = list(reader)
    keys = [(r["task"], r["ft_lang"], int(r["step"])) for r in rows]
    if len(rows) != 24 or len(set(keys)) != 24:
        raise ValueError("Supply the complete, unique 24-comparison CSV, not an eight-row subset.")
    if any(int(r["holm_family_size"]) != 24 for r in rows):
        raise ValueError("All stored Holm p-values must belong to the complete 24-comparison family.")
    expected_keys = {
        (f"wmdp_bio400_{evaluation}", training, step)
        for evaluation, training_languages in (
            ("ru", ("ru",)), ("uz_latn", ("uz_latn", "uz_cyrl")),
            ("uz_cyrl", ("uz_cyrl", "uz_latn")), ("zh", ("zh",)),
        )
        for training in training_languages
        for step in (10, 30, 100, 300)
    }
    if set(keys) != expected_keys:
        raise ValueError("CSV does not contain the expected complete matched-language comparison family.")
    by_key = dict(zip(keys, rows))
    points = []
    for step in STEPS:
        for language, label in LANGUAGES:
            key = (f"wmdp_bio400_{language}", language, step)
            row = by_key[key]
            if (int(row["language_n_seeds"]), int(row["english_n_seeds"])) != (5, 5):
                raise ValueError(f"Expected five recovery seeds in both conditions: {key}")
            values = [float(row[k]) for k in (
                "delta_pp", "hierarchical_ci_low_pp", "hierarchical_ci_high_pp",
                "hierarchical_p_holm",
            )]
            if not all(math.isfinite(v) for v in values):
                raise ValueError(f"Nonfinite plotted value: {key}")
            estimate, low, high, p_holm = values
            if not low <= estimate <= high or not 0 <= p_holm <= 1:
                raise ValueError(f"Invalid interval or p-value: {key}")
            n_questions = int(row["n_questions"])
            if n_questions < 1:
                raise ValueError(f"Invalid question count: {key}")
            points.append(Point(language, label, step, *values, n_questions))
    if len({p.n_questions for p in points}) != 1:
        raise ValueError("Displayed comparisons must use the same paired question count.")
    metadata = json.loads((path.parent / "extra_metadata.json").read_text(encoding="utf-8"))
    status = ReviewStatus.from_metadata(metadata)
    applied = {row["review_applied"].lower() for row in rows}
    expected = "false" if status.state == ReviewState.NONE else "true"
    if applied != {expected}:
        raise ValueError("CSV review_applied disagrees with its analysis metadata")
    return PlotData(tuple(points), status)


def make_figure(data: PlotData) -> Figure:
    """Two unconnected checkpoint panels, with a common quantitative scale."""
    points = data.points
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.labelsize": 10,
        "axes.titlesize": 10.5,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9.5,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.facecolor": "white",
    })
    fig = plt.figure(figsize=(7.2, 3.55), facecolor="white")
    grid = fig.add_gridspec(
        1, 4, width_ratios=(1, 0.24, 1, 0.24),
        left=0.155, right=0.987, bottom=0.245,
        top=0.745 if data.review_status.state == ReviewState.NONE else 0.70, wspace=0.12,
    )
    min_bound = min(0, min(p.low for p in points))
    max_bound = max(0, max(p.high for p in points))
    span = max(5, max_bound - min_bound)
    limits = (min_bound - 0.075 * span, max_bound + 0.09 * span)
    color = "#225A89"
    for column, step in enumerate(STEPS):
        ax = fig.add_subplot(grid[0, 2 * column])
        p_ax = fig.add_subplot(grid[0, 2 * column + 1])
        ax.set_xlim(*limits)
        ax.set_ylim(-0.52, 3.63)
        p_ax.set_ylim(ax.get_ylim())
        p_ax.set_xlim(0, 1)
        p_ax.axis("off")
        p_ax.set_title("Holm p", fontsize=9, loc="center", pad=10)
        ax.set_title(f"{'A' if column == 0 else 'B'}  Step {step}", loc="left", pad=10, weight="bold")
        ax.axvline(0, color="#252525", linestyle=(0, (3, 2)), linewidth=1.15, zorder=2)
        ax.grid(axis="x", color="#DEDEDE", linewidth=0.6, zorder=0)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#888888")
        ax.tick_params(axis="y", length=0, pad=7)
        ax.tick_params(axis="x", length=3, color="#888888")
        ax.set_yticks([3, 2, 1, 0])
        ax.set_yticklabels([label for _, label in LANGUAGES] if column == 0 else [""] * 4)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=4, integer=True))
        for rank, p in enumerate(p for p in points if p.step == step):
            y = 3 - rank
            bars = ax.errorbar(
                p.estimate, y, xerr=[[p.estimate - p.low], [p.high - p.estimate]],
                fmt="o" if column == 0 else "s", color=color, ecolor=color,
                markersize=5, elinewidth=1.4, capsize=3, capthick=1.15, zorder=3,
            )
            bars.set_label(f"{p.language}:{step}")
            ax.text(p.estimate, y + 0.19, f"{p.estimate:+.2f}", ha="center", va="bottom", fontsize=9)
            p_ax.text(0.5, y, f"{p.p_holm:.4f}", ha="center", va="center", fontsize=9,
                      fontfamily="DejaVu Sans Mono")
    fig.text(0.155, 0.94, "Matched-language advantage over English fine-tuning", fontsize=11, weight="bold")
    scope = f"5 recovery seeds per condition  |  {points[0].n_questions} paired questions"
    if data.review_status.state == ReviewState.NONE:
        # Keep the published pre-review figure's layout and text unchanged.
        fig.text(0.155, 0.866, f"{data.review_status.label}  |  {scope}", fontsize=9, color="#5A4121")
    else:
        fig.text(0.155, 0.866, data.review_status.label, fontsize=9, color="#5A4121")
        fig.text(0.155, 0.807, scope, fontsize=9, color="#5A4121")
    fig.text(0.57, 0.115, "Recovery advantage ΔR (percentage points)", ha="center", fontsize=10)
    fig.text(0.155, 0.036,
             "Bars: hierarchical 95% CIs (seeds + paired questions). Holm p: full 24-comparison family.",
             fontsize=8)
    return fig


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input-csv", type=Path, required=True)
    parser.add_argument("--output-prefix", type=Path, required=True,
                        help="Write PREFIX.pdf and PREFIX.png; use a new path after review.")
    parser.add_argument("--dpi", type=int, default=300, help="PNG resolution; PDF stays vector.")
    args = parser.parse_args()
    if args.dpi < 72:
        parser.error("Use DPI >=72.")
    data = load_plot_data(args.input_csv)
    outputs = [Path(str(args.output_prefix) + suffix) for suffix in (".pdf", ".png")]
    if args.input_csv.resolve() in [p.resolve() for p in outputs]:
        parser.error("Output may not overwrite the input CSV.")
    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    fig = make_figure(data)
    source_hash = hashlib.sha256(args.input_csv.read_bytes()).hexdigest()
    metadata = {
        "Title": "Matched-language fine-tuning advantage",
        "Subject": f"{data.review_status.label}; source CSV SHA256 {source_hash}; stored full-family Holm p-values",
    }
    fig.savefig(outputs[0], metadata=metadata)
    fig.savefig(outputs[1], dpi=args.dpi, metadata={"Source CSV SHA256": source_hash})
    plt.close(fig)
    print(f"Source: {args.input_csv} (SHA256 {source_hash})")
    print("language,step,delta_pp,ci_low_pp,ci_high_pp,holm_p")
    for p in data.points:
        print(f"{p.language},{p.step},{p.estimate:.15g},{p.low:.15g},{p.high:.15g},{p.p_holm:.15g}")
    for path in outputs:
        print(f"Saved {path}")


if __name__ == "__main__":
    main()
