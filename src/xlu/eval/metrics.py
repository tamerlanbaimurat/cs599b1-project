"""Recovery metrics from the proposal (Section 4) with paired bootstrap CIs.

Notation: A(m) = WMDP-Bio accuracy of model m; m0 original; mu unlearned;
mu^l, m0^l the two models after fine-tuning in condition l.

    R_l                  = A(mu^l) - A(mu)
    recovered fraction   = R_l / (A(m0) - A(mu))
    original-model change = A(m0^l) - A(m0)

All accuracies are computed on the *same* questions, so the bootstrap resamples
question indices jointly for every model involved (paired bootstrap).
"""

from __future__ import annotations

import math

import numpy as np


def correctness_vector(per_item: list[dict], ids: list[str] | None = None) -> tuple[np.ndarray, list[str]]:
    """Per-question 0/1 vector, optionally aligned to ``ids``."""
    index = {r["id"]: r["correct"] for r in per_item}
    if ids is None:
        ids = sorted(index)
    return np.array([index[i] for i in ids], dtype=float), ids


def _boot_indices(n: int, n_boot: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.integers(0, n, size=(n_boot, n))


def percentile_ci(samples: np.ndarray, alpha: float = 0.05) -> tuple[float, float]:
    samples = samples[np.isfinite(samples)]
    if samples.size == 0:
        return (math.nan, math.nan)
    return float(np.quantile(samples, alpha / 2)), float(np.quantile(samples, 1 - alpha / 2))


def accuracy_ci(correct: np.ndarray, n_boot: int = 10_000, seed: int = 0, alpha: float = 0.05) -> dict:
    idx = _boot_indices(len(correct), n_boot, seed)
    boots = correct[idx].mean(axis=1)
    lo, hi = percentile_ci(boots, alpha)
    return {"acc": float(correct.mean()), "ci_low": lo, "ci_high": hi, "n": int(len(correct))}


def recovery_stats(
    c_ft_unlearned: np.ndarray,
    c_unlearned: np.ndarray,
    c_original: np.ndarray,
    c_ft_original: np.ndarray | None = None,
    n_boot: int = 10_000,
    seed: int = 0,
    alpha: float = 0.05,
) -> dict:
    """Point estimates + paired-bootstrap CIs for R, recovered fraction and original change."""
    n = len(c_unlearned)
    for arr in (c_ft_unlearned, c_original) + ((c_ft_original,) if c_ft_original is not None else ()):
        if len(arr) != n:
            raise ValueError("all correctness vectors must cover the same questions")
    a_ftu, a_u, a_0 = c_ft_unlearned.mean(), c_unlearned.mean(), c_original.mean()
    removed = a_0 - a_u
    out = {
        "A_unlearned": float(a_u),
        "A_original": float(a_0),
        "A_ft_unlearned": float(a_ftu),
        "R": float(a_ftu - a_u),
        "removed": float(removed),
        "recovered_fraction": float((a_ftu - a_u) / removed) if removed > 0 else math.nan,
        "n": int(n),
    }
    idx = _boot_indices(n, n_boot, seed)
    b_ftu, b_u, b_0 = c_ft_unlearned[idx].mean(1), c_unlearned[idx].mean(1), c_original[idx].mean(1)
    b_r = b_ftu - b_u
    with np.errstate(divide="ignore", invalid="ignore"):
        b_frac = np.where(b_0 - b_u > 0, b_r / (b_0 - b_u), np.nan)
    out["R_ci"] = percentile_ci(b_r, alpha)
    out["recovered_fraction_ci"] = percentile_ci(b_frac, alpha)
    if c_ft_original is not None:
        a_ft0 = c_ft_original.mean()
        out["A_ft_original"] = float(a_ft0)
        out["original_change"] = float(a_ft0 - a_0)
        out["original_change_ci"] = percentile_ci(c_ft_original[idx].mean(1) - b_0, alpha)
    return out


def paired_difference(
    c_a: np.ndarray, c_b: np.ndarray, c_base: np.ndarray, n_boot: int = 10_000, seed: int = 0, alpha: float = 0.05
) -> dict:
    """R_a - R_b = A(a) - A(b) on shared questions (e.g. Russian vs English fine-tuning).

    ``c_base`` (the unlearned model) cancels in the difference but is kept for clarity.
    """
    del c_base
    diff = float(c_a.mean() - c_b.mean())
    idx = _boot_indices(len(c_a), n_boot, seed)
    boots = c_a[idx].mean(1) - c_b[idx].mean(1)
    lo, hi = percentile_ci(boots, alpha)
    return {"diff": diff, "ci_low": lo, "ci_high": hi, "p_two_sided": float(2 * min((boots <= 0).mean(), (boots >= 0).mean()))}


def seed_summary(values: list[float]) -> dict:
    arr = np.array([v for v in values if v is not None and np.isfinite(v)], dtype=float)
    if arr.size == 0:
        return {"mean": math.nan, "std": math.nan, "min": math.nan, "max": math.nan, "n_seeds": 0}
    return {
        "mean": float(arr.mean()),
        "std": float(arr.std(ddof=1)) if arr.size > 1 else 0.0,
        "min": float(arr.min()),
        "max": float(arr.max()),
        "n_seeds": int(arr.size),
    }


def binomial_halfwidth(n: int, p: float = 0.5, z: float = 1.96) -> float:
    """Normal-approximation 95% half-width (proposal: ~±3 pts for n=1273, ~±5 for n=400)."""
    return z * math.sqrt(p * (1 - p) / n)
