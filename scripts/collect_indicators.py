# ============================================================
# GENOTREND - COLETA DE INDICADORES POR PAÍS E ANO
# ============================================================
# 
# OBJETIVO:
# Coletar dados populacionais, econômicos, científicos e de
# saúde para cinco países, no período de 2015 a 2024.
# 
# FONTE:
# API oficial do Banco Mundial.
# 
# INDICADORES:
# 1. População total.
# 2. PIB per capita em dólares correntes.
# 3. Investimento em pesquisa e desenvolvimento (% do PIB).
# 4. Gastos correntes em saúde (% do PIB).
# 5. Pesquisadores em P&D por milhão de habitantes.
# 
# (O IDH será integrado posteriormente usando dados do PNUD).
# 
# ARQUIVO GERADO:
# data/indicadores_paises.csv
#============================================================

# ------------------------------------------------------------
# 1. IMPORTAÇÃO DAS BIBLIOTECAS
# ------------------------------------------------------------

import csv                                            # Importa a biblioteca para trabalhar com arquivos CSV (dados em tabela)
import json                                           # Importa a biblioteca que interpreta respostas JSON.
import time                                           # Permite manipular tempo, adicionar pausas e medir intervalos.

from pathlib import Path                              # Path facilita a criação e a manipulação de caminhos de arquivos.
from urllib.request import Request, urlopen           # Permite enviar requisições HTTP e abrir recursos/URLs da internet.
from urllib.error import HTTPError, URLError          # Importa erros que podem ocorrer durante as requisições HTTP.
from urllib.parse import urlencode                    # Permite formatar e codificar parâmetrosem formato de URL.

# ------------------------------------------------------------
# 2. CONFIGURAÇÕES
# ------------------------------------------------------------

PASTA = Path("data")
PASTA.mkdir(exist_ok=True) 
ARQUIVO_SAIDA = PASTA/"indicators_countries"
URL_BASE = "https://api.worldbank.org/v2"
ANO_INICIAL = 2015
ANO_FINAL = 2025

PAISES = {
    "BRA": "Brasil",
    "USA": "Estados Unidos",
    "DEU": "Alemanha",
    "CHN": "China",
    "ZAF": "África do Sul",
}
# As chaves são códigos ISO de três letras utilizados pelo Banco Mundial.


INDICADORES = {
    "population": "SP.POP.TOTL",                         # População total do país. 
    "gdp_per_capita_usd": "NY.GDP.PCAP.CD",              # PIB per capita em dólares americanos correntes.
    "rd_expenditure_pct_gdp": "GB.XPD.RSDV.GD.ZS",       # Investimento em pesquisa e desenvolvimento como percentual do PIB.
    "health_expenditure_pct_gdp": "SH.XPD.CHEX.GD.ZS",   # Gastos correntes em saúde como percentual do PIB.
    "researchers_per_million": "SP.POP.SCIE.RD.P6",      # Pesquisadores em pesquisa e desenvolvimento por milhão de habitantes.
}

# ------------------------------------------------------------
# 3. CONSULTA A UM INDICADOR
# ------------------------------------------------------------

def consultar_banco_mundial(codigo_pais, codigo_indicador):    
    # Busca um indicador para um país entre 2015 e 2024
    # e retorna um dicionário com o ano e o valor encontrado
    # Exemplo:
    # {
    #     "2015": 204471769,
    #     "2016": 206163058
    # }

    url = (f"{URL_BASE}/country/{codigo_pais}/indicator/{codigo_indicador}")
    parametros = {
        "date": f"{ANO_INICIAL}:{ANO_FINAL}",
        "format": "json",
        "per_page": 1000,
    }

    endereco = f"{url}?{urlencode(parametros)}"

    requisicao = Request(
        endereco,
        headers= {"User-Agent": "GenoTrend/1.0"},
    )
    # Montagem do endereço da API com o pais e o indicador
    # e a criação e envio da requisição, informando um identificador do programa.

    with urlopen(
        requisicao,
        timeout=40
    ) as resposta:
        dados =json.loads(resposta.read().decode("utf-8")
        )

    resultados = {}

    if not isinstance(dados, list) or len(dados) < 2:    
        return resultados

    observacoes = dados[1]

    # A resposta normalmente contém metadados na primeira posição
    # e observações na segunda posição.
    # Se não houver observações, retorna o dicionário vazio. 

    if observacoes is None:
        return resultados

    for observacao in observacoes:
        ano = observacao.get("date")
        valor = observacao.get("value")

        if ano:
            resultados[str(ano)] = valor

    # Percorre todas as observações recebidas e guarda
    # o valor do indicador somente quando existe um ano informado.

    return resultados

