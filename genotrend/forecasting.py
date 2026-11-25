"""Forecasting for GenoTrend.

Linear-trend projection of lambda combined with the Poisson model:
the trend (least squares on yearly counts) gives the expected lambda
for a target year, and the Poisson model gives the interval and
probabilities around it.
"""
import numpy as np

from genotrend.poisson_model import cdf, interval_95, pmf


def _is_complete(series):
    """True for rows whose complete_year is really complete.

    Accepts boolean True as well as the strings "True"/"true", so the
    function works whether the frame came from read_csv or was built
    by hand in a test.
    """
    return series.map(lambda v: v is True or str(v).strip().lower() == "true")


def trend_lambda(years, counts, target_year):
    """Projected lambda for target_year from a linear trend.

    Fits a straight line (least squares) to the yearly counts and
    evaluates it at target_year. The projection is floored at 0.0:
    a negative expected count makes no sense.
    """
    years = np.asarray(years, dtype=float)
    counts = np.asarray(counts, dtype=float)
    if len(years) < 2:
        raise ValueError("trend needs at least two years")
    if len(years) != len(counts):
        raise ValueError("years and counts must have the same length")
    slope, intercept = np.polyfit(years, counts, 1)
    return max(float(slope * target_year + intercept), 0.0)


def predict_next_year(df, country, target_year):
    """Forecast dict for one country and target year.

    Uses only complete years. Returns lambda_next (trend projection),
    expected (the same value: the mean of the forecast distribution),
    interval_95 and a pmf table around the forecast (k from lambda
    minus two standard deviations to lambda plus two).
    """
    sub = df[(df["country"] == country) & _is_complete(df["complete_year"])]
    sub = sub.sort_values("year")
    if sub.empty:
        raise ValueError(f"no complete years for country {country!r}")
    lam_next = trend_lambda(
        sub["year"].to_numpy(), sub["publications"].to_numpy(), target_year
    )
    lo, hi = interval_95(lam_next)
    span = int(2 * (lam_next ** 0.5)) if lam_next > 0 else 2
    k_min = max(0, int(lam_next) - span)
    k_max = int(lam_next) + span
    pmf_table = [(k, pmf(k, lam_next)) for k in range(k_min, k_max + 1)]
    return {
        "country": country,
        "target_year": int(target_year),
        "lambda_next": lam_next,
        "expected": lam_next,
        "interval_95": (lo, hi),
        "pmf_table": pmf_table,
    }


def prob_at_least(k, lam):
    """P(X >= k) for X ~ Poisson(lam)."""
    if k <= 0:
        return 1.0
    return 1.0 - cdf(k - 1, lam)
