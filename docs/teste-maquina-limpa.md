# Teste de Máquina Limpa (Issue #40)

Registro da validação de instalação e execução completa do **GenoTrend** em um ambiente virtual (`venv`) criado do zero, garantindo que as dependências declaradas em `requirements.txt` são suficientes para gerar o relatório HTML via CLI.

## Ambiente de execução (26/11/2026, Murylo)

- **Sistema Operacional:** Windows (PowerShell)
- **Versão do Python:** Python 3.14
- **Diretório do projeto:** `genotrend`
- **Data do teste:** 2026-11-26

## Procedimento

### 1. Criação do ambiente virtual do zero

**Windows (PowerShell):**

```powershell
python -m venv .venv
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1
```

**Linux ou macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalação das dependências

Com o ambiente virtual ativado, execute:

```bash
pip install -r requirements.txt
```

As dependências declaradas são só três — `numpy`, `pandas` e `matplotlib`. O `pytest` usado na suíte de testes **não** está no `requirements.txt` e precisa ser instalado separadamente (`pip install pytest`) se quiser rodar os testes.

### 3. Execução do projeto

```bash
python -m genotrend
```

Saída esperada:

```text
Relatório gerado em output/report.html
```

Para conferir os números no terminal:

```bash
python -m genotrend.cli --all
```

## Resultado

**Verificação repetida em 03/12/2026** (Python 3.12.3, venv criado do zero, só `pip install -r requirements.txt`):

- Instalação concluiu sem erros (numpy 2.5.5, pandas 3.1.2, matplotlib 3.11.2);
- `python -m genotrend` gerou `output/report.html` (476.790 bytes) e os 4 gráficos (`ranking.png`, `timeseries.png`, `pmf_paises.png`, `forecast_paises.png`);
- `python -m genotrend.cli --all` exibiu os 5 países com os valores verificados (Brasil λ 529,8, 4º com 5.828 publicações, previsão 2026 de 542,8).

**Conclusão:** as dependências declaradas em `requirements.txt` são suficientes para executar o projeto completo e gerar o relatório em uma máquina limpa, sem nenhuma instalação extra.
