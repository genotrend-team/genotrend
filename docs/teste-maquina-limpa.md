# Teste de Máquina Limpa (Issue #40)

Registro da validação de instalação e execução completa do **GenoTrend** em um ambiente virtual (`venv`) criado do zero, garantindo que as dependências declaradas em `requirements.txt` são suficientes para gerar o relatório HTML via CLI.

## Ambiente de Execução

- **Sistema Operacional:** Windows (PowerShell)
- **Versão do Python:** Python 3.14
- **Diretório do projeto:** `genotrend`
- **Data do teste:** 2026-11-26

### Criação do ambiente virtual do zero

**Windows (PowerShell):**
```powershell
python -m venv .venv
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1