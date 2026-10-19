import csv
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime

os.makedirs("data/raw", exist_ok=True)
os.makedirs("output", exist_ok=True)

CONFIG_FILE = "config.json"
LOG_FILE = "data/collection_log.txt"
OUTPUT_CSV = "output/publications_summary.csv"


def log_message(message):
  timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  log_line = f"[{timestamp}] {message}"
  print(log_line)
  with open(LOG_FILE, "a", encoding="utf-8") as f:
    f.write(log_line + "\n")


def fetch_count(country, year, partial_year):
  term = f'("genomics" OR "genet*") AND "{country}"[Affiliation] AND ({year}[PDAT])'
  url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
  params = {
      "db": "pubmed",
      "term": term,
      "retmode": "json",
      "retmax": 0,
  }

  encoded_params = urllib.parse.urlencode(params)
  full_url = f"{url}?{encoded_params}"

  try:
    req = urllib.request.Request(
        full_url, headers={"User-Agent": "GenotrendCollector/1.0"}
    )
    with urllib.request.urlopen(req) as response:
      data = json.loads(response.read().decode("utf-8"))

      # Salvar resposta bruta em data/raw/
      raw_filename = f"data/raw/pubmed_{country.lower().replace(' ', '_')}_{year}.json"
      with open(raw_filename, "w", encoding="utf-8") as raw_f:
        json.dump(data, raw_f, indent=2)

      count = int(data.get("esearchresult", {}).get("count", 0))
      return count
  except Exception as e:
    log_message(f"Erro ao buscar {country} ({year}): {e}")
    return 0


def main():
  log_message("Iniciando processo de coleta de dados...")

  if not os.path.exists(CONFIG_FILE):
    log_message(f"Erro: Arquivo {CONFIG_FILE} não encontrado.")
    return

  with open(CONFIG_FILE, "r", encoding="utf-8") as f:
    config = json.load(f)

  countries = config["countries"]
  years = config["years"]
  partial_year = config.get("partial_year", 2025)

  results = []
  total_queries = len(countries) * len(years)
  current = 0

  log_message(
      f"Total de consultas planejadas: {total_queries} ({len(countries)} países"
      f" x {len(years)} anos)."
  )

  for country_info in countries:
    country_name = country_info["name"]
    continent = country_info["continent"]

    for year in years:
      current += 1
      complete_year = year < partial_year

      log_message(
          f"[{current}/{total_queries}] Consultando {country_name} para o ano"
          f" {year}..."
      )
      count = fetch_count(country_name, year, partial_year)

      results.append({
          "country": country_name,
          "continent": continent,
          "year": year,
          "publications": count,
          "complete_year": complete_year,
          "collected_at": datetime.utcnow().isoformat() + "Z",
      })
      time.sleep(0.4)

  # Salvar o CSV consolidado
  fieldnames = [
      "country",
      "continent",
      "year",
      "publications",
      "complete_year",
      "collected_at",
  ]
  with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as csv_file:
    writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
    writer.writeheader()
    for row in results:
      writer.writerow(row)

  log_message(f"Coleta concluída com sucesso! Arquivo gerado em {OUTPUT_CSV}")


if __name__ == "__main__":
  main()