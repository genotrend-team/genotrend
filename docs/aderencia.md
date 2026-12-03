# Aderência ao modelo de Poisson

Apenas anos completos (2015–2025). Dispersão = variância/média (≈1 é compatível com Poisson). χ² a 95%, com gl = classes − 2.

| País | Anos | λ | Dispersão | χ² | gl | Adere? |
|---|---|---|---|---|---|---|
| Brasil | 11 | 529,8 | 9,31 | 5,24 | 2 | Sim |
| Estados Unidos | 11 | 740,6 | 7,46 | 3,15 | 2 | Sim |
| Alemanha | 11 | 1.357,4 | 15,71 | 7,64 | 2 | Não |
| China | 11 | 3.823,5 | 271,92 | 8,28 | 2 | Não |
| África do Sul | 11 | 179,7 | 2,88 | 2,69 | 2 | Sim |

## Interpretação

Brasil, Estados Unidos e África do Sul aderem ao modelo pelo χ²; Alemanha e China não, e isso é um achado, não um erro: a dispersão (15,71 e 271,92) é muito maior que 1, coerente com séries em crescimento, que um λ constante não descreve.

Mesmo os países que aderem têm dispersão bem acima de 1 (9,31; 7,46; 2,88), e com 11 anos o limite de 95% do índice é cerca de 1,83. Com apenas 2 graus de liberdade, o χ² tem baixo poder, então "aderir" aqui não prova que a série seja Poisson.

Na prática, os intervalos de previsão baseados em Poisson tendem a subestimar a variação real em todos os países, e mais ainda na Alemanha e na China.






