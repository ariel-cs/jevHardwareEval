import math

import pytest

from jevbench.stats import (
    bootstrap_ci,
    mcnemar,
    mean_abs_diff,
    percentile,
    summarize,
    wilson_interval,
)


def test_percentile_nearest_rank():
    values = [4, 1, 3, 2]
    assert percentile(values, 0) == 1
    assert percentile(values, 50) == 2
    assert percentile(values, 95) == 4
    assert percentile(list(range(1, 101)), 95) == 95


def test_percentile_rejects_bad_input():
    with pytest.raises(ValueError):
        percentile([], 50)
    with pytest.raises(ValueError):
        percentile([1], 101)


def test_summarize_known_values():
    result = summarize([10, 20, 30])
    assert result["n"] == 3
    assert result["mean"] == 20
    assert result["min"] == 10
    assert result["p50"] == 20
    assert result["p95"] == 30
    assert result["std"] == pytest.approx(10)


def test_bootstrap_ci_is_deterministic_and_brackets_median():
    values = [10, 11, 12, 13, 14, 15, 100]
    first = bootstrap_ci(values, n_boot=200, seed=7)
    second = bootstrap_ci(values, n_boot=200, seed=7)
    assert first == second
    assert first[0] <= 13 <= first[1]


def test_wilson_interval_known_value():
    low, high = wilson_interval(50, 100)
    assert low == pytest.approx(0.4038, abs=1e-4)
    assert high == pytest.approx(0.5962, abs=1e-4)
    assert wilson_interval(0, 0) == [0.0, 1.0]


def test_mcnemar_with_continuity_correction():
    result = mcnemar(10, 2)
    assert result["statistic"] == pytest.approx(49 / 12)
    assert result["p_value"] == pytest.approx(math.erfc(math.sqrt((49 / 12) / 2)))
    assert mcnemar(0, 0)["p_value"] == 1.0


def test_mean_abs_diff():
    assert mean_abs_diff([0.1, 0.9], [0.2, 0.5]) == pytest.approx(0.25)
    with pytest.raises(ValueError):
        mean_abs_diff([0.1], [0.1, 0.2])
