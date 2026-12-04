"""Charts for GenoTrend (T4.1).

Four matplotlib functions, all saving PNG files to output/ (ignored
by git; regenerate with `python -m genotrend.visualization`).
Standard: tight_layout, dpi 120, all text in Portuguese. Every chart
covers the five countries — none is Brazil-only. The PMF chart puts
all five distributions on one shared scale so their shapes and
spreads can be compared directly; the forecast chart shows, per
country, the observed history plus the 2026 point with its 95%
interval.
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


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.25)
    ax.set_axisbelow(True)


def plot_ranking(df, path):
    """Horizontal bars: total publications 2015–2025, largest first."""
    totals = df.groupby("country")["publications"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = [COLORS.get(c, "#3B7DD8") for c in totals.index]
    ax.barh([PT_NAMES.get(c, c) for c in totals.index], totals.values,
            color=colors)
    ax.set_xlabel("Publicações (2015–2025)")
    ax.set_title("Ranking de publicações em genética por país")
    _style(ax)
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
    _style(ax)
    ax.legend()
    _save(fig, path)


def plot_pmf_all(df, path):
    """The five Poisson distributions on ONE shared scale.

    Same x-axis for every country, so the difference in location and
    spread between them is visible at a glance: China sits far to the
    right and wide; the others cluster on the left.
    """
    fig, ax = plt.subplots(figsize=(11, 6.5))
    x_max = 0
    curves = {}
    for country in COUNTRIES:
        sub = df[df["country"] == country].sort_values("year")
        lam = estimate_lambda(sub["publications"].tolist())
        spread = 4 * lam ** 0.5
        lo = max(0, int(lam - spread))
        hi = int(lam + spread) + 1
        ks = list(range(lo, hi + 1))
        curves[country] = (lam, ks, [pmf(k, lam) for k in ks])
        x_max = max(x_max, hi)
    for country in COUNTRIES:
        lam, ks, probs = curves[country]
        color = COLORS.get(country, "#3B7DD8")
        label = (
            f"{PT_NAMES.get(country, country)} (λ ≈ {lam:,.1f})"
            .replace(",", "X").replace(".", ",").replace("X", ".")
        )
        ax.plot(ks, probs, color=color, linewidth=2, label=label)
        ax.fill_between(ks, probs, color=color, alpha=0.15)
    ax.set_xlim(0, x_max)
    ax.set_xlabel("k (publicações em um ano)")
    ax.set_ylabel("P(X = k)")
    ax.set_title("Distribuição de Poisson por país — escala única")
    _style(ax)
    ax.legend()
    _save(fig, path)


def plot_forecast_all(df, target_year, path):
    """One panel per country: history plus the forecast point (IC 95%)."""
    fig, axes = plt.subplots(2, 3, figsize=(13, 8))
    axes = axes.flatten()
    for ax, country in zip(axes, COUNTRIES):
        sub = df[df["country"] == country].sort_values("year")
        result = predict_next_year(df, country, target_year)
        lo, hi = result["interval_95"]
        color = COLORS.get(country, "#3B7DD8")
        ax.plot(sub["year"], sub["publications"], marker="o",
                color=color, label="Observado")
        ax.errorbar(
            [target_year],
            [result["lambda_next"]],
            yerr=[[result["lambda_next"] - lo], [hi - result["lambda_next"]]],
            fmt="s",
            color="#333333",
            ecolor="#333333",
            capsize=4,
            label=f"Previsão {target_year} (IC 95%)",
        )
        ax.set_title(PT_NAMES.get(country, country))
        ax.set_xlabel("Ano")
        ax.set_ylabel("Publicações")
        _style(ax)
        ax.legend(fontsize=8)
    axes[-1].axis("off")
    fig.suptitle(f"Histórico e previsão para {target_year} por país",
                 fontsize=15)
    _save(fig, path)


def generate_all(df, out_dir="output", target_year=2026):
    """Generate the 4 PNGs, each covering the five countries."""
    import os

    os.makedirs(out_dir, exist_ok=True)
    plot_ranking(df, f"{out_dir}/ranking.png")
    plot_timeseries(df, f"{out_dir}/timeseries.png")
    plot_pmf_all(df, f"{out_dir}/pmf_paises.png")
    plot_forecast_all(df, target_year, f"{out_dir}/forecast_paises.png")


if __name__ == "__main__":
    data = pd.read_csv("data/genetic_publications.csv")
    generate_all(data)
    print("OK: 4 PNGs em output/")
