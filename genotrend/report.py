"""Report builder for GenoTrend (T4.2).

Builds ``output/report.html`` with no external library: an f-string
template, UTF-8 meta and the 4 charts embedded as base64 images.

Sections: resumo executivo, metodologia, ranking, Poisson por país,
previsão, limitações. The executive summary and the limitations can
be passed in (they come from ``narrator.py``, T4.6, when it lands);
without them, a short text is generated from the computed numbers,
so the report is always complete. Every chart and table covers the
five countries.
"""
import base64
import html
from pathlib import Path

from genotrend.data_loader import complete_years, load_data
from genotrend.forecasting import predict_next_year
from genotrend.poisson_model import (
    chi_square,
    dispersion_index,
    estimate_lambda,
    fits_poisson,
)
from genotrend.ranking import rank_countries
from genotrend.visualization import generate_all

COUNTRIES = ["Brazil", "United States", "Germany", "China", "South Africa"]
TARGET_YEAR = 2026


def _br(value, decimals=1):
    """Format a number the Brazilian way: 3823.5 -> '3.823,5'."""
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def _img_uri(path):
    data = base64.b64encode(Path(path).read_bytes()).decode("ascii")
    return f"data:image/png;base64,{data}"


PT_NAMES = {
    "Brazil": "Brasil",
    "United States": "Estados Unidos",
    "Germany": "Alemanha",
    "China": "China",
    "South Africa": "África do Sul",
}


def _default_summary(df, rank, fits):
    leader = rank.iloc[0]
    total = int(rank["total"].sum())
    n_fits = sum(1 for v in fits.values() if v)
    no_fit = [PT_NAMES[c] for c, v in fits.items() if not v]
    no_fit_text = (
        f" {', '.join(no_fit)} não aderem e são tratadas como achado, "
        f"não como erro."
        if no_fit
        else " Todos os países aderem ao modelo neste período."
    )
    return (
        f"A {PT_NAMES[leader['country']]} lidera a produção em genética com "
        f"{_br(leader['total'], 0)} publicações entre 2015 e 2025, de um total "
        f"de {_br(total, 0)} nos cinco países analisados. O modelo de Poisson "
        f"adere às séries de {n_fits} dos 5 países;{no_fit_text} A previsão "
        f"para 2026 usa a tendência linear de cada país combinada ao modelo "
        f"de Poisson."
    )


def _default_limitations(fits):
    no_fit = [PT_NAMES[c] for c, v in fits.items() if not v]
    no_fit_text = (
        f"Os países que não aderem ao modelo são {', '.join(no_fit)}; "
        f"para eles, o intervalo de previsão subestima a variação real."
        if no_fit
        else "Todos os países aderem ao modelo neste período."
    )
    return (
        "A contagem por afiliação é um proxy de produtividade: um artigo "
        "conta para o país da afiliação dos autores, não para onde a "
        "pesquisa foi feita. A previsão é de curto prazo (um ano) e usa "
        "tendência linear, que subestima séries em aceleração — no backtest "
        "de 2025, EUA e China ficaram fora do intervalo de 95%. "
        + no_fit_text
    )


def build_report(df, output_path="output/report.html", summary=None,
                 limitations=None, target_year=TARGET_YEAR):
    """Build the HTML report and return its path."""
    out_path = Path(output_path)
    out_dir = out_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    complete = complete_years(df)

    rank = rank_countries(complete)
    fits = {}
    poisson_rows = []
    for country in COUNTRIES:
        counts = complete[complete["country"] == country].sort_values("year")[
            "publications"
        ].tolist()
        lam = estimate_lambda(counts)
        chi2, dfree = chi_square(counts, lam)
        fits[country] = fits_poisson(counts, lam)
        poisson_rows.append(
            {
                "country": country,
                "lambda": lam,
                "dispersion": dispersion_index(counts),
                "chi2": chi2,
                "df": dfree,
                "fits": fits[country],
            }
        )

    forecasts = {
        country: predict_next_year(complete, country, target_year)
        for country in COUNTRIES
    }

    generate_all(complete, str(out_dir))
    images = {
        name: _img_uri(out_dir / f"{name}.png")
        for name in ["ranking", "timeseries", "pmf_brasil", "forecast_brasil"]
    }

    if summary is None:
        summary = _default_summary(complete, rank, fits)
    if limitations is None:
        limitations = _default_limitations(fits)

    rank_rows = "\n".join(
        f"<tr><td>{i + 1}º</td><td>{PT_NAMES[row['country']]}</td>"
        f"<td>{_br(row['total'], 0)}</td>"
        f"<td>{_br(row['mean_yearly'])}</td>"
        f"<td>{_br(row['lambda'])}</td></tr>"
        for i, (_, row) in enumerate(rank.iterrows())
    )
    poisson_rows_html = "\n".join(
        f"<tr><td>{PT_NAMES[r['country']]}</td><td>{_br(r['lambda'])}</td>"
        f"<td>{_br(r['dispersion'], 2)}</td>"
        f"<td>{_br(r['chi2'], 2)}</td><td>{r['df']}</td>"
        f"<td>{'Sim' if r['fits'] else 'Não'}</td></tr>"
        for r in poisson_rows
    )
    forecast_rows = "\n".join(
        f"<tr><td>{PT_NAMES[country]}</td>"
        f"<td>{_br(forecasts[country]['lambda_next'])}</td>"
        f"<td>{forecasts[country]['interval_95'][0]} – "
        f"{forecasts[country]['interval_95'][1]}</td></tr>"
        for country in COUNTRIES
    )

    report_html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>GenoTrend — Relatório</title>
