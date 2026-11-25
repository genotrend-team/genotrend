"""Basic CLI for GenoTrend (T3.2).

Usage (from the repository root):
    python -m genotrend.cli --country Brazil
    python -m genotrend.cli --all

Shows lambda, the 95% interval, the ranking position and the 2026
forecast. All output is in Portuguese.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

from genotrend.forecasting import predict_next_year
from genotrend.poisson_model import estimate_lambda, interval_95

COUNTRIES = ["Brazil", "United States", "Germany", "China", "South Africa"]
TARGET_YEAR = 2026


def _br(value, decimals=1):
    """Format a number the Brazilian way: 3823.5 -> '3.823,5'."""
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def _load_data():
    # TODO T2.3: trocar por genotrend.data_loader.load_data quando o
    # loader existir.
    path = Path(__file__).resolve().parents[1] / "data" / "genetic_publications.csv"
    return pd.read_csv(path)


def _ranking_position(df, country):
    # TODO T3.4: trocar por genotrend.ranking quando o módulo existir.
    totals = df.groupby("country")["publications"].sum().sort_values(ascending=False)
    ordered = list(totals.index)
    return ordered.index(country) + 1, int(totals[country])


def _show_country(df, country):
    sub = df[df["country"] == country].sort_values("year")
    lam = estimate_lambda(sub["publications"].tolist())
    lo, hi = interval_95(lam)
    position, total = _ranking_position(df, country)
    forecast = predict_next_year(df, country, TARGET_YEAR)
    flo, fhi = forecast["interval_95"]
    print(f"País: {country}")
    print(f"λ (média 2015–2025): {_br(lam)}")
    print(f"Intervalo 95% (histórico): {lo} – {hi}")
    print(f"Posição no ranking: {position}º de {len(COUNTRIES)} (total: {_br(total, 0)} publicações)")
    print(
        f"Previsão {TARGET_YEAR}: λ ≈ {_br(forecast['lambda_next'])} "
        f"(esperado: {_br(forecast['expected'])}; IC 95%: {flo} – {fhi})"
    )


def build_parser():
    parser = argparse.ArgumentParser(
        description="GenoTrend: publicações em genética por país."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--country", help="mostrar um país (ex.: Brazil)")
    group.add_argument("--all", action="store_true", help="mostrar os 5 países")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    df = _load_data()
    if args.all:
        for i, country in enumerate(COUNTRIES):
            if i:
                print()
            _show_country(df, country)
        return 0
    if args.country not in COUNTRIES:
        print(f"País inválido: {args.country}.", file=sys.stderr)
        print(f"Países válidos: {', '.join(COUNTRIES)}.", file=sys.stderr)
        return 2
    _show_country(df, args.country)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
