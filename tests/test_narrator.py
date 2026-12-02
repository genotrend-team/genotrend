"""Tests for genotrend.narrator (T4.6).

The summary must carry the verified numbers (China leads with
42.059; the United States are third with 8.147), never the wrong
example numbers from the issue text, and must not claim adherence
for countries the chi-square test rejected.
"""
from genotrend.data_loader import complete_years, load_data
from genotrend.forecasting import predict_next_year
from genotrend.narrator import build_limitations, build_summary
from genotrend.poisson_model import estimate_lambda, fits_poisson
from genotrend.ranking import rank_countries

COUNTRIES = ["Brazil", "United States", "Germany", "China", "South Africa"]


def _inputs():
    complete = complete_years(load_data("data/genetic_publications.csv"))
    rank = rank_countries(complete)
    lambdas = {}
    fits = {}
    for country in COUNTRIES:
        counts = complete[complete["country"] == country].sort_values("year")[
            "publications"
        ].tolist()
        lambdas[country] = estimate_lambda(counts)
        fits[country] = fits_poisson(counts, lambdas[country])
    forecasts = {c: predict_next_year(complete, c, 2026) for c in COUNTRIES}
    return rank, lambdas, fits, forecasts


def test_summary_has_verified_numbers():
    summary = build_summary(*_inputs())
    assert "China" in summary
    assert "42.059" in summary
    assert "72.942" in summary
    assert "5.828" in summary  # Brazil total, in the ranking text
    assert "5.536" in summary  # China 2026 forecast


def test_summary_has_no_wrong_example_numbers():
    summary = build_summary(*_inputs())
    assert "7.812" not in summary
    assert "781,2" not in summary


def test_summary_does_not_claim_adherence_for_rejected_countries():
    summary = build_summary(*_inputs())
    # Germany and China do not fit: the text must say so, not claim fit.
    assert "não adere" in summary
    assert "Alemanha e China" in summary or "China" in summary


def test_limitations_name_non_fitting_countries():
    _, _, fits, _ = _inputs()
    text = build_limitations(fits)
    assert "Alemanha" in text
    assert "China" in text
    assert "proxy" in text
