# Metodologia dos indicadores socioeconômicos e científicos — GenoTrend

## 1. Fonte dos dados

Os indicadores populacionais, econômicos, científicos e de saúde foram coletados por meio da API do Banco Mundial. O Índice de Desenvolvimento Humano (IDH) foi obtido a partir das publicações oficiais do Programa das Nações Unidas para o Desenvolvimento (PNUD).

Os indicadores são **complementares**: servem para contextualizar e ajudar a interpretar as diferenças de produção científica entre os países. Eles **não entram** no modelo de Poisson, no ranking nem na previsão, que usam só o CSV do PubMed (`data/genetic_publications.csv`).

## 2. Cobertura temporal e geográfica

A base contempla Brasil, Estados Unidos, Alemanha, China e África do Sul, no período de 2015 a 2025. A cobertura varia por indicador, país e ano:

- **Banco Mundial:** 2015 a 2025, com disponibilidade variável — em especial, os indicadores de pesquisa e desenvolvimento têm defasagem de publicação e vários valores faltantes nos anos recentes.
- **IDH (PNUD):** dados anuais disponíveis de 2015 a 2023, na escala original de 0 a 1. Anos sem dados disponíveis não são preenchidos por repetição de valores anteriores.

## 3. Indicadores coletados (Banco Mundial)

- População total.
- PIB per capita.
- Gastos com pesquisa e desenvolvimento (% do PIB).
- Gastos com saúde (% do PIB).
- Pesquisadores por milhão de habitantes.
- Número total estimado de pesquisadores — **valor derivado**, calculado a partir da população e dos pesquisadores por milhão; não é uma contagem direta da fonte.

## 4. Arquivo de dados

O arquivo de indicadores (`data/indicators_countries.csv`) foi coletado pela Maria e está na branch `feature/data-collection-t1.6_t1.9`; ainda não foi mergeado na `main`. A metodologia desta página descreve a coleta e o tratamento aplicados a essa base.

## 5. Tratamento de dados ausentes

A base original preserva os valores efetivamente retornados pelas fontes consultadas. Células sem informação permanecem vazias, não sendo interpretadas como valores iguais a zero.

Quando possível, os dados ausentes são investigados nas fontes oficiais. Valores não localizados são mantidos como ausentes, sem preenchimento arbitrário.

## 6. Imputação e estimativas

Eventuais valores estimados ou imputados são identificados separadamente dos valores observados. O método utilizado, a justificativa e a fonte de referência são registrados para assegurar a rastreabilidade e a reprodutibilidade da análise.

O número total estimado de pesquisadores, quando calculado a partir da população e do número de pesquisadores por milhão de habitantes, é identificado como estimativa derivada, e não como contagem direta.

## 7. Limitações

A disponibilidade dos indicadores varia conforme o país, o ano e a série estatística. A ausência de dados pode limitar comparações temporais e internacionais.

A inexistência de um valor na base não significa que o fenômeno correspondente seja inexistente. Resultados analíticos devem considerar a cobertura dos dados e as limitações das fontes consultadas.

## 8. Rastreabilidade

A documentação registra as fontes utilizadas, a data de consulta, os anos disponíveis e eventuais alterações manuais. A base original é preservada para permitir a comparação com versões posteriormente tratadas.

**Última revisão:** 03/12/2026 (período corrigido para 2015–2025, IDH 2015–2023, arquivo de indicadores na branch da Maria).
