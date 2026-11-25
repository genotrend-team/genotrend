"""Ranking for GenoTrend (T3.4).

Ranks countries by total publications in genetics, using only
complete years. The ranking feeds the CLI, the report and the
ranking chart.
"""
import pandas as pd

from genotrend.data_loader import complete_years
from genotrend.poisson_model import estimate_lambda


def rank_countries(df):
    """Rank countries by total publications (complete years only).

    Returns a DataFrame with columns ``country``, ``total``,
    ``mean_yearly`` and ``lambda``, sorted from the largest total to
    the smallest. ``mean_yearly`` is the total divided by the number
    of complete years; ``lambda`` is the Poisson estimate for the
    country's yearly counts, so the two agree when every year is
    complete.
    """
    complete = complete_years(df)
    rows = []
    for country, sub in complete.groupby("country"):
        counts = sub.sort_values("year")["publications"].tolist()
        total = int(sum(counts))
        rows.append(
            {
                "country": country,
                "total": total,
                "mean_yearly": total / len(counts) if counts else 0.0,
                "lambda": estimate_lambda(counts),
            }
        )
    rank = pd.DataFrame(rows, columns=["country", "total", "mean_yearly", "lambda"])
    return rank.sort_values("total", ascending=False).reset_index(drop=True)


def top_bottom(df, n=1):
    """Return ``(top, bottom)``: the ``n`` largest and ``n`` smallest countries."""
    rank = rank_countries(df)
    return rank.head(n), rank.tail(n)


if __name__ == "__main__":
    import sys

    from genotrend.data_loader import load_data

    path = sys.argv[1] if len(sys.argv) > 1 else "data/genetic_publications.csv"
    print(rank_countries(load_data(path)).to_string(index=False))
