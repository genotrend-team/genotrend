import csv
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import requests

<<<<<<< HEAD
data_execucao = datetime.now(timezone.utc).isoformat()
=======
# Configuração de logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def carregar_configuracao():
    """Lê as configurações a partir do config.json localizado na raiz do projeto."""
    raiz_projeto = Path(__file__).resolve().parent.parent
    caminho_config = raiz_projeto / "config.json"

    try:
        with open(caminho_config, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.critical(f"Arquivo 'config.json' não encontrado em: {caminho_config}")
        raise


def buscar_contagem_pubmed(query):
    """Consulta a API do PubMed e retorna a contagem exata de artigos."""
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json"
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()  # Dispara erro em requisições 4xx ou 5xx

        data = response.json()

        if "esearchresult" in data and "count" in data["esearchresult"]:
            return int(data["esearchresult"]["count"])
        else:
            raise KeyError(f"Estrutura de resposta inesperada da API: {data}")

    except Exception as e:
        logger.critical(f"Falha de rede/API ao executar a query '{query}': {e}")
        raise  # Interrompe o script para evitar o registro de falsos zeros


def salvar_csv(resultados):
    # Encontra a raiz do projeto (uma pasta acima da pasta 'scripts')
    raiz_projeto = Path(__file__).resolve().parent.parent
    caminho_saida = raiz_projeto / "data" / "genetics_publications.csv"
    
    # Garante que a pasta 'data' existe na raiz do projeto
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    
    with open(caminho_saida, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["pais", "ano", "artigos"])
        writer.writeheader()
        writer.writerows(resultados)
    
    logger.info(f"CSV gerado com sucesso em: {caminho_saida}")


def executar_coleta():
    config = carregar_configuracao()
    paises = config.get("paises", [])
    anos = range(2010, 2024)

    resultados = []

    for pais in paises:
        for ano in anos:
            query = f'("Genetics"[MeSH Terms]) AND {pais}[Affiliation] AND {ano}[Date - Publication]'

            logger.info(f"Coletando: País={pais} | Ano={ano}")
            contagem = buscar_contagem_pubmed(query)

            resultados.append({
                "pais": pais,
                "ano": ano,
                "artigos": contagem
            })

    salvar_csv(resultados)


if __name__ == "__main__":
    executar_coleta()
    logger.info(f"Coleta concluída em {datetime.now(timezone.utc).isoformat()}")
35f76b (refactor(coleta): ajusta caminho do config.json, padroniza collect_pubmed.py e exportação para data/)
