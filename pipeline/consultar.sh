#!/usr/bin/env bash
# Executa um .sql da carga no BigQuery, com os parâmetros da base e limite de 1 GB por consulta.
set -euo pipefail
sql=$(python3 "$(dirname "$0")/montar_sql.py" "$1")
bq --headless --project_id="$PROJETO" --location="$REGIAO" --format=csv query --use_legacy_sql=false \
  --maximum_bytes_billed=1000000000 \
  --parameter="pacote:STRING:$PACOTE" --parameter="fonte:STRING:biodcase-2026-task2" \
  --parameter="versao_split:STRING:biodcase-2026-v2-original" --parameter="sha256:STRING:$DATA_SHA256" \
  --parameter="md5:STRING:$DATA_MD5" --parameter="manifesto:STRING:$MANIFESTO_SHA256" \
  --parameter="gravacoes:INT64:$N_GRAVACOES" --parameter="anotacoes:INT64:$N_ANOTACOES" "$sql"
