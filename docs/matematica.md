# Fundamentos Matemáticos do GenoTrend

Este documento apresenta os fundamentos estatísticos e matemáticos utilizados pelo **GenoTrend** para modelar a evolução anual de publicações científicas sobre genética por país, avaliar a adequação do modelo de Poisson aos dados históricos e projetar cenários para anos futuros.

> **Resumo da arquitetura estatística:** o GenoTrend combina a **distribuição de Poisson** (para modelar contagens discretas de publicações e quantificar incertezas e probabilidades) com a **regressão linear por mínimos quadrados** (para projetar a tendência temporal de λ em anos futuros).

---

## Visão Geral do Modelo e Funções

| Etapa / Conceito | Formulação Principal | Função | Papel no GenoTrend |
| :--- | :--- | :--- | :--- |
| **Estimação inicial de λ** | `λ = (1/n) × Σxᵢ` | `estimate_lambda()` | Calcula a média anual histórica de publicações. |
| **PMF** | `P(X = k) = e⁻λ × λᵏ / k!` | `pmf()` | Calcula a probabilidade exata de k publicações. |
| **CDF** | `P(X ≤ k) = Σ P(X = i)` | `cdf()` | Calcula probabilidades acumuladas e apoia quantis e intervalos. |
| **Índice de dispersão** | `D = s² / λ` | `dispersion_index()` | Diagnostica dispersão relativa à média. |
| **Teste qui-quadrado** | `χ² = Σ (Oᵢ - Eᵢ)² / Eᵢ` | `chi_square()` / `fits_poisson()` | Avalia a aderência dos dados observados à distribuição de Poisson. |
| **Projeção de tendência** | `λ_futuro = max(0, a × ano + b)` | `trend_lambda()` (`forecasting.py`) | Projeta λ para um ano futuro a partir de anos completos. |
| **Intervalo de previsão (95%)** | `[L, U] = [Q(0,025), Q(0,975)]` | `interval_95()` | Define a faixa central de 95% sob a distribuição de Poisson projetada. |
| **Probabilidade acumulada superior** | `P(X ≥ k) = 1 - P(X ≤ k - 1)` | `prob_at_least()` (`forecasting.py`) | Estima a chance de atingir ou superar k publicações. |

---

## 1. Distribuição de Poisson

A **distribuição de Poisson** é uma distribuição de probabilidade discreta usada para modelar o número de ocorrências de um evento em um intervalo fixo (tempo, espaço ou volume).

No **GenoTrend**, ela representa a quantidade de publicações científicas sobre genética registradas por país em cada ano:

- **X**: variável aleatória discreta que representa o número de publicações em um ano.
- **λ**: parâmetro não negativo (λ ≥ 0) que representa a quantidade média esperada de publicações no período.

\[
X \sim \text{Poisson}(\lambda)
\]

---

## 2. Estimativa do Parâmetro Lambda (λ)

Quando o parâmetro verdadeiro não é conhecido a priori, o GenoTrend calcula uma estimativa inicial λ a partir da média aritmética das contagens anuais observadas:

\[
\hat{\lambda} = \frac{1}{n}\sum_{i=1}^{n} x_i
\]

Onde:

- **xᵢ**: quantidade de publicações observada no ano i;
- **n**: quantidade de anos considerados na amostra;
- **λ̂**: média anual estimada de publicações.

> **Exemplo prático:** para três anos com 500, 600 e 700 publicações:

\[
\hat{\lambda} = \frac{500 + 600 + 700}{3} = 600
\]

> A média estimada é de **600 publicações por ano**.

**Implementação:** realizada pela função `estimate_lambda()` em `genotrend/poisson_model.py`.

---

## 3. Função de Massa de Probabilidade (PMF)

A **Função de Massa de Probabilidade** (*Probability Mass Function* — **PMF**) fornece a probabilidade de a variável aleatória assumir exatamente um valor inteiro específico k:

\[
P(X = k) = \frac{e^{-\lambda}\lambda^k}{k!}, \quad k \in \{0, 1, 2, \dots\}
\]

Onde:

- **k**: quantidade específica de publicações;
- **λ**: média esperada de publicações;
- **e**: constante de Euler (≈ 2,71828);
- **k!**: fatorial de k.

> **Exemplo prático:** considerando λ = 1, a probabilidade de ocorrer **nenhuma publicação** (k = 0) é:

