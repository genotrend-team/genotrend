"""Tests for genotrend.poisson_model (T2.7).

Written against the contract in issue #18 and the module in PR #57:
pmf(0, 1.0) ~= 0.367879, estimate_lambda([1, 2, 3]) == 2.0,
cdf(50, 5.0) ~= 1.0, plus edge cases (lam = 0, k = 5*lam).
"""
import pytest

from genotrend.poisson_model import (
    CHI_CRITICAL_95,
    chi_square,
    cdf,
    dispersion_index,
    estimate_lambda,
    fits_poisson,
    interval_95,
    pmf,
)


def test_estimate_lambda_mean():
    assert estimate_lambda([1, 2, 3]) == 2.0


def test_estimate_lambda_empty_raises():
    with pytest.raises(ValueError):
        estimate_lambda([])


def test_pmf_known_value():
    assert pmf(0, 1.0) == pytest.approx(0.367879, abs=1e-6)


def test_pmf_zero_lambda():
    assert pmf(0, 0.0) == 1.0
    assert pmf(5, 0.0) == 0.0


def test_pmf_negative_k_is_zero():
    assert pmf(-1, 5.0) == 0.0


def test_pmf_negative_lambda_raises():
    with pytest.raises(ValueError):
        pmf(0, -1.0)


def test_pmf_sums_to_one():
    total = sum(pmf(k, 529.8) for k in range(0, 1200))
    assert total == pytest.approx(1.0, abs=1e-6)


def test_pmf_large_counts_no_overflow():
    # China 2019: k na casa dos milhares, via lgamma (sem factorial).
    value = pmf(3811, 3823.5)
    assert 0.0 < value < 1.0
    # k = 5*lam: tão longe da média que o valor cai abaixo do float64
    # (underflow para 0.0) — o ponto é não estourar exceção.
    assert pmf(5 * 1000, 1000) == 0.0


def test_cdf_known_value():
    assert cdf(50, 5.0) == pytest.approx(1.0, abs=1e-6)


def test_cdf_negative_k_is_zero():
    assert cdf(-1, 5.0) == 0.0


def test_dispersion_index():
    assert dispersion_index([1, 2, 3]) == pytest.approx(0.5)


def test_chi_square_returns_statistic_and_df():
    stat, df = chi_square([5, 4, 6, 5, 5, 4, 6, 5, 6, 4, 5])
    assert stat >= 0.0
    assert df >= 1


def test_fits_poisson_brazil_real_series():
    brazil = [406, 497, 563, 526, 600, 628, 628, 508, 450, 507, 515]
    assert fits_poisson(brazil) is True


def test_fits_poisson_china_real_series():
    china = [2443, 2609, 2980, 3185, 3811, 4042, 4276, 4009, 3882, 4879, 5943]
    assert fits_poisson(china) is False


def test_chi_critical_table():
    assert CHI_CRITICAL_95[2] == 5.991


def test_interval_95_contains_lambda():
    lo, hi = interval_95(5.0)
    assert lo <= 5.0 <= hi
    assert (lo, hi) == (1, 10)
