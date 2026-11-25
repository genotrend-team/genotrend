# Roteiro do vídeo — GenoTrend

Apresentação em vídeo, ~10 min + demo gravada (< 1 min). A ordem dos
slides é a ordem das cenas: cada cena é um slide + a fala de quem
apresenta. Gravar cada cena separada; a montagem junta tudo na ordem.

## Cena 1 — Título (~30 s) — Breno

> "Oi, a gente é o grupo GenoTrend, de TADS. Nesse vídeo, a gente mostra
> como a produção em pesquisa genética se distribui entre cinco países —
> Brasil, Estados Unidos, Alemanha, China e África do Sul — de 2015 a
> 2025, usando o modelo de Poisson."

## Cena 2 — A ideia (~1 min) — Maria

> "A pergunta é simples: quais países produzem mais pesquisa em genética,
> e dá pra prever a produção do ano seguinte? A métrica é a contagem de
> publicações no PubMed, filtrada pelo termo MeSH Genetics e pela
> afiliação dos autores. Um país por continente, pra comparar realidades
> diferentes."

## Cena 3 — Os dados (~1 min) — Murylo

> "A coleta foi feita direto no PubMed, com a query MeSH, de 2015 a 2025.
> São 72.942 publicações em 55 linhas: China 42.059, Alemanha 14.931,
> Estados Unidos 8.147, Brasil 5.828 e África do Sul 1.977. A coleta foi
> validada duas vezes, com regeneração idêntica, e os dados brutos estão
> versionados no repositório."

## Cena 4 — Por que Poisson (~1 min) — Manuela

> "A gente conta publicações por ano, e contagens por ano são o caso
> clássico da distribuição de Poisson. O parâmetro lambda é a média
> anual: no Brasil, 529,8 publicações por ano. A partir do lambda, o
> modelo dá a probabilidade de cada contagem e o intervalo de 95%. E a
> gente testa se a série de cada país realmente adere ao modelo, com o
> teste de qui-quadrado."

## Cena 5 — Ranking (~1 min) — Murylo

> "No total de 2015 a 2025, a China lidera com folga: 42.059 publicações.
> Depois vêm Alemanha, com 14.931, Estados Unidos, com 8.147, Brasil, com
> 5.828, e África do Sul, com 1.977. O ranking usa só anos completos, e
> 2025 é um ano completo, então entra na conta."

## Cena 6 — Aderência (~1 min) — Manuela

> "O teste de aderência diz que Brasil, Estados Unidos e África do Sul
> seguem o modelo de Poisson. Alemanha e China, não — a variação delas é
> maior do que o modelo espera. Isso é um achado, não um erro: a China,
> por exemplo, tem dispersão 271,9, ou seja, cresce de forma acelerada
> demais para uma Poisson simples. A não-aderência vai para as
> limitações, e o modelo continua valendo para os outros três."

## Cena 7 — Previsão 2026 (~1 min) — Manuela

> "Para 2026, a previsão é Brasil 543, Estados Unidos 759, Alemanha
> 1.357, China 5.536 e África do Sul 183. A gente testou o método
> prevendo 2025 com os dados até 2024: o erro médio foi 11,4%, e 3 dos 5
> países ficaram dentro do intervalo de 95%. Estados Unidos e China
> ficaram fora porque aceleraram em 2025 — então as previsões de 2026
> para esses dois devem ser lidas como um piso, não como um teto."

## Cena 8 — Demo (< 1 min) — Breno

Gravação de tela, sem narração longa — só o comando e o resultado.
Terminal aberto na raiz do repositório, venv ativado.

```bash
python -m genotrend.cli --all
python -m genotrend
```

Mostrar a saída do `--all` (os 5 países) e depois o pipeline gerando
o relatório (`Relatório gerado em output/report.html`) e o HTML aberto
no navegador. Plano B sem internet: desligar o Wi-Fi e rodar de novo —
o CSV versionado dispensa rede.

## Cena 9 — Limitações (~1 min) — Maria

> "Três limitações. Primeiro, a contagem por afiliação é um proxy: um
> artigo conta para o país da afiliação, não para onde a pesquisa foi
> feita. Segundo, a previsão é de curto prazo e usa tendência linear,
> que subestima séries em aceleração. Terceiro, Alemanha e China não
> aderem ao modelo — para elas, o intervalo de previsão subestima a
> variação real."

## Cena 10 — Conclusão (~1 min) — Manuela

> "Pra fechar: primeiro, a produção em genética é muito concentrada — a
> China sozinha tem mais publicações que os outros quatro juntos.
> Segundo, o modelo de Poisson funciona para três dos cinco países e a
> exceção é informativa. Terceiro, dá pra prever o ano seguinte com erro
> médio de 11%, e o sistema inteiro — coleta, modelo, previsão e
> relatório — roda com um comando só. Obrigada."

## Dicas de gravação

- Gravar em lugar silencioso, celular ou microfone perto da boca.
- Falar devagar; 1 min de fala são ~130 palavras — os textos acima já
  estão nesse tamanho.
- Gravar cada cena 2–3 vezes e escolher o melhor take (T6.2).
- A demo é a única cena com tela; o resto é a pessoa falando sobre o
  slide.
