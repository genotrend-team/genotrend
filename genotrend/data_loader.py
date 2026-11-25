import pandas as pd


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, encoding='utf-8-sig')
    df.columns = df.columns.str.strip()
    return df


def validate(df: pd.DataFrame) -> list[str]:
    erros = []

    colunas_obrigatorias = ['country', 'continent', 'year', 'publications', 'complete_year']
    # Colunas usadas pelas verificações abaixo: sem elas não dá para validar.
    colunas_criticas = ['country', 'year', 'publications', 'complete_year']
    for col in colunas_obrigatorias:
        if col not in df.columns:
            erros.append(f"Coluna obrigatória em falta: {col}")

    if any(col not in df.columns for col in colunas_criticas):
        return erros

    if not pd.api.types.is_integer_dtype(df['publications']):
        if df['publications'].dropna().apply(lambda x: not isinstance(x, (int, float)) or int(x) != x).any():
            erros.append("A coluna 'publications' contém valores não-inteiros.")

    if (df['publications'] < 0).any():
        erros.append("Existem valores negativos na coluna 'publications'.")

    if (df['publications'] == 0).any():
        erros.append("Alerta: Existem valores iguais a zero em 'publications'.")

    if not df['complete_year'].isin([True, False]).all():
        erros.append("A coluna 'complete_year' contém valores inválidos (diferentes de True/False).")

    for country, group in df.groupby('country'):
        anos = group['year'].sort_values().unique()
        if len(anos) > 1:
            anos_esperados = range(int(anos[0]), int(anos[-1]) + 1)
            faltando = set(anos_esperados) - set(anos)
            if faltando:
                erros.append(f"O país '{country}' tem anos ausentes na sequência: {sorted(list(faltando))}")

    return erros


def complete_years(df: pd.DataFrame) -> pd.DataFrame:
    return df[df['complete_year'] == True].copy()


def country_series(df: pd.DataFrame, country: str) -> pd.DataFrame:
    df_country = df[df['country'] == country].sort_values('year')
    return df_country.reset_index(drop=True)
