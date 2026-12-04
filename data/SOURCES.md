# Fontes de dados — GenoTrend

## 1. Objetivo

Este documento registra as fontes de dados utilizadas no projeto
GenoTrend, os indicadores obtidos em cada uma, os critérios de consulta, a
cobertura e as limitações relevantes para a análise.

O projeto tem duas frentes de dados:

- **Principal — publicações científicas:** contagem anual de publicações
  de genética por país, obtida do **PubMed**, que alimenta a modelagem com
  a distribuição de Poisson, o ranking e a previsão.
- **Complementar — indicadores socioeconômicos e científicos:** indicadores
  do **Banco Mundial** (e o IDH, do PNUD), usados para contextualizar e
  ajudar a interpretar as diferenças de produção científica entre os
  países. Os indicadores não entram no modelo de Poisson.

Países analisados: Brasil, Estados Unidos, Alemanha, China e África do
Sul — um por continente. Período da frente principal: **2015 a 2025**
(anos completos). Os indicadores complementares têm cobertura variável
por fonte (IDH: 2015 a 2023, ver seção 4).

## 2. PubMed / NCBI

**Instituição responsável:** National Center for Biotechnology Information
(NCBI), vinculado à National Library of Medicine dos Estados Unidos.

**Portal PubMed:** https://pubmed.ncbi.nlm.nih.gov/

**Documentação oficial da API E-utilities:**
https://www.ncbi.nlm.nih.gov/books/NBK25499/

**Tipo de acesso:** API oficial NCBI E-utilities, serviço **ESearch**, que
retorna a contagem de registros que atendem à consulta (não o texto dos
artigos).

**Programa de coleta:** `scripts/collect_pubmed.py` (somente biblioteca
padrão do Python: `urllib`, `json`, `time`, `csv`).

**Arquivo de dados gerado:** `data/genetic_publications.csv`, com as
colunas `country`, `continent`, `year`, `publications`, `complete_year` e
`collected_at` — 55 linhas (5 países × 11 anos).

### Critérios de pesquisa

Cada consulta combina três elementos:

- **Tema:** `Genetics[MeSH Terms]` — o descritor de assunto do vocabulário
  controlado MeSH, e não texto livre, para que a contagem seja estável e
  reprodutível.
- **País:** campo de afiliação institucional (`[Affiliation]`), com o nome
  do país em inglês.
- **Período:** ano de publicação (`[Date - Publication]`).

Exemplo de termo completo (Brasil, 2020):

```
("Genetics"[MeSH Terms]) AND ("Brazil"[Affiliation]) AND ("2020"[Date - Publication] : "2020"[Date - Publication])
```

### Artefatos de rastreabilidade da coleta

Além do CSV consolidado, cada execução da coleta preserva:

- `data/raw/` — a resposta JSON bruta de cada uma das 55 consultas
  (5 países × 11 anos), permitindo conferir qualquer contagem sem
  repetir a chamada à API.
- `data/collection_log.txt` — o registro da execução (consultas feitas,
  erros e arquivo gerado).

### Limitações

- As contagens representam os registros encontrados **conforme os critérios
  da consulta**, e não toda a produção científica de genética de cada país.
- A afiliação institucional não garante que todos os autores sejam daquele
  país nem que a pesquisa tenha sido realizada integralmente nele; artigos
  em colaboração internacional contam para o país da afiliação consultada.
- Os resultados dependem da indexação do PubMed: registros podem ser
  reindexados, e contagens podem variar levemente entre coletas feitas em
  datas diferentes.
- Artigos sem afiliação registrada ou sem descritor MeSH atribuído não são
  capturados pela estratégia.

## 3. Banco Mundial (World Bank)

**Instituição:** World Bank.

**Portal oficial:** https://data.worldbank.org/

**Documentação da API:**
https://datahelpdesk.worldbank.org/knowledgebase/articles/889392

**Tipo de acesso:** API oficial, por programa de coleta em Python.

**Arquivo de dados:** `data/indicators_countries.csv` — coletado pela
Maria e disponível na branch `feature/data-collection-t1.6_t1.9`; ainda
não mergeado na `main`. Os indicadores são contexto e não entram no
modelo de Poisson, no ranking nem na previsão, que usam só o CSV do
PubMed.

### Indicadores coletados

- População total.
- PIB per capita.
- Gastos com pesquisa e desenvolvimento (% do PIB).
- Gastos com saúde (% do PIB).
- Pesquisadores por milhão de habitantes.
- Número total estimado de pesquisadores — **valor derivado**, calculado a
  partir da população e dos pesquisadores por milhão; não é uma contagem
  direta da fonte.

### Cobertura e valores faltantes

Cobertura: os cinco países, de 2015 a 2025. A disponibilidade varia por
indicador, país e ano — em especial, os indicadores de pesquisa e
desenvolvimento têm defasagem de publicação e vários valores faltantes nos
anos recentes.

Os valores faltantes são tratados conforme a seção 5: célula vazia não é
zero, e toda imputação manual é registrada.

## 4. PNUD — Índice de Desenvolvimento Humano (IDH)

**Instituição:** United Nations Development Programme (UNDP/PNUD).

**Centro de dados:** https://hdr.undp.org/data-center

**Relatório de Desenvolvimento Humano 2025:**
https://hdr.undp.org/content/human-development-report-2025

**Cobertura utilizada:** dados anuais disponíveis para os cinco países, de 2015 a 2023.

Os valores são mantidos na escala original de 0 a 1. Anos sem dados disponíveis não são preenchidos por repetição de valores anteriores.

O IDH é fonte de referência para contextualização. O ano de referência de
cada valor deve ser conferido na publicação oficial — não se presume que
exista valor disponível para todos os países e anos do período.

## 5. Dados ausentes e tratamento

- **PubMed:** uma consulta que falha (rede, indisponibilidade da API)
  **não é** uma contagem zero: a coleta é interrompida e repetida, e o CSV
  só é válido com as 55 contagens obtidas.
- **Indicadores:** células vazias **não** são interpretadas como zero e não
  são preenchidas arbitrariamente. Quando um valor é imputado, estimado ou
  obtido manualmente em fonte oficial, são registrados: o valor original
  (ausente), o valor utilizado, a fonte, o ano de referência e o
  procedimento aplicado.
- As bases originais (CSV do PubMed, JSONs brutos e o arquivo de
  indicadores como coletado) são preservadas sem edições, para garantir
  rastreabilidade; tratamentos acontecem em etapa separada de preparação.

## 6. Rastreabilidade e reprodutibilidade

Para reproduzir as bases:

- PubMed: executar `python scripts/collect_pubmed.py` a partir da raiz do
  repositório, com o `config.json` do projeto (países e anos 2015–2025). A
  data de cada coleta fica registrada na coluna `collected_at` e no
  `data/collection_log.txt`.
- Indicadores: repetir a coleta a partir da API do Banco Mundial e
  conferir o registro de imputações da seção 5.

## 7. Data de elaboração

**Elaboração:** 21/10/2026 · **Última revisão:** 23/10/2026 (decisões do
grupo: PubMed como fonte principal + indicadores do Banco Mundial como
contexto; período fixado em 2015–2025) · **Correções:** 03/12/2026
(55 consultas, não 50; período 2015–2025; cobertura do IDH; arquivo de
indicadores na branch da Maria, não na `main`).

**Projeto:** GenoTrend.
