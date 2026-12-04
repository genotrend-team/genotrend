"""Tests for genotrend.data_loader (T2.4).

Written against the contract in issue #14 (load_data, validate,
complete_years, country_series). They fail at collection until the
loader lands (T2.3) — that is the expected TDD state, not a bug.
"""
import pandas as pd
import pytest

from genotrend.data_loader import complete_years, country_series, load_data, validate


def _df(rows):
    return pd.DataFrame(
        rows,
        columns=["country", "continent", "year", "publications", "complete_year"],
    )


def _clean_rows():
    return [
        ("Brazil", "South America", 2015, 406, True),
        ("Brazil", "South America", 2016, 497, True),
        ("United States", "North America", 2015, 700, True),
        ("United States", "North America", 2016, 720, True),
    ]


def test_validate_clean_df_returns_empty():
    assert validate(_df(_clean_rows())) == []


def test_validate_rejects_negative_publications():
    rows = _clean_rows() + [("Brazil", "South America", 2017, -3, True)]
    assert validate(_df(rows))


def test_validate_rejects_non_integer_publications():
    rows = _clean_rows() + [("Brazil", "South America", 2017, 12.5, True)]
    assert validate(_df(rows))


def test_validate_detects_missing_year_per_country():
    rows = [
        ("Brazil", "South America", 2015, 406, True),
        ("Brazil", "South America", 2017, 500, True),  # falta 2016
        ("United States", "North America", 2015, 700, True),
        ("United States", "North America", 2016, 720, True),
    ]
    problems = validate(_df(rows))
    assert any("2016" in p for p in problems)


def test_validate_flags_suspicious_zero():
    rows = _clean_rows() + [("Brazil", "South America", 2017, 0, True)]
    assert validate(_df(rows))


def test_validate_detects_duplicate_country_year():
    rows = _clean_rows() + [("Brazil", "South America", 2015, 406, True)]
    problems = validate(_df(rows))
    assert any("duplicada" in p for p in problems)


def test_complete_years_excludes_incomplete_and_keeps_2025():
    rows = _clean_rows() + [
        ("Brazil", "South America", 2025, 515, True),  # completo, fica
        ("Brazil", "South America", 2026, 100, False),  # incompleto, sai
    ]
    out = complete_years(_df(rows))
    assert 2026 not in set(out["year"])
    assert 2025 in set(out["year"])


def test_country_series_returns_sorted_years():
    rows = [
        ("Brazil", "South America", 2017, 500, True),
        ("Brazil", "South America", 2015, 406, True),
        ("Brazil", "South America", 2016, 497, True),
    ]
    series = country_series(_df(rows), "Brazil")
    assert list(series["year"]) == [2015, 2016, 2017]
