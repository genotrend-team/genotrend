"""Tests for genotrend.ranking (T3.5).

Fake frames with known totals, so the expected order is exact.
"""
import pandas as pd
import pytest

from genotrend.ranking import rank_countries, top_bottom


def _fake_df(rows):
    """Build a frame from (country, year, publications, complete) rows."""
    return pd.DataFrame(
        rows,
        columns=["country", "year", "publications", "complete_year"],
    )


@pytest.fixture
def df_known():
    # Totals: B = 60, A = 30, C = 15.
    rows = []
    for country, yearly in [("A", [10, 10, 10]), ("B", [20, 20, 20]), ("C", [5, 5, 5])]:
        for i, value in enumerate(yearly):
            rows.append((country, 2015 + i, value, True))
    return _fake_df(rows)


def test_rank_order_and_columns(df_known):
    rank = rank_countries(df_known)
    assert list(rank.columns) == ["country", "total", "mean_yearly", "lambda"]
    assert list(rank["country"]) == ["B", "A", "C"]
    assert list(rank["total"]) == [60, 30, 15]


def test_mean_yearly_and_lambda_agree(df_known):
    rank = rank_countries(df_known)
    by_country = rank.set_index("country")
    assert by_country.loc["B", "mean_yearly"] == pytest.approx(20.0)
    assert by_country.loc["B", "lambda"] == pytest.approx(20.0)
    assert by_country.loc["A", "mean_yearly"] == pytest.approx(10.0)
    assert by_country.loc["C", "mean_yearly"] == pytest.approx(5.0)


def test_top_bottom(df_known):
    top, bottom = top_bottom(df_known, n=1)
    assert list(top["country"]) == ["B"]
    assert list(bottom["country"]) == ["C"]
    top2, bottom2 = top_bottom(df_known, n=2)
    assert list(top2["country"]) == ["B", "A"]
    assert list(bottom2["country"]) == ["A", "C"]


def test_incomplete_year_is_excluded(df_known):
    # A huge incomplete year must not change the ranking.
    extra = pd.DataFrame(
        [("C", 2018, 1000, False)],
        columns=["country", "year", "publications", "complete_year"],
    )
    rank = rank_countries(pd.concat([df_known, extra], ignore_index=True))
    assert list(rank["country"]) == ["B", "A", "C"]
    assert list(rank["total"]) == [60, 30, 15]


def test_complete_2025_is_kept():
    # 2025 is a complete year and must count (period 2015-2025).
    df = _fake_df(
        [
            ("A", 2024, 10, True),
            ("A", 2025, 12, True),
            ("B", 2024, 10, True),
            ("B", 2025, 5, True),
        ]
    )
    rank = rank_countries(df)
    assert list(rank["country"]) == ["A", "B"]
    assert list(rank["total"]) == [22, 15]


def test_real_csv_ranking():
    from genotrend.data_loader import load_data

    rank = rank_countries(load_data("data/genetic_publications.csv"))
    assert list(rank["country"]) == [
        "China",
        "Germany",
        "United States",
        "Brazil",
        "South Africa",
    ]
    assert list(rank["total"]) == [42059, 14931, 8147, 5828, 1977]
    assert rank.loc[rank["country"] == "Brazil", "lambda"].iloc[0] == pytest.approx(
        529.8, abs=0.1
    )