<style>
body {{ font-family: sans-serif; max-width: 900px; margin: 2em auto; padding: 0 1em; line-height: 1.5; }}
h1 {{ font-size: 1.8em; }} h2 {{ font-size: 1.3em; margin-top: 1.5em; }}
table {{ border-collapse: collapse; width: 100%; margin: 1em 0; }}
th, td {{ border: 1px solid #ccc; padding: 0.4em 0.6em; text-align: left; }}
th {{ background: #f0f0f0; }}
img {{ max-width: 100%; margin: 1em 0; }}
</style>
</head>
<body>
<h1>GenoTrend — Produtividade em pesquisa genética por país</h1>
<p>Período: 2015–2025 · Fonte: PubMed (MeSH "Genetics", afiliação por país)</p>

<h2>1. Resumo executivo</h2>
<p>{html.escape(summary)}</p>

<h2>2. Metodologia</h2>
<p>
O GenoTrend analisa a produção científica em genética de cinco países:
Brasil, Estados Unidos, Alemanha, China e África do Sul, no período de
2015 a 2025. A fonte principal dos dados é o PubMed, por meio da API
E-utilities do NCBI. A coleta utiliza o termo MeSH "Genetics" e a
afiliação institucional dos autores para identificar as publicações
associadas a cada país e ano.
</p>
<p>
Após a coleta, os dados são carregados e submetidos a verificações de
consistência, incluindo a presença de colunas obrigatórias, valores
não negativos, contagens inteiras e continuidade dos anos. As análises
consideram apenas os registros identificados como anos completos.
</p>
<p>
Para estudar o comportamento das publicações ao longo do tempo, o
projeto utiliza a distribuição de Poisson. O parâmetro λ (lambda) é
estimado pela média aritmética das contagens anuais de cada país.
A aderência dos dados à distribuição é avaliada por meio de um teste
qui-quadrado, com nível de significância de 5% e comparação com valores
críticos de 95%.
</p>
<p>
O ranking dos países é construído pela soma das publicações registradas
nos anos completos, em ordem decrescente. A média anual e o parâmetro
λ também são apresentados como medidas complementares.
</p>
<p>
Por fim, as previsões são calculadas a partir de uma tendência linear,
ajustada pelo método dos mínimos quadrados às contagens anuais de cada
país. A projeção para o ano-alvo é utilizada como parâmetro λ da
distribuição de Poisson, que fornece o valor esperado, o intervalo de
95% e as probabilidades associadas às possíveis quantidades de
publicações.
</p>
<p>
O fluxo geral do projeto compreende: coleta dos dados, validação,
seleção dos anos completos, estimação de λ, avaliação da aderência,
construção do ranking e previsão de publicações futuras.
</p>



<h2>3. Ranking</h2>
<table>
<tr><th>#</th><th>País</th><th>Total</th><th>Média/ano</th><th>λ</th></tr>
{rank_rows}
</table>
<img src="{images['ranking']}" alt="Ranking de publicações por país">
<img src="{images['timeseries']}" alt="Publicações por ano">

<h2>4. Poisson por país</h2>
<table>
<tr><th>País</th><th>λ</th><th>Dispersão</th><th>χ²</th><th>gl</th><th>Adere?</th></tr>
{poisson_rows_html}
</table>
<img src="{images['pmf_brasil']}" alt="Distribuição de Poisson — Brasil">

<h2>5. Previsão {target_year}</h2>
<table>
<tr><th>País</th><th>λ previsto</th><th>IC 95%</th></tr>
{forecast_rows}
</table>
<img src="{images['forecast_brasil']}" alt="Previsão para o Brasil">
<p>A previsão usa a tendência linear de cada país combinada ao modelo
de Poisson. No backtest de 2025, EUA e China ficaram fora do intervalo
de 95% (aceleraram além da tendência); as previsões de 2026 para esses
dois países devem ser lidas como um piso.</p>

<h2>6. Limitações</h2>
<p>{html.escape(limitations)}</p>
</body>
</html>
"""
    out_path.write_text(report_html, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    data = load_data("data/genetic_publications.csv")
    path = build_report(data)
    print(f"Relatório gerado em {path}")
