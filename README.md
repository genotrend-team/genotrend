![GenoTrend](docs/assets/genotrend-social.png)

# GenoTrend

**Coletor e preditor de estudos genéticos** — análise da produtividade em pesquisa genética de cinco países (2015–2025), com modelagem de Poisson, ranking, gráficos, previsão para 2026 e relatório de estudo de caso.

Projeto final do semestre (SI204 — Programação em Python), Grupo 9, UNICAMP Limeira.

## 1. Sobre o projeto

O GenoTrend responde a uma pergunta simples: **quais países publicam mais em genética, e dá para prever quanto vão publicar no ano seguinte?**

Para isso, o projeto coleta do PubMed a quantidade anual de publicações científicas em genética de cinco países — um por continente — entre 2015 e 2025, organiza os dados, calcula o ranking, ajusta o modelo de Poisson a cada série, testa a aderência do modelo e projeta a produção de 2026.

Os países analisados são:

| País | Continente |
|---|---|
| Brasil | América do Sul |
| Estados Unidos | América do Norte |
| Alemanha | Europa |
| China | Ásia |
| África do Sul | África |

O período histórico analisado é de 2015 a 2025 (11 anos completos), e o projeto utiliza esses dados para gerar previsões para 2026.

As principais funcionalidades são:

- Coleta de dados de publicações científicas no PubMed (API NCBI E-utilities);
- Organização e validação dos dados (55 linhas: 5 países × 11 anos);
- Cálculo de rankings por país;
- Aplicação do modelo de Poisson (λ, PMF, CDF, teste de aderência por qui-quadrado);
- Geração de previsões para o ano seguinte, com intervalo de 95%;
- Validação da previsão por backtest (prever 2025 e comparar com o real);
- Criação de gráficos e de um relatório em HTML;
- Geração automática do resumo executivo do relatório (narrador).

## 2. Resultados principais

### 2.1 Ranking (2015–2025)

| Posição | País | Total de publicações | Participação |
|:---:|---|---:|---:|
| 1º | China | 42.059 | 57,7% |
| 2º | Alemanha | 14.931 | 20,5% |
| 3º | Estados Unidos | 8.147 | 11,2% |
| 4º | Brasil | 5.828 | 8,0% |
| 5º | África do Sul | 1.977 | 2,7% |
| | **Total** | **72.942** | **100%** |

A China publicou mais que os outros quatro países somados (42.059 contra 30.883). O ranking mede volume absoluto de publicações, não qualidade ou impacto. Detalhes em `docs/resultados.md`.

### 2.2 Aderência ao modelo de Poisson

λ é a média anual de publicações do país. Dispersão = variância/média (≈1 é compatível com Poisson). O teste é o qui-quadrado a 95% (valor crítico 5,991, com 2 graus de liberdade).

| País | λ (publicações/ano) | Dispersão | χ² | Adere? |
|---|---:|---:|---:|:---:|
| Brasil | 529,8 | 9,31 | 5,24 | Sim |
| Estados Unidos | 740,6 | 7,46 | 3,15 | Sim |
| Alemanha | 1.357,4 | 15,71 | 7,64 | Não |
| China | 3.823,5 | 271,92 | 8,28 | Não |
| África do Sul | 179,7 | 2,88 | 2,69 | Sim |

Alemanha e China não aderem — e isso é um achado, não um erro: a dispersão muito acima de 1 é coerente com séries em crescimento, que um λ constante não descreve. Detalhes em `docs/aderencia.md` e `docs/matematica.md`.

### 2.3 Previsão para 2026

A previsão usa tendência linear por mínimos quadrados sobre os 11 anos, combinada ao modelo de Poisson (intervalo de 95%).

| País | Previsão 2026 | Intervalo de 95% |
|---|---:|---:|
| Brasil | 543 | 498–589 |
| Estados Unidos | 759 | 706–814 |
| Alemanha | 1.357 | 1.285–1.430 |
| China | 5.536 | 5.391–5.683 |
| África do Sul | 183 | 157–210 |

Para Estados Unidos e China, a previsão deve ser lida como um **piso**, não como centro (ver o backtest abaixo).

### 2.4 Validação da previsão (backtest de 2025)

Antes de prever 2026, o método foi testado prevendo 2025 com treino só em 2015–2024 e comparando com o 2025 real (ano completo).

