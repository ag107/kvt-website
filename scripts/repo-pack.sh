#!/bin/sh
# РЕЗЕРВНЫЙ инструмент. В рабочем цикле НЕ используется: обмен идёт только
# через репозиторий ag107/kvt-website. Оставлен на случай, если понадобится
# отдать текстовую копию проекта одним архивом.
#
# Собирает _repo_pack/ — копию текстовых артефактов с сохранением путей.
#
# Использование:
#   sh scripts/repo-pack.sh            # собрать и показать состав
#   sh scripts/repo-pack.sh --quiet    # только итог
#   sh scripts/repo-pack.sh --zip      # ещё и _repo_pack.zip
#
# Список и лимиты — scripts/repo-manifest.txt (проверяет scripts/lib-manifest.sh).

set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

. ./scripts/lib-manifest.sh

OUT="_repo_pack"
QUIET=0
ZIP=0
for ARG in "$@"; do
  case "$ARG" in
    --quiet) QUIET=1 ;;
    --zip) ZIP=1 ;;
    *) echo "Использование: sh scripts/repo-pack.sh [--quiet] [--zip]" >&2; exit 2 ;;
  esac
done

FILES=$(mktemp)
trap 'rm -f "$FILES"' EXIT

manifest_files > "$FILES"
TOTAL=$MANIFEST_BYTES
N=$MANIFEST_COUNT

if [ "$OUT" != "_repo_pack" ]; then
  echo "ОШИБКА: неожиданное имя папки вывода" >&2
  exit 1
fi
rm -rf "$OUT"
while IFS= read -r f; do
  mkdir -p "$OUT/$(dirname "$f")"
  cp -p "$f" "$OUT/$f"
done < "$FILES"

KB=$(( (TOTAL + 1023) / 1024 ))
printf 'Пакет: %s/ — файлов %s, %s КБ\n' "$OUT" "$N" "$KB"

if [ "$ZIP" = 1 ]; then
  rm -f "${OUT}.zip"
  zip -qr "${OUT}.zip" "$OUT"
  ZKB=$(du -k "${OUT}.zip" | awk '{print $1}')
  printf 'Архив: %s.zip — %s КБ\n' "$OUT" "$ZKB"
fi

if [ "$QUIET" = 0 ]; then
  while IFS= read -r f; do
    SZ=$(wc -c < "$f" | tr -d ' ')
    printf '%8s  %s\n' "$SZ" "$f"
  done < "$FILES" | sort -rn
fi
