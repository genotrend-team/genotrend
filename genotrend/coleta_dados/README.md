# Coleta de dados

A coleta do projeto vive em `scripts/collect_pubmed.py` (não nesta
pasta): ele consulta o PubMed (MeSH "Genetics" + afiliação por país),
grava os JSONs brutos em `data/raw/` e o CSV validado em
`data/genetic_publications.csv`. Ver `data/SOURCES.md` para as fontes.
