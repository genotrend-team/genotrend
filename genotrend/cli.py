"""Final CLI for GenoTrend (T3.2 + T5.1).

Usage (from the repository root):
    python -m genotrend.cli --country Brazil
    python -m genotrend.cli --all
    python -m genotrend.cli --report [--output output/report.html]
    python -m genotrend                       # full pipeline (same as --report)

--country/--all show lambda, the 95% interval, the ranking position
and the 2026 forecast. --report runs the full pipeline: CSV ->
validate -> calculate -> 4 charts -> HTML report. All output is in
Portuguese.
"""
import argparse
import sys
from pathlib import Path

from genotrend.data_loader import complete_years, load_data, validate
from genotrend.forecasting import predict_next_year
from genotrend.narrator import build_limitations, build_summary
from genotrend.poisson_model import estimate_lambda, fits_poisson, interval_95
from genotrend.ranking import rank_countries
from genotrend.report import build_report

COUNTRIES = ["Brazil", "United States", "Germany", "China", "South Africa"]
TARGET_YEAR = 2026
CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "genetic_publications.csv"
DEFAULT_REPORT = "output/report.html"


def _br(value, decimals=1):
    """Format a number the Brazilian way: 3823.5 -> '3.823,5'."""
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def _load_validated():
    """Load the CSV and validate it.

    Returns (df, problems). If the file is missing, df is None and
    problems holds the message telling the user to collect first.
    """
    if not CSV_PATH.exists():
        return None, ["Execute primeiro scripts/collect_pubmed.py"]
    df = load_data(str(CSV_PATH))
    return df, validate(df)


def _ranking_position(rank_df, country):
    position = list(rank_df["country"]).index(country) + 1
    total = int(rank_df.loc[rank_df["country"] == country, "total"].iloc[0])
    return position, total


def _show_country(df, rank_df, country):
    sub = df[df["country"] == country].sort_values("year")
    lam = estimate_lambda(sub["publications"].tolist())
    lo, hi = interval_95(lam)
    position, total = _ranking_position(rank_df, country)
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


def run_pipeline(output=DEFAULT_REPORT):
    """Full pipeline: CSV -> validate -> calculate -> charts -> HTML."""
    df, problems = _load_validated()
    if df is None:
        print(problems[0], file=sys.stderr)
        return 1
    if problems:
        print("CSV inválido:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    complete = complete_years(df)
    rank = rank_countries(complete)
    lambdas = {}
    fit_results = {}
    for country in COUNTRIES:
        counts = complete[complete["country"] == country].sort_values("year")[
            "publications"
        ].tolist()
        lambdas[country] = estimate_lambda(counts)
        fit_results[country] = fits_poisson(counts, lambdas[country])
    forecasts = {
        country: predict_next_year(complete, country, TARGET_YEAR)
        for country in COUNTRIES
    }
    summary = build_summary(rank, lambdas, fit_results, forecasts)
    limitations = build_limitations(fit_results)
    path = build_report(df, output_path=output, summary=summary,
                        limitations=limitations)
    print(f"Relatório gerado em {path}")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="GenoTrend: publicações em genética por país."
    )
    parser.add_argument("--country", help="mostrar um país (ex.: Brazil)")
    parser.add_argument("--all", action="store_true", help="mostrar os 5 países")
    parser.add_argument(
        "--report", action="store_true", help="gerar o relatório HTML completo"
    )
    parser.add_argument(
        "--output",
        default=None,
        help="caminho do relatório (implica --report; padrão: output/report.html)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.report or args.output is not None:
        return run_pipeline(args.output or DEFAULT_REPORT)
    if args.country is None and not args.all:
        print("Use --country, --all ou --report.", file=sys.stderr)
        return 2
    if args.country is not None and args.all:
        print("Use --country ou --all, não os dois.", file=sys.stderr)
        return 2
    df, problems = _load_validated()
    if df is None:
        print(problems[0], file=sys.stderr)
        return 1
    if problems:
        print("CSV inválido:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    # Análises usam só anos completos (um ano incompleto no CSV não
    # pode entrar no λ nem no ranking, como no pipeline).
    complete = complete_years(df)
    rank_df = rank_countries(complete)
    if args.all:
        for i, country in enumerate(COUNTRIES):
            if i:
                print()
            _show_country(complete, rank_df, country)
        return 0
    if args.country not in COUNTRIES:
        print(f"País inválido: {args.country}.", file=sys.stderr)
        print(f"Países válidos: {', '.join(COUNTRIES)}.", file=sys.stderr)
        return 2
    _show_country(complete, rank_df, args.country)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
