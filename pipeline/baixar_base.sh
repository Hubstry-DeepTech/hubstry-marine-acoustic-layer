#!/usr/bin/env bash
# Baixa a base BioDCASE 2026 e o registro do Zenodo, com retomada, e confere MD5 e SHA-256.
# Uso: baixar_base.sh DIRETORIO
set -euo pipefail
umask 077
destino="$1"
registro="https://zenodo.org/api/records/18832958"
url="https://zenodo.org/records/18832958/files/2026_BioDCASE_development_set.zip?download=1"
md5="1105fa1f707fe9f270ccc3ad05ddb7d0"
sha256="8d12a38d18488c4611605a6434307445d4f0123e4d3e87676dad8a05378fd57d"

parar() { echo "::error::$1"; exit 1; }

baixar() {
  local origem="$1" arquivo="$2" tentativa rc http
  for tentativa in 1 2 3 4 5 6 7 8; do
    rc=0
    http=$(curl --silent --fail --location --proto '=https' --proto-redir '=https' --max-redirs 5 \
      --connect-timeout 30 --max-time 1200 --speed-limit 50000 --speed-time 60 \
      --max-filesize 7000000000 --continue-at - --output "$arquivo" --write-out '%{http_code}' "$origem" \
      2>/dev/null) || rc=$?
    echo "Tentativa $tentativa: HTTP ${http:-000}, curl $rc"
    if [ "$rc" -eq 0 ]; then return 0; fi
    if [ "$rc" -eq 22 ] && [ "${http:0:1}" = "4" ] && [ "$http" != "429" ]; then return 1; fi
    sleep 20
  done
  return 1
}

rm -rf "$destino"
mkdir "$destino"
livre=$(df --output=avail -B1 "$destino" | tail -1)
[ "$livre" -ge 8000000000 ] || parar "Espaço em disco insuficiente: $livre bytes livres"
baixar "$registro" "$destino/zenodo.json" || parar "Registro do Zenodo indisponível"
baixar "$url" "$destino/base.zip" || parar "Download incompleto"
echo "$md5  $destino/base.zip" | md5sum --check --status || parar "MD5 diferente do publicado"
echo "$sha256  $destino/base.zip" | sha256sum --check --status || parar "SHA-256 diferente do congelado"
echo "Base íntegra"