\[
P(X = 0) = \frac{e^{-1} \cdot 1^0}{0!} \approx 0,3679
\]

> Isso corresponde a aproximadamente **36,79%**.

> **Nota numérica:** para contagens elevadas, como milhares de publicações, calcular λᵏ e k! diretamente pode gerar *overflow* ou perda de precisão numérica. Por isso, a função `pmf()` utiliza `math.lgamma()` para trabalhar em escala logarítmica antes de retornar a probabilidade.

---

## 4. Função de Distribuição Acumulada (CDF)

A **Função de Distribuição Acumulada** (*Cumulative Distribution Function* — **CDF**) indica a probabilidade de ocorrer **no máximo** k publicações em um ano:

\[
P(X \leq k) = \sum_{i=0}^{k} P(X = i)
\]

No GenoTrend, a função `cdf()` soma as probabilidades individuais obtidas pela PMF até o limite k, servindo de base para o cálculo de quantis, intervalos de previsão e probabilidades acumuladas.

---

## 5. Índice de Dispersão

O **índice de dispersão** compara a variabilidade observada nos dados com a média estimada:

\[
D = \frac{s^2}{\hat{\lambda}}
\]

Onde:

- **s²**: variância amostral das contagens anuais;
- **λ̂**: média amostral das contagens anuais.

Na distribuição de Poisson teórica, média e variância são iguais (Var(X) = E(X) = λ), o que torna D ≈ 1 o comportamento esperado sob aderência ao modelo.

| Valor do Índice (D) | Diagnóstico | Interpretação |
| :--- | :--- | :--- |
| **D ≈ 1** | Compatível com Poisson | Dispersão alinhada à igualdade entre média e variância. |
| **D ≫ 1** | Possível sobredispersão | Variância superior à média. |
| **D ≪ 1** | Possível subdispersão | Variância inferior à média. |

**Implementação:** calculado pela função `dispersion_index()` em `genotrend/poisson_model.py`.

---

## 6. Teste Qui-Quadrado de Aderência

O **teste qui-quadrado de aderência** verifica se as frequências observadas nos dados históricos são compatíveis com as frequências esperadas sob a distribuição de Poisson ajustada:

\[
\chi^2 = \sum_{i=1}^{m} \frac{(O_i - E_i)^2}{E_i}
\]

Onde:

- **Oᵢ**: frequência observada na classe i;
- **Eᵢ**: frequência esperada na classe i;
- **m**: quantidade efetiva de classes utilizadas.

### 6.1 Agrupamento das Observações

As observações são agrupadas em **até quatro classes**, delimitadas pelos quantis de **25%**, **50%** e **75%** da distribuição de Poisson ajustada:

1. **1ª classe:** valores menores ou iguais ao 1º quartil;
2. **2ª classe:** valores maiores que o 1º quartil e menores ou iguais ao 2º quartil;
3. **3ª classe:** valores maiores que o 2º quartil e menores ou iguais ao 3º quartil;
4. **4ª classe:** valores maiores que o 3º quartil.

Se houver empates entre limites de quartis, as classes correspondentes são agrupadas, podendo resultar em menos de quatro classes.

As frequências esperadas são obtidas a partir das probabilidades de cada classe, calculadas pela CDF da distribuição de Poisson e multiplicadas pelo total de anos observados.

### 6.2 Graus de Liberdade

Como o parâmetro λ é estimado a partir dos próprios dados, desconta-se um grau de liberdade adicional além da restrição de soma unitária:

\[
gl = m - 2
\]

Quando há quatro classes efetivas:

\[
gl = 4 - 2 = 2
\]

Se o agrupamento resultar em classes insuficientes, o teste não poderá ser realizado. A implementação gera um erro quando há menos de um grau de liberdade.

### 6.3 Critério de Decisão

O GenoTrend adota nível de significância de **5%** (α = 0,05). Para dois graus de liberdade, o valor crítico da distribuição qui-quadrado é:

\[
\chi^2_{\text{crítico}} \approx 5,991
\]

- **Se χ² calculado < χ² crítico:** não se rejeita a hipótese nula de aderência à distribuição de Poisson.
- **Se χ² calculado ≥ χ² crítico:** rejeita-se a hipótese nula de aderência à distribuição de Poisson.

