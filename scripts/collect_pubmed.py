# Importe a classe timezone junto com datetime
from datetime import datetime, timezone

data_execucao = datetime.now(timezone.utc).isoformat()
