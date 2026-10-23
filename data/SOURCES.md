# Fontes de dados — GenoTrend

## 1. Objetivo

Este documento identifica as fontes de dados utilizadas no projeto GenoTrend, os indicadores e informações obtidos em cada fonte, os métodos de acesso e as limitações relevantes para a análise.

A base do projeto reúne informações socioeconômicas, científicas e bibliográficas para cinco países: Brasil, Estados Unidos, Alemanha, China e África do Sul.

## 2. Banco Mundial (World Bank)

**Instituição**: World Bank.

**Portal oficial**: https://data.worldbank.org/

**Documentação da API**: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392

**Tipo de acesso**: API oficial, por meio de programa desenvolvido em Python.

**Arquivo de dados**: indicadores_paises.csv.

### Indicadores coletados

• População total.

• PIB per capita.

• Gastos com pesquisa e desenvolvimento (% do PIB).

• Gastos com saúde (% do PIB).

• Pesquisadores por milhão de habitantes.

• Número total estimado de pesquisadores, calculado a partir dos indicadores disponíveis.

• Cobertura prevista: cinco países, de 2015 a 2024.


**Observações:** a disponibilidade dos valores varia por indicador, país e ano. O número total estimado de pesquisadores é um valor derivado, e não necessariamente uma contagem direta da fonte.

## 3. PubMed / National Center for Biotechnology Information (NCBI)

**Instituição responsável:** National Center for Biotechnology Information (NCBI), vinculado à National Library of Medicine dos Estados Unidos.

**Portal PubMed:** https://pubmed.ncbi.nlm.nih.gov/

**Documentação oficial da API E-utilities:** https://www.ncbi.nlm.nih.gov/books/NBK25499/

**Tipo de acesso:** API oficial NCBI E-utilities, utilizando o serviço ESearch para consultar registros bibliográficos do PubMed.

**Programa de coleta:** coletar_artigos.py.

**Arquivo principal de dados:** articles.csv, quando presente na pasta data.

### Objetivo da coleta

Contabilizar publicações científicas relacionadas à genética para os cinco países do projeto, permitindo comparar a produção científica ao longo do período analisado.

### Critérios de pesquisa

As consultas utilizam o termo relacionado à genética no vocabulário MeSH, o campo de afiliação institucional e o ano de publicação.

A estratégia de pesquisa documentada utiliza os seguintes elementos:

• Tema: Genetics[MeSH Terms].

• País: campo de afiliação (Affiliation).

• Período: ano de publicação (Date - Publication).

 
A combinação desses critérios permite obter contagens de registros que atendem à consulta em cada país e ano.

### Cobertura geográfica e temporal

• Brasil.

• Estados Unidos.

• Alemanha.

• China.

• África do Sul.

Período da base atual: 2015 a 2024.

### Arquivos complementares

Conforme os arquivos gerados e mantidos na pasta data, podem existir:

• `artigos_sem_duplicatas_exatas.csv: registros após a remoção de duplicatas exatas.`

• `resumo_coleta_pais_ano.csv: resumo da coleta por país e ano.`

• `relatorio_validacao_coleta.csv: relatório de verificações e possíveis inconsistências.`

### Limitações

Os resultados dependem da estratégia de busca, da indexação dos registros e da informação de afiliação disponível nos artigos. A afiliação institucional não garante, por si só, que todos os autores sejam daquele país ou que a pesquisa tenha sido realizada integralmente nele.

As contagens representam registros encontrados conforme os critérios da consulta, e não necessariamente toda a produção científica de genética de cada país.

Duplicatas, resumos ausentes, descritores ausentes e divergências no ano de publicação devem ser considerados durante a validação dos dados.

## 4. Programa das Nações Unidas para o Desenvolvimento (PNUD)

**Instituição:** United Nations Development Programme (UNDP/PNUD).

**Centro de dados de desenvolvimento humano:** https://hdr.undp.org/data-center

**Relatório de Desenvolvimento Humano 2025:** https://hdr.undp.org/content/human-development-report-2025

**Indicador de interesse:** Índice de Desenvolvimento Humano (IDH).

**Situação:** fonte de referência para consulta e verificação dos valores do IDH antes de sua inclusão na base.

O ano de referência de cada valor deverá ser conferido na publicação oficial. Não se deve presumir que exista um valor disponível para todos os países e anos do período de 2015 a 2024.

## 5. Cobertura geral do projeto

A base considera cinco países:

• Brasil.

• Estados Unidos.

• Alemanha.

• China.

• África do Sul.

O período principal de análise é de 2015 a 2024.

A cobertura efetiva pode variar entre as fontes e os indicadores. A existência de um país ou ano no arquivo não significa que todos os campos estejam preenchidos.

## 6. Dados ausentes e tratamento

Os dados ausentes devem ser identificados e tratados em uma etapa específica de preparação da base.

Células vazias não devem ser interpretadas como zero. Valores ausentes não devem ser preenchidos arbitrariamente.

Caso sejam utilizados valores imputados, estimados ou obtidos manualmente em fontes oficiais, deverão ser registrados o valor original, o valor utilizado, a fonte, o ano de referência e o procedimento aplicado.

A base original deverá ser preservada para garantir rastreabilidade.

## 7. Rastreabilidade e reprodutibilidade

Para cada conjunto de dados, devem ser registrados, sempre que aplicável:

• Instituição responsável.

• Endereço da fonte ou documentação da API.

• Nome do programa de coleta.

• Nome do arquivo gerado.

• Critérios de consulta.

• Países e anos contemplados.

• Data da coleta, quando registrada.

• Limitações e procedimentos de validação.

## 8. Data de elaboração

**Data de elaboração:** 22/10/2026.

**Projeto:** GenoTrend.