> **Interpretação estatística:** não rejeitar a hipótese de aderência não prova que os dados foram gerados exatamente por um processo de Poisson. Significa apenas que a amostra não fornece evidência estatística suficiente, ao nível de 5%, para rejeitar o ajuste.

> **Limitação do teste:** como o GenoTrend utiliza séries históricas com um número relativamente pequeno de observações anuais, as frequências esperadas em algumas classes podem ser inferiores a 5. Essa condição pode comprometer a aproximação da distribuição qui-quadrado e, consequentemente, a confiabilidade do resultado do teste. Portanto, sua interpretação deve ser feita com cautela, considerando também o índice de dispersão e as características da série analisada.

**Implementação:** `chi_square()` calcula a estatística χ², e `fits_poisson()` aplica o critério de decisão.

---

## 7. Previsão de Publicações

Para estimar o cenário de publicações em um ano futuro, o GenoTrend combina **regressão linear** e **distribuição de Poisson**:

- A **regressão linear** projeta a tendência temporal média (λ futuro) com base nos dados históricos;
- A **distribuição de Poisson** parametrizada por λ futuro modela a distribuição discreta de contagens em torno dessa projeção.

### 7.1 Projeção por Regressão Linear

A função `trend_lambda()` ajusta uma reta aos anos históricos considerados completos pelo método dos mínimos quadrados:

\[
\hat{y} = a \cdot x + b
\]

Onde:

- **x**: ano observado;
- **ŷ**: valor ajustado pela reta de tendência;
- **a**: coeficiente angular (inclinação anual);
- **b**: intercepto.

Para um ano futuro específico, o parâmetro projetado é dado por:

\[
\lambda_{\text{futuro}} = \max(0, a \cdot \text{ano} + b)
\]

A limitação em zero impede projeções negativas de publicações caso a inclinação seja decrescente.

### 7.2 Intervalo de Previsão de 95%

Com base na distribuição de Poisson associada a λ futuro, a função `interval_95()` constrói um intervalo central de **95%** a partir da função quantílica discreta Q(p), definida como o menor inteiro k tal que P(X ≤ k) ≥ p:

\[
L = Q(0,025), \qquad U = Q(0,975)
\]

\[
\text{Intervalo de previsão} = [L, U]
\]

> **Importante:** [L, U] é um **intervalo de previsão** para a contagem anual sob a distribuição de Poisson projetada com parâmetro λ futuro. Ele não equivale a um intervalo de confiança para os parâmetros da regressão linear nem incorpora isoladamente a incerteza amostral da reta.

### 7.3 Probabilidades das Previsões

Além do intervalo de 95%, o modelo permite calcular:

- **Probabilidade exata de k publicações:** via `pmf()`, avaliada com o λ correspondente.
- **Probabilidade de pelo menos k publicações:** via `prob_at_least()`, calculada pelo complemento da CDF:

\[
P(X \geq k) = 1 - P(X \leq k - 1)
\]

---

## 8. Importância da Avaliação do Ajuste para as Previsões

A qualidade das probabilidades e dos intervalos gerados para o futuro depende de quão bem a distribuição de Poisson descreve o comportamento das contagens:

- Se a série histórica apresentar **sobredispersão** acentuada (D ≫ 1) ou desvio significativo no teste qui-quadrado, a variância real pode superar a média projetada, tornando um intervalo de Poisson excessivamente estreito.
- O **índice de dispersão** e o **teste qui-quadrado de aderência** funcionam como diagnósticos para verificar se o pressuposto de Poisson é razoável naquele recorte de país e período.
- A **regressão linear** captura tendências lineares de crescimento ou queda nos anos completos, mas não garante precisão preditiva diante de mudanças estruturais, tendências não lineares ou alterações nas bases de dados.

Em conjunto, a combinação de regressão linear e distribuição de Poisson oferece uma abordagem transparente e interpretável para acompanhar a evolução histórica das publicações científicas e estimar cenários futuros com sua respectiva incerteza probabilística.

---

## Ver também

- `docs/aderencia.md` — tabela de aderência por país (λ, dispersão, χ²) e interpretação;
- `docs/resultados.md` — ranking completo dos cinco países;
- `docs/validacao-2025.md` — backtest: previsão de 2025 × real;
- `docs/conferencia.md` — conferência manual dos λ (Brasil e África do Sul).