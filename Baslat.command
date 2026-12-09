#!/bin/zsh
set -e
cd -- "$(dirname -- "$0")"
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
trap 'echo "Başlatma tamamlanamadı. Yukarıdaki hatayı kontrol edin."; read -r "?Kapatmak için Enter: "' ZERR
if ! docker info >/dev/null 2>&1; then open -a Docker; fi
echo "Docker hazırlanıyor..."
for attempt in {1..60}; do
  if docker info >/dev/null 2>&1; then break; fi
  sleep 1
done
docker info >/dev/null
if ! docker container inspect n8n >/dev/null 2>&1; then
  echo "n8n konteyneri bulunamadı. Önce docs/BASLAT_KAPAT.md içindeki ilk kurulum adımını yapın."
  exit 1
fi
docker start n8n >/dev/null
docker compose -p mhrs-modul4 up -d --build
echo "Randevu asistanı açılıyor: http://localhost:8501"
if [[ "${MHRS_NO_BROWSER:-0}" != "1" ]]; then
  if [[ -d "/Applications/Helium.app" ]]; then
    open -a Helium "http://localhost:8501"
  else
    open "http://localhost:8501"
  fi
fi
