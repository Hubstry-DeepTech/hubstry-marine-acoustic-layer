#!/usr/bin/env bash
# Confere no Cloud Storage o pacote (MD5) e as evidências. Só leitura.
# Responde "completo" ou "incompleto"; arquivo diferente do esperado ou erro de acesso encerra com falha.
set -euo pipefail
balde="gs://$PROJETO-cc-by"
falta=0

parar() { echo "::error::$1" >&2; exit 1; }

# Imprime o campo pedido; vazio só se o Google responder que o arquivo não existe.
campo() {
  local saida
  if saida=$(gcloud storage objects describe "$1" --format="value($2)" 2>&1); then
    echo "$saida"
  elif ! grep -qiE 'not found|404' <<< "$saida" || grep -qiE '403|permission' <<< "$saida"; then
    parar "não foi possível conferir $1"
  fi
}

md5=$(campo "$balde/pacotes/$PACOTE/base.zip" md5_hash)
esperado=$(python3 -c 'import base64, sys; print(base64.b64encode(bytes.fromhex(sys.argv[1])).decode())' "$DATA_MD5")
if [ -z "$md5" ]; then falta=1; elif [ "$md5" != "$esperado" ]; then parar "o pacote guardado difere do original"; fi

for nome in zenodo.json relatorio.json SHA256SUMS; do
  tamanho=$(campo "$balde/evidencias/$PACOTE/$nome" size)
  if [ -z "$tamanho" ]; then
    falta=1
  elif [ "$tamanho" = "0" ]; then
    parar "evidência vazia: $nome"
  elif [ "$nome" = SHA256SUMS ]; then
    hash=$(gcloud storage cat "$balde/evidencias/$PACOTE/$nome" | sha256sum | cut -d' ' -f1)
    [ "$hash" = "$MANIFESTO_SHA256" ] || parar "a lista de hashes guardada difere da esperada"
  fi
done
if [ "$falta" = 0 ]; then echo completo; else echo incompleto; fi
