"""Charts for GenoTrend (T4.1).

Four matplotlib functions, all saving PNG files to output/ (ignored
by git; regenerate with `python -m genotrend.visualization`).
Standard: figsize (10, 6), tight_layout, dpi 120, all text in
Portuguese.
"""
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from genotrend.forecasting import predict_next_year
from genotrend.poisson_model import estimate_lambda, pmf


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_ranking(df, path):
    """Horizontal bars: total publications 2015–2025, largest first."""
    totals = df.groupby("country")["publications"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(totals.index, totals.values)
    ax.set_xlabel("Publicações (2015–2025)")
    ax.set_title("Ranking de publicações em genética por país")
    for i, value in enumerate(totals.values):
        ax.text(value, i, f" {value:,d}".replace(",", "."), va="center")
    _save(fig, path)


def plot_timeseries(df, path):
    """One line per country, 2015–2025 (all complete years)."""
    fig, ax = plt.subplots(figsize=(10, 6))
    for country, sub in df.groupby("country"):
        sub = sub.sort_values("year")
        ax.plot(sub["year"], sub["publications"], marker="o", label=country)
    ax.set_xlabel("Ano")
    ax.set_ylabel("Publicações")
    ax.set_title("Publicações em genética por ano")
    ax.legend()
    _save(fig, path)


def plot_pmf(df, country, path):
    """Bars of P(X = k) for k up to ~2λ, with lambda from the country series."""
    sub = df[df["country"] == country].sort_values("year")
    lam = estimate_lambda(sub["publications"].tolist())
    ks = list(range(0, int(2 * lam) + 1))
    probs = [pmf(k, lam) for k in ks]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(ks, probs, width=1)
    ax.set_xlabel("k (publicações em um ano)")
    ax.set_ylabel("P(X = k)")
    ax.set_title(f"Distribuição de Poisson — {country} (λ ≈ {lam:,.1f})".replace(",", "X").replace(".", ",").replace("X", "."))
    _save(fig, path)


def plot_forecast(df, country, target_year, path):
    """History plus the forecast point with its 95% interval."""
    sub = df[df["country"] == country].sort_values("year")
    result = predict_next_year(df, country, target_year)
    lo, hi = result["interval_95"]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(sub["year"], sub["publications"], marker="o", label="Observado")
    ax.errorbar(
        [target_year],
        [result["lambda_next"]],
        yerr=[[result["lambda_next"] - lo], [hi - result["lambda_next"]]],
        fmt="s",
        capsize=5,
        label=f"Previsão {target_year} (IC 95%)",
    )
    ax.set_xlabel("Ano")
    ax.set_ylabel("Publicações")
    ax.set_title(f"Previsão para {country} — {target_year}")
    ax.legend()
    _save(fig, path)


def generate_all(df, out_dir="output"):
    """Generate the 4 PNGs (pmf and forecast use Brazil as example)."""
    import os

    os.makedirs(out_dir, exist_ok=True)
    plot_ranking(df, f"{out_dir}/ranking.png")
    plot_timeseries(df, f"{out_dir}/timeseries.png")
    plot_pmf(df, "Brazil", f"{out_dir}/pmf_brasil.png")
    plot_forecast(df, "Brazil", 2026, f"{out_dir}/forecast_brasil.png")


if __name__ == "__main__":
    data = pd.read_csv("data/genetic_publications.csv")
    generate_all(data)
    print("OK: 4 PNGs em output/")