| País | Previsto 2025 | Real 2025 | Erro | Dentro do IC 95%? |
|---|---:|---:|---:|:---:|
| Brasil | 552,6 | 515 | +7,3% | Sim |
| Estados Unidos | 688,5 | 901 | −23,6% | Não |
| Alemanha | 1.345,5 | 1.382 | −2,6% | Sim |
| China | 4.927,7 | 5.943 | −17,1% | Não |
| África do Sul | 178,5 | 191 | −6,5% | Sim |

Erro percentual absoluto médio: **11,4%**; 3 de 5 países dentro do intervalo. O método acerta nas séries estáveis e subestima as séries em aceleração (EUA e China saltaram em 2025 e a tendência linear não acompanha). Detalhes em `docs/validacao-2025.md`.

## 3. Metodologia

### 3.1 Coleta

A coleta usa a API **NCBI E-utilities** do PubMed, com o termo MeSH `"Genetics"` e filtro por país de afiliação dos autores. Cada combinação país × ano gera uma contagem; são 55 contagens no total. O script é `scripts/collect_pubmed.py` (só biblioteca padrão, sem dependências externas) e grava o CSV final em `data/genetic_publications.csv`, os JSONs brutos em `data/raw/` e o log da coleta em `data/collection_log.txt`.

O período é **2015–2025**, com 2025 como ano completo. Fontes complementares (Banco Mundial e IDH/PNUD) entram como contexto, não como base da análise. A documentação completa das fontes está em `data/SOURCES.md` e `docs/metodologia_indicadores.md`.

### 3.2 Modelo de Poisson

Para cada país, λ é a média das 11 contagens anuais. A probabilidade de exatamente *k* publicações num ano é calculada com a função de massa implementada à mão (via `lgamma`, sem `factorial`), e a aderência é testada por qui-quadrado contra os valores críticos tabelados. A implementação está em `genotrend/poisson_model.py`; a fundamentação matemática, em `docs/matematica.md`.

### 3.3 Previsão

A previsão de 2026 ajusta uma reta (mínimos quadrados) à série de cada país e usa o λ projetado como centro da distribuição de Poisson do ano seguinte, com intervalo de 95%. A conferência manual dos λ (Brasil e África do Sul, calculados à mão e comparados com o sistema) está em `docs/conferencia.md`.

### 3.4 Relatório e narrador

O relatório em HTML (`output/report.html`) é gerado por `genotrend/report.py` com 6 seções (resumo executivo, metodologia, ranking, Poisson por país, previsão e limitações) e 4 gráficos embutidos em base64. O resumo executivo e as limitações são escritos automaticamente por `genotrend/narrator.py`, que calcula os textos a partir dos números — nada é digitado à mão no texto, e países sem aderência são descritos como sem aderência.

## 4. Instalação

### Pré-requisitos

Para executar o projeto, é necessário ter:

- Python 3 (testado em 3.12 e 3.14);
- Git instalado;
- Acesso à internet **apenas** para realizar novas coletas de dados — executar o projeto com o CSV já versionado não precisa de rede.

### Clonar o repositório

Abra o terminal e execute:

```bash
git clone https://github.com/genotrend-team/genotrend.git
```

Entre na pasta do projeto:

```bash
cd genotrend
```

### Criar um ambiente virtual

No Windows (PowerShell):

```powershell
python -m venv .venv
```

Ative o ambiente virtual:

```powershell
.venv\Scripts\Activate.ps1
```

No Linux ou macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Instalar as dependências

Com o ambiente virtual ativado, execute:

```bash
pip install -r requirements.txt
```

As dependências são só três: `numpy`, `pandas` e `matplotlib` (ver `requirements.txt`). O `pytest` usado nos testes **não** está no `requirements.txt` — instale separadamente se quiser rodar a suíte (`pip install pytest`).

## 5. Como executar

### Executar o projeto completo

Na pasta principal do repositório, execute:

```bash
python -m genotrend
```

Esse comando executa o fluxo principal do projeto: leitura e validação dos dados, cálculos estatísticos, geração dos gráficos, resumo automático do narrador e criação do relatório HTML.

O relatório será salvo em:

```text
output/report.html
```

### Executar análises específicas

Também é possível utilizar a interface de linha de comando para executar operações específicas.

