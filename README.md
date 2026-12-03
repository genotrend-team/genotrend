# GenoTrend

## 1. Sobre o projeto

O **GenoTrend** é um projeto de coleta e análise de publicações científicas relacionadas à genética. Seu objetivo é acompanhar a quantidade de publicações por país ao longo dos anos, gerar rankings e utilizar modelos estatísticos para analisar tendências e realizar previsões.

O projeto coleta dados do PubMed e realiza análises para cinco países:

- Brasil
- Estados Unidos
- Alemanha
- China
- África do Sul

O período histórico analisado é de 2015 a 2025, e o projeto utiliza esses dados para gerar previsões para 2026.

As principais funcionalidades são:

- Coleta de dados de publicações científicas;
- Organização e validação dos dados;
- Cálculo de rankings por país;
- Aplicação do modelo de Poisson;
- Geração de previsões;
- Criação de gráficos e de um relatório em HTML.

## 2. Instalação

### Pré-requisitos

Para executar o projeto, é necessário ter:

- Python instalado;
- Git instalado;
- Acesso à internet para realizar novas coletas de dados.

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

## 3. Como executar

### Executar o projeto completo

Na pasta principal do repositório, execute:

```bash
python -m genotrend
```

Esse comando executa o fluxo principal do projeto, que inclui a leitura e validação dos dados, os cálculos estatísticos, a geração dos gráficos e a criação do relatório HTML.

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

A coleta depende de conexão com a internet e utiliza as configurações definidas em `config.json`.

**Observação:** a coleta não é necessária para executar o projeto quando o arquivo `data/genetic_publications.csv` já está disponível no repositório.

## 4. Exemplo de saída

Ao executar o comando:

```bash
python -m genotrend
```

O terminal apresenta uma mensagem semelhante a:

```text
Relatório gerado em output\report.html
```

O arquivo HTML apresenta os resultados da análise, incluindo rankings, previsões e visualizações dos dados.

Os gráficos gerados são salvos na pasta `output/`. Entre eles estão:

- Comparações e rankings de publicações por país;
- Séries temporais;
- Distribuições de probabilidade;
- Gráficos de previsão.

Para visualizar os resultados, abra o arquivo `output/report.html` em um navegador.

## 5. Fontes de dados

A principal fonte de dados utilizada pelo GenoTrend é o **PubMed**, uma base de dados de publicações científicas mantida pela National Library of Medicine (NLM), dos Estados Unidos.

A coleta é realizada por meio da API **NCBI E-utilities**, utilizando informações de afiliação dos autores, ano de publicação e o termo relacionado à genética.

Os dados coletados são organizados por país e ano, considerando o período de 2015 a 2025.

Os arquivos utilizados pelo projeto são:

- `data/genetic_publications.csv`: base principal com a quantidade de publicações por país e ano;
- `data/raw/`: arquivos JSON armazenados durante a coleta;
- `data/SOURCES.md`: documentação complementar sobre as fontes de dados e os indicadores.

Para mais informações sobre as fontes e os critérios utilizados, consulte `data/SOURCES.md`.

## 6. Estrutura do projeto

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
│   ├── matematica.md
│   ├── metodologia_indicadores.md
│   ├── resultados.md
│   ├── roteiro-video.md
│   ├── slides-apresentacao.pptx
│   └── validacao-2025.md
│
├── genotrend/
│   ├── coleta_dados/
│   ├── cli.py
│   ├── data_loader.py
│   ├── forecasting.py
│   ├── poisson_model.py
│   ├── ranking.py
│   ├── report.py
│   ├── visualization.py
│   └── __main__.py
│
├── output/
│   ├── report.html
│   └── gráficos gerados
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

- `collect_pubmed.py`: realiza a coleta de publicações científicas no PubMed.
- `data_loader.py`: carrega e valida os dados.
- `ranking.py`: calcula o ranking de publicações por país.
- `poisson_model.py`: implementa os cálculos relacionados ao modelo de Poisson.
- `forecasting.py`: realiza as previsões.
- `visualization.py`: gera os gráficos.
- `report.py`: organiza os resultados em um relatório HTML.
- `cli.py`: disponibiliza os comandos de execução.
- `__main__.py`: permite executar o projeto com `python -m genotrend`.

## 7. Integrantes

**Grupo 9 — Coletor e preditor de estudos genéticos**

| Integrante | RA |
|---|---:|
| Murylo Henrique Cardoso da Silva | 312399 |
| Maria Laura Cantareli de Aguiar | 312387 |
| Breno Silveira Domingues | 312320 |
| Manuela Castro de Souza | 312385 |

## 8. Licença

Consulte o arquivo `LICENSE` para obter informações sobre a licença do projeto.