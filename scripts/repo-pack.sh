#!/bin/sh
# Собирает «пакет для архитектора» — плоскую копию текстовых артефактов
# проекта в папку _repo_pack/ с сохранением путей.
#
# Зачем: локальная папка проекта ~28 МБ (скриншоты, сканы, архивы), а
# архитектору в браузере нужны только правила, листы, CSS и отчёты (~0,5 МБ).
# Папку _repo_pack можно подключить/загрузить целиком вместо проекта.
#
# Использование:
#   sh scripts/repo-pack.sh            # собрать _repo_pack/ и показать состав
#   sh scripts/repo-pack.sh --quiet    # только итог (для gh-sync.sh)
#   sh scripts/repo-pack.sh --zip      # ещё и _repo_pack.zip (одним файлом)
#
# Список файлов — scripts/repo-manifest.txt. Лимиты: 1 МБ на файл, 2 МБ всего.

set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

OUT="_repo_pack"
MANIFEST="scripts/repo-manifest.txt"
MAX_FILE_BYTES=1048576
MAX_TOTAL_BYTES=2097152

QUIET=0
ZIP=0
for ARG in "$@"; do
  case "$ARG" in
    --quiet) QUIET=1 ;;
    --zip) ZIP=1 ;;
    *) echo "Использование: sh scripts/repo-pack.sh [--quiet] [--zip]" >&2; exit 2 ;;
  esac
done

if [ ! -f "$MANIFEST" ]; then
  echo "ОШИБКА: нет $MANIFEST" >&2
  exit 1
fi

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

INC="$TMP/include"
EXCL="$TMP/exclude"
ALL="$TMP/all"
FILES="$TMP/files"

# 1. Исключения (строки с «!»), без хвостового слэша.
sed -n 's/^!//p' "$MANIFEST" | sed 's:/*$::' > "$EXCL"

# 2. Включения: комментарии и пустые строки отбрасываем.
sed -e 's/#.*//' -e 's/[[:space:]]*$//' -e '/^!/d' -e '/^$/d' "$MANIFEST" > "$INC"

: > "$ALL"
while IFS= read -r p; do
  if [ -d "$p" ]; then
    find "$p" -type f -print >> "$ALL"
  elif [ -f "$p" ]; then
    printf '%s\n' "$p" >> "$ALL"
  else
    echo "ОШИБКА: в манифесте путь не найден: $p" >&2
    exit 1
  fi
done < "$INC"

sort -u "$ALL" > "$TMP/sorted"

# 3. Фильтр: только текст, без исключённых папок, с контролем размера.
: > "$FILES"
TOTAL=0
N=0
while IFS= read -r f; do
  case "$f" in
    *.md|*.html|*.css|*.csv|*.txt|*.json|*.js|*.sh|*.py) ;;
    *) continue ;;
  esac

  SKIP=0
  while IFS= read -r ex; do
    case "$f" in
      "$ex"/*) SKIP=1 ;;
    esac
  done < "$EXCL"
  if [ "$SKIP" = 1 ]; then
    continue
  fi

  SZ=$(wc -c < "$f" | tr -d ' ')
  if [ "$SZ" -gt "$MAX_FILE_BYTES" ]; then
    echo "ОШИБКА: $f — $SZ б, больше лимита $MAX_FILE_BYTES б." >&2
    echo "        Похоже, в манифест попал бинарь. Поправь $MANIFEST." >&2
    exit 1
  fi

  TOTAL=$((TOTAL + SZ))
  N=$((N + 1))
  printf '%s\n' "$f" >> "$FILES"
done < "$TMP/sorted"

if [ "$TOTAL" -gt "$MAX_TOTAL_BYTES" ]; then
  echo "ОШИБКА: пакет $TOTAL б, больше лимита $MAX_TOTAL_BYTES б." >&2
  echo "        Проверь $MANIFEST." >&2
  exit 1
fi

# 4. Сборка.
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
