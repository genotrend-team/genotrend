# Validação 2025: backtest (previsão x real)

**Método:** prever 2025 usando só 2015–2024 como treino (`trend_lambda`, tendência linear por mínimos quadrados, em `genotrend/forecasting.py`) e comparar com o 2025 real, que é ano completo no CSV final. O backtest mede o erro da previsão antes de usá-la para 2026.

| País | Previsto 2025 (λ) | Real 2025 | Erro | Erro % | IC 95% | Real dentro do IC? |
|---|---|---|---|---|---|---|
| Brasil | 552,6 | 515 | +37,6 | +7,3% | 507–599 | Sim |
| EUA | 688,5 | 901 | −212,5 | −23,6% | 638–740 | Não |
| Alemanha | 1.345,5 | 1.382 | −36,5 | −2,6% | 1.274–1.418 | Sim |
| China | 4.927,7 | 5.943 | −1.015,3 | −17,1% | 4.791–5.066 | Não |
| África do Sul | 178,5 | 191 | −12,5 | −6,5% | 153–205 | Sim |

Erro percentual absoluto médio: **11,4%**.

## Interpretação

O backtest acerta nas séries estáveis e erra nas séries em aceleração. Brasil, Alemanha e África do Sul caem dentro do intervalo de 95%, com erros de até 7,3%. EUA e China ficam fora: os dois aceleraram em 2025 (EUA saltou de 739 em 2024 para 901; China, de 4.879 para 5.943) e a tendência linear, que é a média da década, não acompanha a aceleração do último ano — ela subestima os dois.

## O que isso implica para a previsão de 2026

A previsão de 2026 pelo mesmo método (λ de 542,8 no Brasil; 5.536,2 na China) herda esse viés: para EUA e China, o valor pontual deve ser lido como piso, não como centro — o crescimento recente sugere que o real pode ficar acima. O intervalo de 95% continua válido como faixa, mas o backtest mostra que ele cobre 3 de 5 países, não 5 de 5. Essa limitação está registrada no relatório (seção de limitações, texto gerado pelo narrador) e no README — não se promete precisão maior do que o backtest sustenta.
