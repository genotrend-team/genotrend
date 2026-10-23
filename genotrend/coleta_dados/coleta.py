import json
import logging
import requests

# Configuração de logs para acompanhar a execução no terminal
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def carregar_configuracao():
    """Lê as configurações de países a partir do config.json."""
    try:
        with open("config.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.critical("Arquivo 'config.json' não encontrado na pasta atual.")
        raise


def buscar_contagem_pubmed(query):
    """Consulta o PubMed via API E-utilities e retorna a contagem exata de artigos."""
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json"
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()  # Lança erro se o HTTP for 4xx/5xx

        data = response.json()

        if "esearchresult" in data and "count" in data["esearchresult"]:
            return int(data["esearchresult"]["count"])
        else:
            raise KeyError(f"Estrutura inesperada na resposta do PubMed: {data}")

    except Exception as e:
        logger.critical(f"Falha de rede/API ao executar a query '{query}': {e}")
        raise  # 🛑 Interrompe a coleta para impedir que zeros falsos contaminem a média


def executar_coleta():
    config = carregar_configuracao()
    paises = config.get("paises", [])
    anos = range(2010, 2024)  # Ajuste o intervalo de anos conforme o projeto

    resultados = []

    for pais in paises:
        for ano in anos:
            # 1. Query ajustada com termos MeSH qualificados e data de publicação oficial
            query = f'("Genetics"[MeSH Terms]) AND {pais}[Affiliation] AND {ano}[Date - Publication]'

            logger.info(f"Coletando: País={pais} | Ano={ano}")
            contagem = buscar_contagem_pubmed(query)

            resultados.append({
                "pais": pais,
                "ano": ano,
                "artigos": contagem
            })

    return resultados


if __name__ == "__main__":
    dados = executar_coleta()
    logger.info("Coleta concluída com sucesso!")
