#!/bin/sh
# Сборка CSS v2 для Tilda: site_v2/sonnet/kv.css → site_v2/sonnet/_work/kv.min.css
#
# Убирает комментарии /* … */ и лишние пробелы, печатает размер результата.
# Порядок правки CSS (решение 41): kv.css → этот скрипт → head сайта.
#
#   sh scripts/build-css.sh

set -e

ROOT=$(cd "$(dirname "$0")/.." && pwd)
SRC="$ROOT/site_v2/sonnet/kv.css"
OUT="$ROOT/site_v2/sonnet/_work/kv.min.css"

if [ ! -f "$SRC" ]; then
  echo "ОШИБКА: нет $SRC" >&2
  exit 1
fi

mkdir -p "$(dirname "$OUT")"

# 1. Комментарии /* … */, в том числе многострочные.
# 2. Строки → пробел, пробелы схлопнуть.
# 3. Убрать пробелы рядом с { } ; , : >
#    Пробелы вокруг + - * / не трогаем: иначе ломается calc().
awk '
BEGIN { inc = 0 }
{
  line = $0
  out = ""
  i = 1
  while (i <= length(line)) {
    two = substr(line, i, 2)
    if (inc) {
      if (two == "*/") { inc = 0; i += 2 } else { i++ }
    } else {
      if (two == "/*") { inc = 1; i += 2; out = out " " }
      else { out = out substr(line, i, 1); i++ }
    }
  }
  print out
}
' "$SRC" \
  | tr '\n' ' ' \
  | sed -e 's/[[:space:]]\{1,\}/ /g' \
        -e 's/ *{ */{/g' \
        -e 's/ *} */}/g' \
        -e 's/ *; */;/g' \
        -e 's/ *, */,/g' \
        -e 's/ *: */:/g' \
        -e 's/ *> */>/g' \
        -e 's/^ *//' \
  | awk '{ gsub(/\}/, "}\n"); printf "%s", $0 } END { printf "\n" }' > "$OUT"

SIZE=$(wc -c < "$OUT" | tr -d ' ')
SRC_SIZE=$(wc -c < "$SRC" | tr -d ' ')
printf 'kv.min.css: %s б (исходник kv.css: %s б)\n' "$SIZE" "$SRC_SIZE"
