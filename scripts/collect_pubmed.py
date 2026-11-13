import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

CONFIG_FILE = "config.json"
LOG_FILE = "data/collection_log.txt"
OUTPUT_CSV = "data/genetic_publications.csv"
RAW_DIR = "data/raw"
EUTILS_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"


def log_message(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def build_term(country, year):
    return (f'("Genetics"[MeSH Terms]) AND ("{country}"[Affiliation]) '
            f'AND ("{year}"[Date - Publication] : "{year}"[Date - Publication])')


def fetch_count(country, year):
    params = {"db": "pubmed", "term": build_term(country, year),
              "retmode": "json", "retmax": 0}
    url = f"{EUTILS_URL}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(
        url, headers={"User-Agent": "GenotrendCollector/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))
    result = data.get("esearchresult")
    if result is None or "count" not in result:
        raise RuntimeError(
            f"Resposta inesperada do PubMed para {country}/{year}: {data}")
    raw_name = f"pubmed_{country.lower().replace(' ', '_')}_{year}.json"
    with open(os.path.join(RAW_DIR, raw_name), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return int(result["count"])


def main():
    os.makedirs(RAW_DIR, exist_ok=True)

    if not os.path.exists(CONFIG_FILE):
        print(f"Erro: arquivo {CONFIG_FILE} não encontrado. "
              "Rode o script a partir da raiz do repositório.")
        return 1

    with open(CONFIG_FILE, encoding="utf-8") as f:
        config = json.load(f)

    countries = config["countries"]
    years = config["years"]
    partial_year = config.get("partial_year")
    total = len(countries) * len(years)

    log_message(f"Iniciando coleta: {total} consultas "
                f"({len(countries)} países x {len(years)} anos).")

    results = []
    current = 0
    try:
        for country_info in countries:
            name = country_info["name"]
            continent = country_info["continent"]
            for year in years:
                current += 1
                log_message(f"[{current}/{total}] Consultando {name} "
                            f"para o ano {year}...")
                count = fetch_count(name, year)
                log_message(f"[{current}/{total}] {name} {year}: "
                            f"{count} publicações")
                results.append({
                    "country": name,
                    "continent": continent,
                    "year": year,
                    "publications": count,
                    "complete_year": partial_year is None or year < partial_year,
                    "collected_at": datetime.now(timezone.utc)
                                    .isoformat().replace("+00:00", "Z"),
                })
                time.sleep(0.4)
    except Exception as e:
        log_message(f"ERRO na consulta {current}/{total} ({name}/{year}): "
                    f"{e}. Coleta interrompida; nenhum CSV foi gerado. "
                    "Corrija a causa e rode novamente.")
        return 1

    fieldnames = ["country", "continent", "year", "publications",
                  "complete_year", "collected_at"]
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    totals = {}
    for row in results:
        totals[row["country"]] = (totals.get(row["country"], 0)
                                  + row["publications"])
    for country_name, subtotal in totals.items():
        log_message(f"Total {country_name}: {subtotal} publicações")
    log_message(f"Coleta concluída: {len(results)} linhas em {OUTPUT_CSV} "
                f"({sum(totals.values())} publicações no total)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
