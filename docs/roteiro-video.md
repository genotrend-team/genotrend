# Roteiro do vídeo — GenoTrend (v3, narração humanizada)

Apresentação em vídeo do projeto final (SI204). Sem arguição: o vídeo precisa responder sozinho às dúvidas prováveis. Cada cena tem narração em fala corrida (do jeito que uma pessoa fala gravando) e a indicação do que aparece na tela.

**Formato:** vídeo horizontal 1920×1080 (16:9), narração dos 4 membros + gravação de tela do sistema rodando + gráficos do projeto. Sem slides.
**Duração-alvo:** ~8–10 min (confirmar o máximo com a professora).
**Ritmo de leitura:** ~130 palavras/min. Grave cada fala em 2–3 takes e escolha o melhor.

---

## Cena 1 — Abertura (Breno, ~35 s)
**Na tela:** capa do vídeo (título do projeto + nomes do grupo).

> "Olá, nós somos o grupo do GenoTrend: eu sou o Breno, e comigo estão a Maria, a Manuela e o Murylo. No nosso projeto, a gente analisou quantos artigos de genética cinco países publicam por ano — Brasil, Estados Unidos, Alemanha, China e África do Sul — e usamos um modelo estatístico chamado Poisson para entender esse comportamento e prever o que deve acontecer em 2026."

## Cena 2 — A ideia (Maria, ~50 s)
**Na tela:** os 5 países no mapa ou os nomes surgindo.

> "A ideia do projeto nasceu de uma pergunta simples: quantos artigos de genética cada país publica por ano, e o que a gente pode esperar do ano seguinte? Como esses números são contagens anuais, a gente escolheu a distribuição de Poisson, que é o modelo certo para esse tipo de dado. Com ela, estimamos a média de cada país, testamos se o modelo realmente descreve os dados e projetamos 2026 com uma margem de incerteza. Para representar o mundo, escolhemos um país de cada continente."

## Cena 3 — Os dados (Murylo, ~55 s)
**Na tela:** tabela de totais por país.

> "Os dados vieram do PubMed, que é a maior base de artigos de saúde do mundo. A gente buscou todos os artigos com o termo de genética e com afiliação em cada um dos cinco países, cobrindo os anos de 2015 a 2025. No total, foram 72.942 artigos. A China lidera com 42.059 publicações, e esse número sozinho é maior do que a soma dos outros quatro países. Toda a coleta foi feita por um script que nós mesmos escrevemos, e os arquivos brutos ficaram versionados no repositório."

## Cena 4 — Por que Poisson (Manuela, ~55 s)
**Na tela:** gráfico da distribuição de Poisson (PMF dos 5 países).

> "E por que Poisson? Porque publicar artigos é um evento que acontece de forma independente ao longo do ano, e é exatamente esse tipo de contagem que a distribuição de Poisson descreve. O coração do modelo é um número chamado lambda, que representa a média anual de publicações de cada país. A partir dele, a gente calcula a probabilidade de qualquer quantidade de artigos acontecer num ano, e também monta um intervalo que contém 95% dos resultados prováveis. Para saber se o modelo combina com a realidade, usamos um teste chamado qui-quadrado."

## Cena 5 — Ranking (Murylo, ~45 s)
**Na tela:** gráfico de ranking + série temporal.

> "Quando a gente soma os onze anos, o ranking fica assim: a China em primeiro, com 42.059 artigos; a Alemanha em segundo, com 14.931; os Estados Unidos em terceiro, com 8.147; o Brasil em quarto, com 5.828; e a África do Sul em quinto, com 1.977. O que mais chama atenção é a distância da China para todo o resto, porque ela publica quase três vezes mais que o segundo colocado."

## Cena 6 — Aderência (Manuela, ~60 s)
**Na tela:** tabela de aderência (λ, dispersão, χ², adere?).

> "A gente também testou se o modelo de Poisson realmente descreve o comportamento de cada país, e o resultado foi dividido. Para o Brasil, os Estados Unidos e a África do Sul, o modelo adere bem aos dados, o que significa que a variação ano a ano é compatível com o acaso. Já para a Alemanha e para a China, o modelo não adere, e isso também é um resultado importante, porque mostra que a produção desses países cresce mais rápido do que o acaso explicaria. No caso da China, o índice de dispersão passou de 270, o que é sinal de crescimento acelerado, e não de ruído."

