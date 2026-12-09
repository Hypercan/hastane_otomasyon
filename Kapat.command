#!/bin/zsh
set -e
cd -- "$(dirname -- "$0")"
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
if ! docker info >/dev/null 2>&1; then
  echo "Docker zaten kapalı. Veriler korunuyor."
  exit 0
fi
docker compose -p mhrs-modul4 -f compose.yaml -f compose.n8n.yaml stop
if docker container inspect n8n >/dev/null 2>&1; then
  docker stop n8n >/dev/null
fi
echo "API, sohbet ekranı ve n8n durduruldu. Veriler ve credential kayıtları korundu."
