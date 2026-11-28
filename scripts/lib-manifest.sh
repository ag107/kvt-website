#!/bin/sh
# Общая выборка текстовых файлов проекта по scripts/repo-manifest.txt.
# Используется scripts/gh-sync.sh и scripts/repo-pack.sh.
#
# manifest_files печатает пути по одному в строке и выставляет:
#   MANIFEST_COUNT — сколько файлов
#   MANIFEST_BYTES — их суммарный размер
# При нарушении лимитов печатает ошибку в stderr и завершает скрипт.

manifest_files() {
  _m="scripts/repo-manifest.txt"
  _max_file=1048576
  _max_total=2097152

  if [ ! -f "$_m" ]; then
    echo "ОШИБКА: нет $_m" >&2
    exit 1
  fi

  _tmp=$(mktemp -d)

  sed -n 's/^!//p' "$_m" | sed 's:/*$::' > "$_tmp/excl"
  sed -e 's/#.*//' -e 's/[[:space:]]*$//' -e '/^!/d' -e '/^$/d' "$_m" > "$_tmp/inc"

  : > "$_tmp/all"
  while IFS= read -r _p; do
    if [ -d "$_p" ]; then
      find "$_p" -type f -print >> "$_tmp/all"
    elif [ -f "$_p" ]; then
      printf '%s\n' "$_p" >> "$_tmp/all"
    else
      echo "ОШИБКА: в манифесте путь не найден: $_p" >&2
      exit 1
    fi
  done < "$_tmp/inc"

  sort -u "$_tmp/all" > "$_tmp/sorted"

  MANIFEST_COUNT=0
  MANIFEST_BYTES=0
  while IFS= read -r _f; do
    case "$_f" in
      *.md|*.html|*.css|*.csv|*.txt|*.json|*.js|*.sh|*.py) ;;
      *) continue ;;
    esac

    _skip=0
    while IFS= read -r _ex; do
      case "$_f" in
        "$_ex"/*) _skip=1 ;;
      esac
    done < "$_tmp/excl"
    if [ "$_skip" = 1 ]; then
      continue
    fi

    _sz=$(wc -c < "$_f" | tr -d ' ')
    if [ "$_sz" -gt "$_max_file" ]; then
      echo "ОШИБКА: $_f — $_sz б, больше лимита $_max_file б." >&2
      echo "        Похоже, в манифест попал бинарь. Поправь $_m." >&2
      exit 1
    fi

    MANIFEST_BYTES=$((MANIFEST_BYTES + _sz))
    MANIFEST_COUNT=$((MANIFEST_COUNT + 1))
    printf '%s\n' "$_f"
  done < "$_tmp/sorted"

  rm -rf "$_tmp"

  if [ "$MANIFEST_BYTES" -gt "$_max_total" ]; then
    echo "ОШИБКА: выборка $MANIFEST_BYTES б, больше лимита $_max_total б." >&2
    echo "        Проверь $_m." >&2
    exit 1
  fi
}