## Cena 7 — Previsão 2026 (Manuela, ~60 s)
**Na tela:** gráfico de previsão dos 5 países com intervalos.

> "Com o modelo pronto, a gente projetou 2026 combinando a tendência de crescimento de cada país com a distribuição de Poisson. A previsão ficou em 5.536 artigos para a China, 1.357 para a Alemanha, 759 para os Estados Unidos, 543 para o Brasil e 183 para a África do Sul. E para saber se essa previsão é confiável, testamos o método prevendo 2025 usando só os dados até 2024. O erro médio foi de 11,4%, e três dos cinco países caíram dentro do intervalo previsto. Como os Estados Unidos e a China aceleraram em 2025, a previsão deles para 2026 deve ser lida como um piso, e não como um teto."

## Cena 8 — Demo gravada (Breno, < 1 min, gravação de tela)
**Sequência da gravação:** (1) rodar `python -m genotrend.cli --all` e mostrar a saída no terminal; (2) rodar `python -m genotrend` e mostrar a mensagem de relatório gerado; (3) abrir `output/report.html` no navegador e rolar pelas seções mostrando os gráficos. Tudo roda offline a partir do CSV versionado — grave um take sem Wi-Fi para provar.

> "Agora eu vou mostrar o sistema funcionando de verdade. Com um único comando, o programa mostra o ranking, a média de cada país, os intervalos e a previsão para 2026, tudo no terminal. Com um segundo comando, ele gera um relatório completo em HTML, com os quatro gráficos e todas as tabelas. Por trás disso, o programa valida os dados, calcula o modelo, projeta a tendência e monta o relatório sozinho. E tudo isso é coberto por 42 testes automatizados, que garantem que cada parte funciona. Quem quiser os detalhes de cada etapa encontra tudo explicado no README e nos documentos do repositório."

## Cena 9 — Limitações (Maria, ~55 s)
**Na tela:** texto curto das limitações, uma por vez.

> "Como todo estudo, o nosso também tem limitações, e é importante deixar isso claro. A primeira é que o país contado é o da instituição do autor, e não necessariamente o país onde a pesquisa foi feita. A segunda é que usamos um único termo de busca, então outros termos dariam outros números. A terceira é que a tendência que usamos é linear, e ela subestima países que estão acelerando, como aconteceu com os Estados Unidos e a China em 2025. E por fim, a gente não normalizou os números por população nem por investimento em pesquisa, então o estudo mede produção absoluta, e não qualidade ou impacto."

## Cena 10 — Conclusão (Manuela, ~50 s)
**Na tela:** fechamento com os 4 nomes.

> "Para fechar, o que a gente concluiu foi o seguinte: a China domina a produção em genética no mundo, com mais da metade de tudo que foi publicado. O modelo de Poisson descreve bem o Brasil, os Estados Unidos e a África do Sul, enquanto a Alemanha e a China crescem além do que o modelo prevê. A previsão para 2026 foi gerada e validada, e o sistema está completo, desde a coleta dos dados até o relatório final. Obrigado pela atenção!"

---

## Como o projeto funciona (resumo para a gravação)

| Etapa | Onde | O que faz |
|---|---|---|
| Coleta | `scripts/collect_pubmed.py` | Consulta o PubMed (MeSH "Genetics" + afiliação) e gera `data/genetic_publications.csv` + log + JSONs brutos. Já rodou; o CSV está versionado. |
| Carga e validação | `genotrend/data_loader.py` | Lê o CSV, valida colunas/valores e filtra os anos completos. |
| Modelo | `genotrend/poisson_model.py` | λ (média), PMF/CDF via `lgamma`, dispersão, qui-quadrado, intervalo de 95%. |
| Previsão | `genotrend/forecasting.py` | Tendência linear → λ de 2026 → previsão com intervalo. |
| Ranking | `genotrend/ranking.py` | Ordena os países por total, média e λ. |
| Gráficos | `genotrend/visualization.py` | 4 PNGs em `output/`: ranking, série temporal, PMF dos 5 países e previsão dos 5 países. |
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
