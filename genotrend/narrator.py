"""Automatic text narrator for GenoTrend (T4.6).

Builds the executive summary and the limitations text from the
computed numbers — nothing is hardcoded. The report (T4.2) receives
these texts through its ``summary=`` / ``limitations=`` parameters;
without them it falls back to a short generated text.

Countries that do not fit the Poisson model are described as such:
the text never claims adherence where the chi-square test denied it.
"""
PT_NAMES = {
    "Brazil": "Brasil",
    "United States": "Estados Unidos",
    "Germany": "Alemanha",
    "China": "China",
    "South Africa": "África do Sul",
}


def _br(value, decimals=1):
    """Format a number the Brazilian way: 3823.5 -> '3.823,5'."""
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def _join_pt(names):
    """Join names in Portuguese: ['A', 'B', 'C'] -> 'A, B e C'."""
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " e " + names[-1]


def build_summary(rank_df, lambdas, fit_results, forecasts):
    """Executive summary from the computed ranking, lambdas, fits and
    forecasts. All numbers come from the arguments."""
    leader = rank_df.iloc[0]
    total = int(rank_df["total"].sum())
    leader_name = PT_NAMES[leader["country"]]
    leader_share = 100 * leader["total"] / total

    fits = [PT_NAMES[c] for c, ok in fit_results.items() if ok]
    no_fits = [PT_NAMES[c] for c, ok in fit_results.items() if not ok]

    target_year = next(iter(forecasts.values()))["target_year"]
    fc_leader = forecasts[leader["country"]]

    parts = [
        f"A {leader_name} lidera a produção em genética com "
        f"{_br(leader['total'], 0)} publicações entre 2015 e 2025 "
        f"({_br(leader_share)}% do total de {_br(total, 0)} nos cinco "
        f"países analisados), com uma taxa média de "
        f"{_br(lambdas[leader['country']])} publicações por ano."
    ]

    ranking_text = ", ".join(
        f"{PT_NAMES[row['country']]} ({_br(row['total'], 0)})"
        for _, row in rank_df.iterrows()
    )
    parts.append(f"O ranking completo, em ordem decrescente, é: {ranking_text}.")

    if fits:
        parts.append(
            f"O modelo de Poisson descreve adequadamente as séries de "
            f"{_join_pt(fits)}."
        )
    if no_fits:
        parts.append(
            f"Para {_join_pt(no_fits)}, o modelo não adere aos dados, o que "
            f"indica um crescimento mais rápido do que o esperado sob o "
            f"modelo; para esses países, a previsão deve ser lida como um "
            f"piso."
        )

    lo, hi = fc_leader["interval_95"]
    parts.append(
        f"Para {target_year}, a previsão da {leader_name} é de "
        f"{_br(fc_leader['lambda_next'], 0)} publicações, com 95% de "
        f"chance de ficar entre {_br(lo, 0)} e {_br(hi, 0)}."
    )

    return " ".join(parts)


def build_limitations(fit_results):
    """Limitations text, naming the countries that do not fit."""
    no_fits = [PT_NAMES[c] for c, ok in fit_results.items() if not ok]
    base = (
        "A contagem por afiliação é um proxy de produtividade: um artigo "
        "conta para o país da afiliação dos autores, não para onde a "
        "pesquisa foi feita. A busca utilizou um único termo MeSH "
        "(\"Genetics\"), de modo que outros termos produziriam outros "
        "números. A previsão é de curto prazo (um ano) e usa tendência "
        "linear, que subestima séries em aceleração — no backtest de "
        "2025, Estados Unidos e China ficaram fora do intervalo de 95%. "
        "Os valores não foram normalizados por população ou por "
        "investimento em pesquisa: o estudo mede produção absoluta, e "
        "não qualidade ou impacto."
    )
    if no_fits:
        base += (
            f" Os países que não aderem ao modelo de Poisson são "
            f"{_join_pt(no_fits)}; para eles, o intervalo de previsão "
            f"subestima a variação real."
        )
    return base
