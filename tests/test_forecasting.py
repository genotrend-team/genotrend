"""Tests for genotrend.forecasting (T3.8)."""
import pandas as pd
import pytest

from genotrend.forecasting import predict_next_year, prob_at_least, trend_lambda


def _df(rows):
    return pd.DataFrame(
        rows,
        columns=["country", "continent", "year", "publications", "complete_year"],
    )


def test_trend_lambda_linear_exact():
    # 100, 110, 120 -> slope 10, so 2023 must be 130.
    assert trend_lambda([2020, 2021, 2022], [100, 110, 120], 2023) == pytest.approx(130.0)


def test_trend_lambda_floors_at_zero():
    # Falling fast: the straight line would go negative, floor at 0.
    assert trend_lambda([2020, 2021], [10, 0], 2025) == 0.0


def test_trend_lambda_needs_two_points():
    with pytest.raises(ValueError):
        trend_lambda([2020], [100], 2021)


def test_trend_lambda_rejects_mismatched_lengths():
    with pytest.raises(ValueError):
        trend_lambda([2020, 2021], [100], 2022)


def test_predict_next_year_keys_and_values():
    df = _df(
        [
            ("Brazil", "South America", 2020, 100, True),
            ("Brazil", "South America", 2021, 110, True),
            ("Brazil", "South America", 2022, 120, True),
        ]
    )
    result = predict_next_year(df, "Brazil", 2023)
    assert result["country"] == "Brazil"
    assert result["target_year"] == 2023
    assert result["lambda_next"] == pytest.approx(130.0)
    assert result["expected"] == pytest.approx(130.0)
    lo, hi = result["interval_95"]
    assert lo <= result["lambda_next"] <= hi
    total = sum(p for _, p in result["pmf_table"])
    assert 0.90 < total < 1.0  # pmf table covers lambda +/- 2 desvios


def test_predict_next_year_ignores_incomplete_years():
    base = [
        ("Brazil", "South America", 2020, 100, True),
        ("Brazil", "South America", 2021, 110, True),
        ("Brazil", "South America", 2022, 120, True),
    ]
    with_extra = base + [("Brazil", "South America", 2023, 9999, False)]
    assert predict_next_year(_df(base), "Brazil", 2023)["lambda_next"] == pytest.approx(
        predict_next_year(_df(with_extra), "Brazil", 2023)["lambda_next"]
    )


def test_predict_next_year_unknown_country():
    df = _df([("Brazil", "South America", 2020, 100, True)])
    with pytest.raises(ValueError):
        predict_next_year(df, "China", 2021)


def test_prob_at_least_zero_is_one():
    assert prob_at_least(0, 5.0) == 1.0


def test_prob_at_least_one_for_lambda_one():
    # 1 - P(X = 0) = 1 - e^-1.
    assert prob_at_least(1, 1.0) == pytest.approx(0.6321, abs=1e-4)


def test_prob_at_least_decreases_with_k():
    assert prob_at_least(1, 5.0) > prob_at_least(5, 5.0) > prob_at_least(10, 5.0)
