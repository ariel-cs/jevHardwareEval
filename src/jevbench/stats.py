"""Pure statistical helpers used by the experiments and the analysis."""

from __future__ import annotations

import math
from collections.abc import Sequence


def percentile(values: Sequence[float], q: float) -> float:
    """Percentile using the nearest-rank method (documented choice)."""
    if len(values) == 0:
        raise ValueError("percentile of empty sequence")
    if not 0 <= q <= 100:
        raise ValueError("q must be between 0 and 100")
    ordered = sorted(float(v) for v in values)
    if q == 0:
        return ordered[0]
    rank = math.ceil(q / 100.0 * len(ordered))
    return ordered[max(rank - 1, 0)]


def summarize(values: Sequence[float]) -> dict[str, float | int]:
    import numpy as np

    v = np.asarray(values, dtype=float)
    if v.size == 0:
        raise ValueError("cannot summarize an empty sequence")
    return {
        "n": int(v.size),
        "mean": float(v.mean()),
        "std": float(v.std(ddof=1)) if v.size > 1 else 0.0,
        "min": float(v.min()),
        "p50": percentile(v, 50),
        "p95": percentile(v, 95),
        "max": float(v.max()),
    }


def bootstrap_ci(
    values: Sequence[float],
    stat=None,
    n_boot: int = 2000,
    alpha: float = 0.05,
    seed: int = 42,
) -> list[float]:
    """Percentile bootstrap confidence interval for ``stat`` (median by default)."""
    import numpy as np

    if stat is None:
        stat = np.median
    v = np.asarray(values, dtype=float)
    if v.size == 0:
        raise ValueError("cannot bootstrap an empty sequence")
    rng = np.random.default_rng(seed)
    boots = np.array([stat(rng.choice(v, size=v.size, replace=True)) for _ in range(n_boot)])
    return [
        float(np.percentile(boots, 100 * alpha / 2)),
        float(np.percentile(boots, 100 * (1 - alpha / 2))),
    ]


def wilson_interval(k: int, n: int, z: float = 1.96) -> list[float]:
    """Wilson score interval for a binomial proportion."""
    if n <= 0:
        return [0.0, 1.0]
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return [max(0.0, centre - half), min(1.0, centre + half)]


def mcnemar(b: int, c: int) -> dict[str, float | int]:
    """McNemar test with continuity correction (chi-square, df=1)."""
    if b < 0 or c < 0:
        raise ValueError("discordant counts must be non-negative")
    discordant = b + c
    if discordant == 0:
        return {"b": b, "c": c, "statistic": 0.0, "p_value": 1.0}
    statistic = (abs(b - c) - 1) ** 2 / discordant
    p_value = math.erfc(math.sqrt(statistic / 2))
    return {"b": b, "c": c, "statistic": statistic, "p_value": p_value}


def mean_abs_diff(a: Sequence[float], b: Sequence[float]) -> float:
    """Mean absolute difference between paired probabilities."""
    if len(a) != len(b):
        raise ValueError("sequences must have the same length")
    if not a:
        raise ValueError("empty sequences")
    return sum(abs(float(x) - float(y)) for x, y in zip(a, b, strict=True)) / len(a)