# ------------------------------------------------------------
# 4. COLETA DE INDICADORES
# ------------------------------------------------------------

def coletar_indicadores():
    # Para cada país:
    #
    # 1. Cria uma linha para cada ano.
    # 2. Consulta os cinco indicadores.
    # 3. Coloca cada resultado no país e ano correspondentes.

    dados_finais = {}

    for codigo_pais, nome_pais in PAISES.items():
        print(f"\nColetando dados: {nome_pais}")

        for ano in range(ANO_INICIAL, ANO_FINAL + 1):
            chave = (codigo_pais, ano)
            # Identificador de cada linha

            dados_finais[chave] = {
                "country_code": codigo_pais,
                "country": nome_pais,
                "year": ano,
                # Indicadores que serão preenchidos pela API.
                "population": "",
                "gdp_per_capita_usd": "",
                "rd_expenditure_pct_gdp": "",
                "health_expenditure_pct_gdp": "",
                "researchers_per_million": "",
                # Estimativa calculada depois da coleta.
                "researchers_estimated_total": "",
                # O IDH será integrado em uma etapa posterior.
                "hdi": "",
            }
            # Cria uma linha para cada ano e país (50 linhas) e
            # cria os campos que serão preenchidos durante a coleta.
            
        for nome_indicador, codigo_indicador in INDICADORES.items():
            try:
                valores = consultar_banco_mundial(codigo_pais, codigo_indicador)

                for ano_texto, valor in valores.items():
                    ano = int(ano_texto)
                    chave = (codigo_pais, ano)

                    if chave not in dados_finais:
                        continue

                    if valor is None:
                        dados_finais[chave][nome_indicador] = "" 

                    else:
                        dados_finais[chave][nome_indicador] = valor 

                print(f"  OK: {nome_indicador}")
        # Consulta cada indicador para o país atual com a função da API
        # e guarda o valor recebido em seu respectivo campo.

            except (HTTPError,URLError,TimeoutError,OSError,ValueError,json.JSONDecodeError,) as erro:
                print(f" ERRO em {nome_indicador}: {erro}")

            time.sleep(0.2)
            # Se a consulta falhar, informa o erro e continua
            # tentando coletar os outros indicadores.

    return dados_finais

def calcular_total_estimado_pesquisadores(linha):
    # Estima o número total de pesquisadores no país.
    # Fórmula:
    #
    # população x pesquisadores por milhão / 1.000.000

    populacao = linha["population"]
    pesquisadores_por_milhao = linha["researchers_per_million"]
 
    if populacao == "" or pesquisadores_por_milhao == "":
        return ""

    try:
        total = (float(populacao)*float(pesquisadores_por_milhao)/1_000_000)
        return round(total)

    except (ValueError, TypeError):
        return ""

# ------------------------------------------------------------
# 5. SALVAMENTO DOS RESULTADOS EM CSV
# ------------------------------------------------------------

def salvar_csv (dados_finais):

    colunas = [
        "country_code",
        "country",
        "year",
        "population",
        "gdp_per_capita_usd",
        "rd_expenditure_pct_gdp",
        "health_expenditure_pct_gdp",
        "researchers_per_million",
        "researchers_estimated_total",
        "hdi",
    ]

    linhas = [
        dados_finais[chave]
        for chave in sorted(
            dados_finais.keys(),
            key=lambda item: (item[0], item[1]),
        )
    ]
    # Define a ordem das colunas e
    # transforma o dicionário em uma lista de linhas.
    # A ordenação organiza os registros por país e ano.

    for linha in linhas:
        linha["researchers_estimated_total"] = (calcular_total_estimado_pesquisadores(linha))
    # Calcula a estimativa de pesquisadores em cada linha.

    with open(
        ARQUIVO_SAIDA, "w", newline="", encoding="utf-8-sig"
    ) as arquivo:

        escritor = csv.DictWriter(
            arquivo,
            fieldnames= colunas,
            delimiter= ";",
        )

        escritor.writeheader()
        escritor.writerows(linhas)

    print("\n" + "="*60)
    print("COLETA FINALIZADA")
    print("="*60)

    print(f"Países configurados: {len(PAISES)}")
    print(f"Período: {ANO_INICIAL} a {ANO_FINAL}")
    print(f"Linhas preparadas: {len(linhas)}")
    print(f"Arquivo gerado: {ARQUIVO_SAIDA}")
    print("="*60)

# ------------------------------------------------------------
# 6. FUNÇÃO PRINCIPAL
# ------------------------------------------------------------
    
def main():

    print("="*60)
    print("GENOTREND - COLETA DE INDICADORES")
    print("="*60)

    dados = coletar_indicadores()
    salvar_csv(dados)

if __name__ == "__main__":
    main()