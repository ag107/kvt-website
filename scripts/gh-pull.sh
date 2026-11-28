#!/bin/sh
# Забирает файл из репозитория ag107/kvt-website (ветка main) в локальную папку
# проекта — без git и gh.
#
# Использование:
#   sh scripts/gh-pull.sh                                   # TASK.md
#   sh scripts/gh-pull.sh REPORT.md
#   sh scripts/gh-pull.sh site_v2/sonnet/00_ПРАВИЛА.md
#
# Если локальная версия отличается, прежняя сохраняется в
# site_v2/sonnet/_work/archive/<имя>.<ГГГГ-ММ-ДД_ЧЧММ>.bak — история без git.
#
# Токен — из .env.local (GITHUB_TOKEN), в вывод не попадает.

set -eu

OWNER_REPO="ag107/kvt-website"
BRANCH="main"
API_BASE="https://api.github.com/repos/${OWNER_REPO}/contents"

TARGET="${1:-TASK.md}"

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

urlencode() {
  if command -v python3 >/dev/null 2>&1; then
    python3 -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1]))' "$1"
  else
    printf '%s' "$1" | sed 's/ /%20/g'
  fi
}

REL=$(urlencode "$TARGET")
TMP=$(mktemp)
trap 'rm -f "$TMP"' EXIT

HTTP=$(curl -s -o "$TMP" -w '%{http_code}' \
  -H "Authorization: Bearer ${GITHUB_TOKEN}" \
  -H "Accept: application/vnd.github.raw" \
  -H "X-GitHub-Api-Version: 2022-11-28" \
  "${API_BASE}/${REL}?ref=${BRANCH}") || HTTP="000"

case "$HTTP" in
  200) ;;
  404)
    echo "ОШИБКА: ${TARGET} в ${OWNER_REPO}@${BRANCH} нет." >&2
    if [ "$TARGET" = "TASK.md" ]; then
      echo "        Архитектор ещё не создал задание — выполнять нечего." >&2
    fi
    exit 1
    ;;
  *)
    echo "ОШИБКА ${HTTP}: не удалось прочитать ${TARGET} из ${OWNER_REPO}@${BRANCH}" >&2
    head -c 400 "$TMP" >&2
    echo >&2
    exit 1
    ;;
esac

SZ=$(wc -c < "$TMP" | tr -d ' ')

if [ -f "$TARGET" ] && cmp -s "$TMP" "$TARGET"; then
  echo "Без изменений: ${TARGET} (${SZ} б)"
  exit 0
fi

if [ -f "$TARGET" ]; then
  BACKUP_DIR="site_v2/sonnet/_work/archive"
  mkdir -p "$BACKUP_DIR"
  BASE=$(basename "$TARGET")
  STAMP=$(date +%Y-%m-%d_%H%M)
  cp -p "$TARGET" "${BACKUP_DIR}/${BASE}.${STAMP}.bak"
  echo "Прежняя версия: ${BACKUP_DIR}/${BASE}.${STAMP}.bak"
fi

mkdir -p "$(dirname "$TARGET")"
cp "$TMP" "$TARGET"
echo "Обновлено: ${TARGET} (${SZ} б)"
