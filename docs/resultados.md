# Ranking de publicações científicas em genética (2015–2025)

## 1. Objetivo

Esta análise tem como objetivo comparar a produção científica em genética de cinco países — Brasil, Estados Unidos, Alemanha, China e África do Sul — considerando a quantidade de publicações registradas anualmente no PubMed entre 2015 e 2025.

O ranking permite identificar quais países apresentaram os maiores volumes de publicações científicas no período analisado.

## 2. Critério de classificação

A classificação foi realizada com base no **total de publicações científicas em genética por país**, considerando a soma das contagens anuais dos anos completos entre 2015 e 2025.

Foram utilizados os dados armazenados em `data/genetic_publications.csv`, coletados por meio da API E-utilities do PubMed/NCBI.

Os países foram ordenados em ordem decrescente, de acordo com o total de publicações. Dessa forma, o país com maior quantidade de registros ocupa a primeira posição.

## 3. Resultados do ranking

| Posição | País | Total de publicações |
|:---:|---|---:|
| 1º | China | 42.059 |
| 2º | Alemanha | 14.931 |
| 3º | Estados Unidos | 8.147 |
| 4º | Brasil | 5.828 |
| 5º | África do Sul | 1.977 |
| | **Total** | **72.942** |

O gráfico do ranking (com as séries temporais de cada país) está no relatório do projeto (`output/report.html`, gerado por `python -m genotrend`).

## 4. Interpretação dos resultados

A China ocupa a primeira posição, com 42.059 publicações, correspondendo a aproximadamente 57,7% do total de registros analisados. Esse resultado representa um volume de publicações significativamente superior ao dos demais países considerados.

A Alemanha aparece na segunda posição, com 14.931 publicações, seguida pelos Estados Unidos, com 8.147 registros. O Brasil ocupa a quarta posição, com 5.828 publicações, enquanto a África do Sul apresenta o menor volume entre os cinco países, totalizando 1.977 publicações.

Os resultados evidenciam diferenças expressivas no volume de produção científica em genética entre os países analisados. Entretanto, o ranking representa exclusivamente a quantidade de registros identificados segundo os critérios de busca adotados, não sendo uma medida direta da qualidade, do impacto ou da relevância científica das pesquisas.

## 5. Considerações e limitações

A interpretação dos resultados deve considerar algumas limitações da fonte de dados e dos critérios de coleta:

- A análise considera apenas publicações indexadas no PubMed que atendem aos critérios de busca estabelecidos.
- A identificação dos países utiliza informações de afiliação institucional dos autores, que não necessariamente representam o local onde toda a pesquisa foi realizada.
- Publicações com autores de diferentes países podem ser contabilizadas para mais de um país.
- A indexação de artigos e o preenchimento dos metadados podem influenciar a quantidade de registros recuperados.
- O ranking considera o volume absoluto de publicações, sem normalização pela população, investimento em pesquisa ou quantidade de pesquisadores.

Portanto, os resultados devem ser interpretados como uma comparação do volume de publicações registradas na base consultada, dentro do período e dos critérios definidos pelo projeto GenoTrend.

## 6. Relação com as demais análises do GenoTrend

O ranking é uma das análises desenvolvidas pelo GenoTrend e complementa a aplicação do modelo de Poisson.

Enquanto a classificação utiliza o total de publicações por país, o modelo de Poisson analisa as contagens anuais, estima o parâmetro λ (lambda) e avalia a aderência dos dados à distribuição. Além disso, a análise de tendência linear combinada ao modelo de Poisson é utilizada para projetar a quantidade esperada de publicações para anos futuros.

Assim, o ranking oferece uma visão comparativa da produção científica acumulada, enquanto as demais análises permitem investigar o comportamento temporal das publicações e suas possíveis tendências.