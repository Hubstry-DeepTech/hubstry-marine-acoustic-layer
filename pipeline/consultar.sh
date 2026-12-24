#!/usr/bin/env bash
# Executa um arquivo .sql da carga no BigQuery, com os parâmetros da base e limite de 1 GB por consulta.
# O SQL vai pela entrada padrão porque o bq leria um comentário inicial ("--") como opção.
set -euo pipefail
bq --headless --project_id="$PROJETO" --location="$REGIAO" --format=csv query --use_legacy_sql=false \
  --maximum_bytes_billed=1000000000 \
  --parameter="pacote:STRING:$PACOTE" --parameter="fonte:STRING:biodcase-2026-task2" \
  --parameter="versao_split:STRING:biodcase-2026-v2-original" --parameter="sha256:STRING:$DATA_SHA256" \
  --parameter="gravacoes:INT64:$N_GRAVACOES" --parameter="anotacoes:INT64:$N_ANOTACOES" < "$1"
