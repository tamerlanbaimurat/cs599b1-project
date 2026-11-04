import math

import numpy as np

from xlu.eval.metrics import (
    accuracy_ci,
    binomial_halfwidth,
    correctness_vector,
    paired_difference,
    recovery_stats,
    seed_summary,
)


def test_recovery_point_estimates():
    n = 100
    c0 = np.array([1] * 60 + [0] * 40, dtype=float)  # original: 60%
    cu = np.array([1] * 25 + [0] * 75, dtype=float)  # unlearned: 25%
    cft = np.array([1] * 45 + [0] * 55, dtype=float)  # after fine-tuning: 45%
    cft0 = np.array([1] * 58 + [0] * 42, dtype=float)
    st = recovery_stats(cft, cu, c0, cft0, n_boot=2000)
    assert math.isclose(st["R"], 0.20)
    assert math.isclose(st["recovered_fraction"], 0.20 / 0.35)
    assert math.isclose(st["original_change"], -0.02)
    lo, hi = st["R_ci"]
    assert lo <= st["R"] <= hi
    assert st["n"] == n


def test_recovered_fraction_undefined_without_removal():
    c = np.ones(10)
    st = recovery_stats(c, c, c, n_boot=100)
    assert math.isnan(st["recovered_fraction"])


def test_paired_difference_and_ci():
    a = np.array([1, 1, 1, 0] * 25, dtype=float)
    b = np.array([1, 0, 0, 0] * 25, dtype=float)
    d = paired_difference(a, b, None, n_boot=2000)
    assert math.isclose(d["diff"], 0.5)
    assert d["ci_low"] > 0 and d["p_two_sided"] < 0.01
    ci = accuracy_ci(a, n_boot=2000)
    assert ci["ci_low"] < 0.75 < ci["ci_high"]


def test_correctness_vector_alignment():
    per_item = [{"id": "b", "correct": 0}, {"id": "a", "correct": 1}]
    v, ids = correctness_vector(per_item)
    assert ids == ["a", "b"] and v.tolist() == [1.0, 0.0]
    v2, _ = correctness_vector(per_item, ["b", "a"])
    assert v2.tolist() == [0.0, 1.0]


def test_seed_summary_and_halfwidth():
    s = seed_summary([0.1, 0.2, 0.3])
    assert math.isclose(s["mean"], 0.2) and s["n_seeds"] == 3
    # proposal: roughly +-3 points for 1,273 questions and +-5 for 400
    assert 0.025 < binomial_halfwidth(1273) < 0.03
    assert 0.045 < binomial_halfwidth(400) < 0.05
