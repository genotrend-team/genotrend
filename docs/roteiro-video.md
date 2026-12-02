# Roteiro do vídeo — GenoTrend (v4, formal e enxuto, ~5 min)

Apresentação em vídeo do projeto final (SI204). Sem arguição: o vídeo precisa responder sozinho às dúvidas prováveis. Narração em registro formal, mas em fala corrida e coesa. Os detalhes completos ficam no README e nos docs do repositório — o vídeo apresenta o conceito, o método em resumo, os dados e os resultados.

**Formato:** vídeo horizontal 1920×1080 (16:9), narração dos 4 membros + gravação de tela do sistema rodando + gráficos do projeto. Sem slides.
**Duração-alvo:** ~5 minutos (confirmar o máximo com a professora).
**Ritmo de leitura:** ~130 palavras/min. Grave cada fala em 2–3 takes e escolha o melhor.

---

## Cena 1 — Abertura (Breno, ~30 s)
**Na tela:** capa do vídeo (título do projeto + nomes do grupo).

> "Bom dia. Nós somos o grupo do GenoTrend: Breno, Maria, Manuela e Murylo. Neste projeto, analisamos a produtividade em pesquisa genética de cinco países — Brasil, Estados Unidos, Alemanha, China e África do Sul — por meio da modelagem de Poisson, com o objetivo de comparar as produções, avaliar o comportamento das séries e projetar o ano de 2026."

## Cena 2 — A ideia (Maria, ~35 s)
**Na tela:** os 5 países no mapa ou os nomes surgindo.

> "O ponto de partida foi uma pergunta direta: quantos artigos de genética cada país publica por ano, e o que se pode esperar do ano seguinte? Como esses valores são contagens anuais de eventos independentes, adotamos a distribuição de Poisson como modelo. A partir dela, estimamos a taxa média de cada país, verificamos se o modelo descreve adequadamente os dados e construímos a previsão para 2026 com intervalo de confiança. Os cinco países foram escolhidos de modo a representar um continente cada um."

## Cena 3 — Os dados (Murylo, ~40 s)
**Na tela:** tabela de totais por país.

> "Os dados foram obtidos do PubMed, a principal base de literatura biomédica, por meio da API E-utilities. Foram coletados os artigos classificados com o termo MeSH Genetics e associados a cada país pela afiliação institucional dos autores, no período de 2015 a 2025. O conjunto totaliza 72.942 publicações, das quais 42.059 correspondem à China, um volume superior à soma dos outros quatro países. A coleta foi automatizada por um script desenvolvido pelo grupo, com registro em log e arquivos brutos versionados."

## Cena 4 — O método (Manuela, ~40 s)
**Na tela:** gráfico da distribuição de Poisson dos 5 países em escala única.

> "A escolha da distribuição de Poisson se justifica pela natureza dos dados, uma vez que publicações anuais são contagens de eventos que ocorrem de forma independente ao longo do tempo. O parâmetro central do modelo é o lambda, estimado pela média anual de cada país, e a partir dele calculamos as probabilidades de cada quantidade de publicações e o intervalo que concentra 95% dos resultados prováveis. A adequação do modelo a cada série foi avaliada pelo teste qui-quadrado."

## Cena 5 — Ranking (Murylo, ~30 s)
**Na tela:** gráfico de ranking + série temporal.

> "Somados os onze anos, o ranking de produção é liderado pela China, com 42.059 artigos, seguida pela Alemanha, com 14.931, pelos Estados Unidos, com 8.147, pelo Brasil, com 5.828, e pela África do Sul, com 1.977. O resultado mais expressivo é a distância da China em relação aos demais, já que o país publica quase o triplo do segundo colocado."

## Cena 6 — Aderência (Manuela, ~40 s)
**Na tela:** tabela de aderência (λ, dispersão, χ², adere?).

> "O teste de aderência mostrou um quadro dividido entre os países. Para o Brasil, os Estados Unidos e a África do Sul, o modelo de Poisson descreve bem os dados, indicando uma variação anual compatível com o acaso. Para a Alemanha e a China, o modelo não adere, o que revela um crescimento mais rápido do que o esperado sob o modelo. No caso chinês, o índice de dispersão de 271,92 confirma um crescimento acelerado e sustentado ao longo do período."

## Cena 7 — Previsão 2026 (Manuela, ~45 s)
**Na tela:** gráfico de previsão por país (histórico + ponto de 2026 com intervalo).

