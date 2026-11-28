#!/bin/sh
# Отправляет текстовые артефакты проекта в репозиторий ag107/kvt-website —
# единственный канал обмена. Состав — scripts/repo-manifest.txt; изменённые
# файлы находятся сравнением с текущей версией в ветке main (без git).
#
# Использование:
#   sh scripts/gh-sync.sh --dry-run   # только показать, что уйдёт
#   sh scripts/gh-sync.sh             # отправить
#
# Что НЕ уходит:
#   - TASK.md, ARCHITECT.md, site_v2/sonnet/build/ — их пишет архитектор,
#     исполнитель забирает через gh-pull.sh и не перезаписывает;
#   - картинки, сканы, скриншоты, архивы — для Tilda только через gh-upload.sh
#     (без GH_PATH они попадают в media/<имя>).
#
# Токен — из .env.local (GITHUB_TOKEN), в вывод не попадает.

set -eu

OWNER_REPO="ag107/kvt-website"
BRANCH="main"
API_BASE="https://api.github.com/repos/${OWNER_REPO}/contents"
# Файлы архитектора: исполнитель их только забирает (gh-pull.sh), не отправляет.
ARCH_OWNED="TASK.md ARCHITECT.md site_v2/sonnet/build/"

DRY=0
case "${1:-}" in
  --dry-run) DRY=1 ;;
  "") ;;
  *) echo "Использование: sh scripts/gh-sync.sh [--dry-run]" >&2; exit 2 ;;
esac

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

. ./scripts/lib-manifest.sh

urlencode() {
  if command -v python3 >/dev/null 2>&1; then
    python3 -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1]))' "$1"
  else
    printf '%s' "$1" | sed 's/ /%20/g'
  fi
}

FILES=$(mktemp)
REMOTE=$(mktemp)
trap 'rm -f "$FILES" "$REMOTE"' EXIT

echo "== Выборка по манифесту"
manifest_files > "$FILES"
printf 'Файлов: %s, %s КБ\n' "$MANIFEST_COUNT" "$(( (MANIFEST_BYTES + 1023) / 1024 ))"

NEW=0
SAME=0
TOTAL=0
FAILED=0

while IFS= read -r REL_PATH; do
  SKIP=0
  for A in $ARCH_OWNED; do
    case "$REL_PATH" in
      "$A"|"$A"*) SKIP=1 ;;
    esac
  done
  if [ "$SKIP" = 1 ]; then
    echo "=  ${REL_PATH} — не трогаю (пишет архитектор; забрать: sh scripts/gh-pull.sh ${REL_PATH})"
    continue
  fi

  REL=$(urlencode "$REL_PATH")
  SZ=$(wc -c < "$REL_PATH" | tr -d ' ')

  HTTP=$(curl -s -o "$REMOTE" -w '%{http_code}' \
    -H "Authorization: Bearer ${GITHUB_TOKEN}" \
    -H "Accept: application/vnd.github.raw" \
    -H "X-GitHub-Api-Version: 2022-11-28" \
    "${API_BASE}/${REL}?ref=${BRANCH}") || HTTP="000"

  if [ "$HTTP" = "200" ] && cmp -s "$REMOTE" "$REL_PATH"; then
    SAME=$((SAME + 1))
    continue
  fi

  if [ "$HTTP" = "000" ] || { [ "$HTTP" != "200" ] && [ "$HTTP" != "404" ]; }; then
    echo "ВНИМАНИЕ ${HTTP}: не смогла сравнить ${REL_PATH}, отправляю как новую" >&2
  fi

  if [ "$DRY" = 1 ]; then
    printf '+  %s (%s б)\n' "$REL_PATH" "$SZ"
    NEW=$((NEW + 1))
    TOTAL=$((TOTAL + SZ))
    continue
  fi

  if GH_QUIET=1 sh scripts/gh-upload.sh "$REL_PATH"; then
    printf '+  %s (%s б)\n' "$REL_PATH" "$SZ"
    NEW=$((NEW + 1))
    TOTAL=$((TOTAL + SZ))
  else
    printf '!  %s — ОШИБКА отправки\n' "$REL_PATH" >&2
    FAILED=$((FAILED + 1))
  fi
done < "$FILES"

echo "== Итог: отправлено ${NEW} (${TOTAL} б), без изменений ${SAME}, ошибок ${FAILED}"
if [ "$DRY" = 1 ]; then
  echo "   Это был --dry-run: в GitHub ничего не записано."
fi

if [ "$FAILED" -gt 0 ]; then
  exit 1
fi
