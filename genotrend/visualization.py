"""Charts for GenoTrend (T4.1).

Four matplotlib functions, all saving PNG files to output/ (ignored
by git; regenerate with `python -m genotrend.visualization`).
Standard: tight_layout, dpi 120, all text in Portuguese. Every chart
covers the five countries — none is Brazil-only.
"""
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from genotrend.forecasting import predict_next_year
from genotrend.poisson_model import estimate_lambda, pmf

PT_NAMES = {
    "Brazil": "Brasil",
    "United States": "Estados Unidos",
    "Germany": "Alemanha",
    "China": "China",
    "South Africa": "África do Sul",
}

COUNTRIES = ["Brazil", "United States", "Germany", "China", "South Africa"]

COLORS = {
    "Brazil": "#2E9E5B",
    "United States": "#3B7DD8",
    "Germany": "#E0A800",
    "China": "#D84B3B",
    "South Africa": "#7D5BA6",
}


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_ranking(df, path):
    """Horizontal bars: total publications 2015–2025, largest first."""
    totals = df.groupby("country")["publications"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = [COLORS.get(c, "#3B7DD8") for c in totals.index]
    ax.barh([PT_NAMES.get(c, c) for c in totals.index], totals.values,
            color=colors)
    ax.set_xlabel("Publicações (2015–2025)")
    ax.set_title("Ranking de publicações em genética por país")
    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)
    for i, value in enumerate(totals.values):
        ax.text(value, i, f" {value:,d}".replace(",", "."), va="center")
    _save(fig, path)


def plot_timeseries(df, path):
    """One line per country, 2015–2025 (all complete years)."""
    fig, ax = plt.subplots(figsize=(10, 6))
    for country, sub in df.groupby("country"):
        sub = sub.sort_values("year")
        ax.plot(sub["year"], sub["publications"], marker="o",
                color=COLORS.get(country), label=PT_NAMES.get(country, country))
    ax.set_xlabel("Ano")
    ax.set_ylabel("Publicações")
    ax.set_title("Publicações em genética por ano")
    ax.grid(alpha=0.3)
    ax.legend()
    _save(fig, path)


def plot_pmf_all(df, path):
    """One PMF panel per country (5 panels), each on its own scale."""
    fig, axes = plt.subplots(2, 3, figsize=(13, 8))
    axes = axes.flatten()
    for ax, country in zip(axes, COUNTRIES):
        sub = df[df["country"] == country].sort_values("year")
        lam = estimate_lambda(sub["publications"].tolist())
        spread = 4 * lam ** 0.5
        lo = max(0, int(lam - spread))
        hi = int(lam + spread) + 1
        ks = list(range(lo, hi + 1))
        probs = [pmf(k, lam) for k in ks]
        ax.bar(ks, probs, width=1, color=COLORS.get(country, "#3B7DD8"))
        ax.set_title(
            f"{PT_NAMES.get(country, country)} (λ ≈ {lam:,.1f})"
            .replace(",", "X").replace(".", ",").replace("X", ".")
        )
        ax.set_xlabel("k (publicações em um ano)")
        ax.set_ylabel("P(X = k)")
        ax.grid(axis="y", alpha=0.3)
    axes[-1].axis("off")
    fig.suptitle("Distribuição de Poisson por país", fontsize=15)
    _save(fig, path)


def plot_forecast_all(df, target_year, path):
    """Forecast bars for the five countries with 95% interval error bars."""
    results = {c: predict_next_year(df, c, target_year) for c in COUNTRIES}
    order = sorted(COUNTRIES, key=lambda c: results[c]["lambda_next"])
    values = [results[c]["lambda_next"] for c in order]
    lows = [results[c]["lambda_next"] - results[c]["interval_95"][0]
            for c in order]
    highs = [results[c]["interval_95"][1] - results[c]["lambda_next"]
             for c in order]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh([PT_NAMES.get(c, c) for c in order], values,
            xerr=[lows, highs], capsize=4,
            color=[COLORS.get(c, "#3B7DD8") for c in order],
            error_kw={"ecolor": "#333333", "alpha": 0.7})
    ax.set_xlabel(f"Publicações previstas em {target_year} (IC 95%)")
    ax.set_title(f"Previsão para {target_year} por país")
    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)
    for i, value in enumerate(values):
        ax.text(value, i, f" {value:,.0f}".replace(",", "."), va="center")
    _save(fig, path)


def generate_all(df, out_dir="output"):
    """Generate the 4 PNGs, each covering the five countries."""
    import os

    os.makedirs(out_dir, exist_ok=True)
    plot_ranking(df, f"{out_dir}/ranking.png")
    plot_timeseries(df, f"{out_dir}/timeseries.png")
    plot_pmf_all(df, f"{out_dir}/pmf_paises.png")
    plot_forecast_all(df, 2026, f"{out_dir}/forecast_paises.png")


if __name__ == "__main__":
    data = pd.read_csv("data/genetic_publications.csv")
    generate_all(data)
    print("OK: 4 PNGs em output/")