Para analisar todos os países:

```bash
python -m genotrend.cli --all
```

Para analisar apenas o Brasil:

```bash
python -m genotrend.cli --country Brazil
```

Para gerar o relatório:

```bash
python -m genotrend.cli --report
```

Para definir outro caminho para o relatório:

```bash
python -m genotrend.cli --report --output output/meu_relatorio.html
```

### Realizar uma nova coleta de dados

O projeto também permite coletar novamente os dados diretamente do PubMed.

Para isso, execute:

```bash
python scripts/collect_pubmed.py
```

A coleta depende de conexão com a internet e utiliza as configurações definidas em `config.json` (países e anos). **Observação:** a coleta não é necessária para executar o projeto quando o arquivo `data/genetic_publications.csv` já está disponível no repositório.

### Rodar os testes

```bash
python -m pytest
```

A suíte tem 46 testes (modelo de Poisson, previsão, loader, ranking e relatório) e deve passar 100% antes de qualquer entrega. Para rodar sem instalar o pytest no ambiente do projeto, use um ambiente separado.

## 6. Exemplo de saída

Ao executar o comando:

```bash
python -m genotrend
```

O terminal apresenta uma mensagem semelhante a:

```text
Relatório gerado em output\report.html
```

O arquivo HTML apresenta os resultados da análise, incluindo rankings, previsões e visualizações dos dados. As seções do relatório são:

1. Resumo executivo (texto gerado pelo narrador);
2. Metodologia;
3. Ranking, com os gráficos de ranking e de séries temporais;
4. Poisson por país, com o gráfico das distribuições;
5. Previsão para 2026, com o gráfico de previsão;
6. Limitações.

Os gráficos gerados são salvos na pasta `output/`. Entre eles estão:

- Comparações e rankings de publicações por país;
- Séries temporais;
- Distribuições de probabilidade (5 países em escala única);
- Gráficos de previsão (histórico + ponto de 2026 com intervalo de 95%).

Para visualizar os resultados, abra o arquivo `output/report.html` em um navegador.

## 7. Fontes de dados

A principal fonte de dados utilizada pelo GenoTrend é o **PubMed**, uma base de dados de publicações científicas mantida pela National Library of Medicine (NLM), dos Estados Unidos.

A coleta é realizada por meio da API **NCBI E-utilities**, utilizando informações de afiliação dos autores, ano de publicação e o termo relacionado à genética (MeSH `"Genetics"`).

Os dados coletados são organizados por país e ano, considerando o período de 2015 a 2025.

Os arquivos utilizados pelo projeto são:

- `data/genetic_publications.csv`: base principal com a quantidade de publicações por país e ano (55 linhas);
- `data/raw/`: arquivos JSON armazenados durante a coleta;
- `data/collection_log.txt`: registro de cada coleta executada;
- `data/SOURCES.md`: documentação complementar sobre as fontes de dados e os indicadores.

Fontes complementares (Banco Mundial e IDH/PNUD) são usadas como contexto dos países e documentadas em `docs/metodologia_indicadores.md`. Para mais informações sobre as fontes e os critérios utilizados, consulte `data/SOURCES.md`.

## 8. Estrutura do projeto

A organização dos principais diretórios e arquivos é apresentada abaixo:

```text
genotrend/
│
├── data/
│   ├── raw/
│   ├── genetic_publications.csv
│   ├── collection_log.txt
│   └── SOURCES.md
│
├── docs/
│   ├── aderencia.md
│   ├── conferencia.md
│   ├── matematica.md
│   ├── metodologia_indicadores.md
│   ├── resultados.md
│   ├── roteiro-video.md
│   ├── teste-maquina-limpa.md
│   └── validacao-2025.md
│
├── genotrend/
│   ├── coleta_dados/
│   ├── cli.py
│   ├── data_loader.py
│   ├── forecasting.py
│   ├── narrator.py
│   ├── poisson_model.py
│   ├── ranking.py
│   ├── report.py
│   ├── visualization.py
│   └── __main__.py
│
├── scripts/
│   └── collect_pubmed.py
│
├── tests/
│
├── config.json
├── requirements.txt
├── README.md
└── LICENSE
```

### Principais módulos

