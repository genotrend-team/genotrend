import csv
import json
import logging
import os
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def carregar_configuracao():
    try:
        with open("config.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.critical("Ficheiro 'config.json' não encontrado na pasta atual.")
        raise

def buscar_contagem_pubmed(query):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    params = {"db": "pubmed", "term": query, "retmode": "json"}

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        if "esearchresult" in data and "count" in data["esearchresult"]:
            return int(data["esearchresult"]["count"])
        else:
            raise KeyError(f"Estrutura inesperada na resposta do PubMed: {data}")

    except Exception as e:
        logger.critical(f"Falha de rede/API ao executar a query '{query}': {e}")
        raise

def salvar_csv(resultados, caminho_saida="data/genetics_publications.csv"):
    # Garante que o diretório data/ existe
    os.makedirs(os.path.dirname(caminho_saida), exist_ok=True)
    
    with open(caminho_saida, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["pais", "ano", "artigos"])
        writer.writeheader()
        writer.writerows(resultados)
    
    logger.info(f"Dados salvos com sucesso em: {caminho_saida}")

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
