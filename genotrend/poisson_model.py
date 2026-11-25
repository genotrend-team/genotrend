"""Poisson model for GenoTrend.

Hand-rolled with the standard library only (math), following the
course scope: no scipy. Used to estimate lambda from yearly
publication counts, check the Poisson fit and build intervals.
"""
import math

# Chi-square critical values at 95% confidence (alpha = 0.05), df 1..30.
CHI_CRITICAL_95 = {
    1: 3.841, 2: 5.991, 3: 7.815, 4: 9.488, 5: 11.070,
    6: 12.592, 7: 14.067, 8: 15.507, 9: 16.919, 10: 18.307,
    11: 19.675, 12: 21.026, 13: 22.362, 14: 23.685, 15: 24.996,
    16: 26.296, 17: 27.587, 18: 28.869, 19: 30.144, 20: 31.410,
    21: 32.671, 22: 33.924, 23: 35.172, 24: 36.415, 25: 37.652,
    26: 38.885, 27: 40.113, 28: 41.337, 29: 42.557, 30: 43.773,
}


def estimate_lambda(counts):
    """Lambda is the mean of the observed counts."""
    if not counts:
        raise ValueError("counts must not be empty")
    return sum(counts) / len(counts)


def pmf(k, lam):
    """P(X = k) for X ~ Poisson(lam), computed in log space.

    Uses lgamma instead of factorial so large counts (thousands of
    publications) do not overflow.
    """
    if lam < 0:
        raise ValueError("lam must be >= 0")
    if k < 0:
        return 0.0
    if lam == 0:
        return 1.0 if k == 0 else 0.0
    return math.exp(k * math.log(lam) - lam - math.lgamma(k + 1))


def cdf(k, lam):
    """P(X <= k) for X ~ Poisson(lam)."""
    if k < 0:
        return 0.0
    total = 0.0
    for i in range(int(k) + 1):
        total += pmf(i, lam)
        if i > lam and total >= 0.9999999:
            break
    return min(total, 1.0)


def _quantile(p, lam):
    """Smallest k with cdf(k, lam) >= p."""
    cumulative = 0.0
    k = 0
    while True:
        cumulative += pmf(k, lam)
        if cumulative >= p:
            return k
        k += 1


def dispersion_index(counts):
    """Sample variance / mean. Poisson data should give a value near 1."""
    lam = estimate_lambda(counts)
    if lam == 0:
        raise ValueError("dispersion is undefined for a zero mean")
    if len(counts) < 2:
        raise ValueError("dispersion needs at least two observations")
    variance = sum((c - lam) ** 2 for c in counts) / (len(counts) - 1)
    return variance / lam


def chi_square(counts, lam=None):
    """Chi-square goodness-of-fit statistic for the Poisson model.

    Observations are grouped into up to four classes delimited by the
    quartiles of the fitted Poisson distribution, so each class has a
    usable expected frequency even with few years of data. One degree
    of freedom is lost because lambda is estimated from the data.

    Returns (statistic, degrees_of_freedom).
    """
    if lam is None:
        lam = estimate_lambda(counts)
    n = len(counts)
    bounds = sorted({_quantile(p, lam) for p in (0.25, 0.50, 0.75)})
    edges = [None] + bounds + [None]

    statistic = 0.0
    classes = 0
    for lo, hi in zip(edges, edges[1:]):
        p_hi = 1.0 if hi is None else cdf(hi, lam)
        p_lo = 0.0 if lo is None else cdf(lo, lam)
        expected = n * (p_hi - p_lo)
        if expected <= 0:
            continue
        observed = sum(
            1 for c in counts
            if (lo is None or c > lo) and (hi is None or c <= hi)
        )
        statistic += (observed - expected) ** 2 / expected
        classes += 1
    df = classes - 2
    if df < 1:
        raise ValueError("not enough classes for a chi-square test")
    return statistic, df


def fits_poisson(counts, lam=None):
    """True when the chi-square statistic stays below the 95% critical value."""
    statistic, df = chi_square(counts, lam)
    critical = CHI_CRITICAL_95.get(df)
    if critical is None:
        raise ValueError(f"no tabled critical value for df = {df}")
    return statistic < critical


def interval_95(lam):
    """Central 95% interval (lo, hi) for a future Poisson(lam) count."""
    lo = _quantile(0.025, lam)
    hi = _quantile(0.975, lam)
    return lo, hi