> "A previsão para 2026 combina a tendência linear de cada série com a distribuição de Poisson projetada, resultando em 5.536 publicações para a China, 1.357 para a Alemanha, 759 para os Estados Unidos, 543 para o Brasil e 183 para a África do Sul. A confiabilidade do método foi verificada por meio de um backtest, no qual 2025 foi previsto apenas com dados até 2024, com erro médio de 11,4% e três dos cinco países dentro do intervalo. Como Estados Unidos e China aceleraram em 2025, suas previsões para 2026 devem ser interpretadas como um piso."

## Cena 8 — Demo gravada (Breno, < 1 min, gravação de tela)
**Sequência da gravação:** (1) rodar `python -m genotrend.cli --all` e mostrar a saída no terminal; (2) rodar `python -m genotrend` e mostrar a mensagem de relatório gerado; (3) abrir `output/report.html` no navegador e rolar pelas seções mostrando os gráficos. Tudo roda offline a partir do CSV versionado — grave um take sem Wi-Fi para provar.

> "Para demonstrar o funcionamento do sistema, executaremos os dois comandos principais. O primeiro apresenta, no terminal, o ranking, as taxas estimadas, os intervalos e a previsão dos cinco países. O segundo gera o relatório completo em HTML, com os quatro gráficos e todas as tabelas do estudo. Internamente, o sistema valida os dados, estima o modelo, projeta a tendência e compila o relatório de forma automática, com cobertura de 42 testes. Os detalhes de cada etapa estão documentados no README e nos demais documentos do repositório."

## Cena 9 — Limitações (Maria, ~35 s)
**Na tela:** texto curto das limitações, uma por vez.

> "Cabe registrar as limitações do estudo. O país atribuído a cada artigo é o da afiliação dos autores, e não necessariamente o local onde a pesquisa foi realizada. Além disso, a busca utilizou um único termo MeSH, e a tendência linear adotada tende a subestimar séries em aceleração. Por fim, os valores não foram normalizados por população ou por investimento em pesquisa, de modo que o estudo mede produção absoluta, e não qualidade ou impacto."

## Cena 10 — Conclusão (Manuela, ~30 s)
**Na tela:** fechamento com os 4 nomes.

> "Em síntese, a China concentra mais da metade da produção mundial em genética no período analisado, o modelo de Poisson descreve adequadamente três dos cinco países, e a previsão para 2026 foi construída e validada. O sistema está completo, da coleta dos dados ao relatório final, e todo o material está disponível no repositório do projeto. Agradecemos a atenção."

---

## Como o projeto funciona (resumo para a gravação)

| Etapa | Onde | O que faz |
|---|---|---|
| Coleta | `scripts/collect_pubmed.py` | Consulta o PubMed (MeSH "Genetics" + afiliação) e gera `data/genetic_publications.csv` + log + JSONs brutos. Já rodou; o CSV está versionado. |
| Carga e validação | `genotrend/data_loader.py` | Lê o CSV, valida colunas/valores e filtra os anos completos. |
| Modelo | `genotrend/poisson_model.py` | λ (média), PMF/CDF via `lgamma`, dispersão, qui-quadrado, intervalo de 95%. |
| Previsão | `genotrend/forecasting.py` | Tendência linear → λ de 2026 → previsão com intervalo. |
| Ranking | `genotrend/ranking.py` | Ordena os países por total, média e λ. |
| Gráficos | `genotrend/visualization.py` | 4 PNGs em `output/`: ranking, série temporal, PMF dos 5 países em escala única e histórico + previsão por país. |
| Relatório | `genotrend/report.py` | Monta `output/report.html` com as 6 seções e os gráficos embutidos. |
| Interface | `genotrend/cli.py` / `__main__.py` | Os dois comandos da demo. |

**Comandos:**
- `python -m genotrend.cli --all` — ranking + λ + intervalos + previsão no terminal.
- `python -m genotrend.cli --country Brazil` — o mesmo para um país.
- `python -m genotrend` — pipeline completo: gera `output/report.html` + 4 PNGs.
- `python -m pytest` — 42 testes (exige `pip install pytest`; o pytest não está no `requirements.txt`).

**Para rodar do zero (Windows/PowerShell):**
```powershell
git clone https://github.com/genotrend-team/genotrend.git
cd genotrend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m genotrend
```
Depois é só abrir `output/report.html` no navegador.

## Dicas de gravação

- Grave em ambiente silencioso, microfone perto da boca; 2–3 takes por fala.
- Na demo, aumente a fonte do terminal e do navegador antes de gravar.
- Confira o áudio de cada take antes de passar para a montagem.
- Montagem: cenas na ordem acima; conferir legibilidade e tempo total.
