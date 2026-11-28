#!/bin/sh
# Загрузка файла(ов) в GitHub через Contents API — без git и gh.
#
# Использование:
#   sh scripts/gh-upload.sh site_v2/sonnet/_work/scans/doc_oc_tnp.jpg
#   sh scripts/gh-upload.sh путь1 путь2 путь3
#
# Токен берётся из .env.local (GITHUB_TOKEN=ghp_...) и в репозиторий не попадает.
# Печатает прямую raw-ссылку для Tilda MCP (upload_image → image_url).

set -eu

OWNER_REPO="ag107/kvt-website"
BRANCH="main"
API_BASE="https://api.github.com/repos/${OWNER_REPO}/contents"
RAW_BASE="https://raw.githubusercontent.com/${OWNER_REPO}/${BRANCH}"

# Процентное кодирование пути для API и raw-ссылки (пробелы, кириллица).
urlencode() {
  if command -v python3 >/dev/null 2>&1; then
    python3 -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1]))' "$1"
  else
    printf '%s' "$1" | sed 's/ /%20/g'
  fi
}

if [ "$#" -lt 1 ]; then
  echo "Использование: sh scripts/gh-upload.sh <путь-в-репозитории> [...]" >&2
  exit 2
fi

REPO_ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$REPO_ROOT"

if [ ! -f ".env.local" ]; then
  echo "ОШИБКА: нет файла .env.local с GITHUB_TOKEN=..." >&2
  exit 1
fi
. ./.env.local
if [ -z "${GITHUB_TOKEN:-}" ]; then
  echo "ОШИБКА: в .env.local пустой GITHUB_TOKEN" >&2
  exit 1
fi

STATUS=0
for FILE in "$@"; do
  if [ ! -f "$FILE" ]; then
    echo "ОШИБКА: файл не найден: $FILE" >&2
    STATUS=1
    continue
  fi

  # путь в репозитории: по умолчанию совпадает с путём файла на диске,
  # GH_PATH позволяет положить файл в другую точку репозитория.
  # Картинки и PDF без GH_PATH кладём в media/<имя>: эту папку архитектор не читает.
  case "$FILE" in
    *.jpg|*.jpeg|*.png|*.webp|*.gif|*.svg|*.pdf|*.JPG|*.JPEG|*.PNG)
      TARGET="${GH_PATH:-media/$(basename "$FILE")}" ;;
    *)
      TARGET="${GH_PATH:-$FILE}" ;;
  esac
  REL=$(urlencode "$TARGET")
  API_URL="${API_BASE}/${REL}"

  B64=$(base64 -i "$FILE" | tr -d '\n')

  # если файл уже есть в ветке — нужен его sha, чтобы перезаписать
  SHA=""
  HTTP_GET=$(curl -s -o /tmp/kvt-gh-get.json -w '%{http_code}' \
    -H "Authorization: Bearer ${GITHUB_TOKEN}" \
    -H "Accept: application/vnd.github+json" \
    -H "X-GitHub-Api-Version: 2022-11-28" \
    "${API_URL}?ref=${BRANCH}") || HTTP_GET="000"
  if [ "$HTTP_GET" = "200" ]; then
    SHA=$(sed -n 's/.*"sha":[[:space:]]*"\([^"]*\)".*/\1/p' /tmp/kvt-gh-get.json | head -n 1)
  fi

  if [ -n "$SHA" ]; then
    printf '{"message":"Update %s","content":"%s","sha":"%s","branch":"%s"}' \
      "$TARGET" "$B64" "$SHA" "$BRANCH" > /tmp/kvt-gh-put.json
  else
    printf '{"message":"Add %s","content":"%s","branch":"%s"}' \
      "$TARGET" "$B64" "$BRANCH" > /tmp/kvt-gh-put.json
  fi

  HTTP_PUT=$(curl -s -o /tmp/kvt-gh-resp.json -w '%{http_code}' -X PUT \
    -H "Authorization: Bearer ${GITHUB_TOKEN}" \
    -H "Accept: application/vnd.github+json" \
    -H "X-GitHub-Api-Version: 2022-11-28" \
    -H "Content-Type: application/json" \
    --data-binary @/tmp/kvt-gh-put.json \
    "$API_URL") || HTTP_PUT="000"

  if [ "$HTTP_PUT" = "200" ] || [ "$HTTP_PUT" = "201" ]; then
    echo "OK  ${TARGET}"
    if [ -z "${GH_QUIET:-}" ]; then
      echo "    raw: ${RAW_BASE}/${REL}"
    fi
  else
    echo "ОШИБКА ${HTTP_PUT} для ${TARGET}" >&2
    cat /tmp/kvt-gh-resp.json >&2
    echo >&2
    STATUS=1
  fi
done

rm -f /tmp/kvt-gh-get.json /tmp/kvt-gh-put.json /tmp/kvt-gh-resp.json
exit "$STATUS"
