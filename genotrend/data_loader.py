import pandas as pd


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, encoding='utf-8-sig')
    df.columns = df.columns.str.strip()
    return df


def validate(df: pd.DataFrame) -> list[str]:
    problems = []

    required_columns = ['country', 'continent', 'year', 'publications', 'complete_year']
    # Colunas usadas pelas verificações abaixo: sem elas não dá para validar.
    critical_columns = ['country', 'year', 'publications', 'complete_year']
    for col in required_columns:
        if col not in df.columns:
            problems.append(f"Coluna obrigatória em falta: {col}")

    if any(col not in df.columns for col in critical_columns):
        return problems

    if not pd.api.types.is_integer_dtype(df['publications']):
        if df['publications'].dropna().apply(lambda x: not isinstance(x, (int, float)) or int(x) != x).any():
            problems.append("A coluna 'publications' contém valores não-inteiros.")

    if (df['publications'] < 0).any():
        problems.append("Existem valores negativos na coluna 'publications'.")

    if (df['publications'] == 0).any():
        problems.append("Alerta: Existem valores iguais a zero em 'publications'.")

    if df.duplicated(subset=['country', 'year']).any():
        problems.append("Existem linhas duplicadas (mesmo país e ano).")

    if not df['complete_year'].isin([True, False]).all():
        problems.append("A coluna 'complete_year' contém valores inválidos (diferentes de True/False).")

    for country, group in df.groupby('country'):
        years = group['year'].sort_values().unique()
        if len(years) > 1:
            expected_years = range(int(years[0]), int(years[-1]) + 1)
            missing = set(expected_years) - set(years)
            if missing:
                problems.append(f"O país '{country}' tem anos ausentes na sequência: {sorted(list(missing))}")

    return problems


def complete_years(df: pd.DataFrame) -> pd.DataFrame:
    return df[df['complete_year'] == True].copy()


def country_series(df: pd.DataFrame, country: str) -> pd.DataFrame:
    df_country = df[df['country'] == country].sort_values('year')
    return df_country.reset_index(drop=True)