| Módulo | Papel |
|---|---|
| `scripts/collect_pubmed.py` | Coleta as publicações no PubMed (só stdlib) e grava o CSV, os JSONs e o log |
| `genotrend/data_loader.py` | Carrega e valida o CSV (`load_data`, `validate`, `complete_years`, `country_series`) |
| `genotrend/poisson_model.py` | Modelo de Poisson (`estimate_lambda`, `pmf`, `cdf`, `fits_poisson`, `interval_95`) |
| `genotrend/ranking.py` | Ranking por total e média anual (`rank_countries`, `top_bottom`) |
| `genotrend/forecasting.py` | Tendência linear e previsão (`trend_lambda`, `predict_next_year`, `prob_at_least`) |
| `genotrend/visualization.py` | Gráficos de ranking, séries, PMF e previsão |
| `genotrend/narrator.py` | Resumo executivo e limitações gerados a partir dos números |
| `genotrend/report.py` | Relatório HTML com as 6 seções e os 4 gráficos embutidos |
| `genotrend/cli.py` | Interface de linha de comando (`--country`, `--all`, `--report`, `--output`) |
| `genotrend/__main__.py` | Permite executar o projeto com `python -m genotrend` |

### Fluxo de execução

```
scripts/collect_pubmed.py        (só para nova coleta)
        ↓
data/genetic_publications.csv
        ↓
data_loader → validate → complete_years
        ↓
poisson_model + ranking + forecasting
        ↓
visualization (4 PNGs) + narrator (textos)
        ↓
report.py → output/report.html
```

## 9. Documentação

| Documento | Conteúdo |
|---|---|
| `docs/resultados.md` | Ranking completo e interpretação |
| `docs/matematica.md` | Fundamentação do modelo de Poisson e das funções |
| `docs/aderencia.md` | Tabela de aderência por país e interpretação |
| `docs/conferencia.md` | Conferência manual dos λ (Brasil e África do Sul) |
| `docs/validacao-2025.md` | Backtest: previsão de 2025 × real |
| `docs/metodologia_indicadores.md` | Fontes complementares (Banco Mundial, IDH/PNUD) |
| `docs/teste-maquina-limpa.md` | Execução do zero em máquina limpa (PowerShell, Python 3.14) |
| `docs/roteiro-video.md` | Roteiro da apresentação em vídeo (~5 min) |
| `data/SOURCES.md` | Fontes de dados e critérios de coleta |

## 10. Testes

A suíte tem **46 testes** (`pytest`, em `tests/`):

- `test_poisson.py` — PMF, CDF, λ, casos extremos e aderência nas séries reais;
- `test_forecasting.py` — tendência, previsão e probabilidade acumulada;
- `test_loader.py` — validação do CSV, incluindo um CSV com defeitos plantados;
- `test_ranking.py` — ordem, colunas e exclusão de anos incompletos;
- `test_report.py` — seções, imagens embutidas e números do relatório;
- `test_narrator.py` — texto gerado com os números verificados, sem afirmar aderência onde não há.

Rode com `python -m pytest` e confira que todos passam antes de abrir um PR.

## 11. Limitações

- A contagem por afiliação é um **proxy** de produtividade: um artigo conta para o país da afiliação dos autores, não para onde a pesquisa foi feita; artigos com autores de vários países contam para mais de um país.
- A busca usou um único termo MeSH (`"Genetics"`); outros termos produziriam outros números.
- A previsão é de **curto prazo (um ano)** e usa tendência linear, que subestima séries em aceleração — no backtest de 2025, Estados Unidos e China ficaram fora do intervalo de 95%.
- Os valores **não foram normalizados** por população, investimento ou número de pesquisadores: o estudo mede produção absoluta, não qualidade ou impacto.
- Com apenas 11 anos, o teste de aderência tem baixo poder (2 graus de liberdade): "aderir" não prova que a série seja Poisson.

## 12. Integrantes

**Grupo 9 — Coletor e preditor de estudos genéticos**

| Integrante | RA |
|---|---:|
| Murylo Henrique Cardoso da Silva | 312399 |
| Maria Laura Cantareli de Aguiar | 312387 |
| Breno Silveira Domingues | 312320 |
| Manuela Castro de Souza | 312385 |

## 13. Licença

Consulte o arquivo `LICENSE` para obter informações sobre a licença do projeto.
