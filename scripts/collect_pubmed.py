# Importe a classe timezone junto com datetime
from datetime import datetime, timezone

# ❌ Deprecado (gera aviso nas versões recentes do Python)
# data_execucao = datetime.utcnow().isoformat()

# ✅ Forma recomendada no Python 3.12+
data_execucao = datetime.now(timezone.utc).isoformat()
