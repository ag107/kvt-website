#!/bin/sh
# Показать дерево репозитория (только чтение) с размерами файлов.
#
# Использование:
#   sh scripts/gh-tree.sh                  # ветка main, репозиторий по умолчанию
#   sh scripts/gh-tree.sh kvt-assets       # другой репозиторий того же владельца
#   sh scripts/gh-tree.sh kvt-website dev  # другая ветка
#
# Печатает: размер (байт) и путь каждого файла + итог.
# Токен — из .env.local (GITHUB_TOKEN), в вывод не попадает.

set -eu

REPO_NAME="${1:-kvt-website}"
BRANCH="${2:-main}"
OWNER="ag107"
OWNER_REPO="${OWNER}/${REPO_NAME}"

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

API_URL="https://api.github.com/repos/${OWNER_REPO}/git/trees/${BRANCH}?recursive=1"

HTTP=$(curl -s -o /tmp/kvt-gh-tree.json -w '%{http_code}' \
  -H "Authorization: Bearer ${GITHUB_TOKEN}" \
  -H "Accept: application/vnd.github+json" \
  -H "X-GitHub-Api-Version: 2022-11-28" \
  "$API_URL") || HTTP="000"

if [ "$HTTP" != "200" ]; then
  echo "ОШИБКА ${HTTP}: не удалось прочитать ${OWNER_REPO}@${BRANCH}" >&2
  head -c 400 /tmp/kvt-gh-tree.json >&2
  echo >&2
  rm -f /tmp/kvt-gh-tree.json
  exit 1
fi

# Пары "размер путь" по каждому блобу, по убыванию размера.
python3 - /tmp/kvt-gh-tree.json <<'PY'
import json, sys
data = json.load(open(sys.argv[1]))
items = [(t.get("size", 0), t["path"]) for t in data.get("tree", []) if t.get("type") == "blob"]
items.sort(reverse=True)
total = 0
for size, path in items:
    total += size
    print(f"{size:>10}  {path}")
print(f"{'-'*10}")
print(f"{total:>10}  ИТОГО файлов: {len(items)}")
if data.get("truncated"):
    print("ВНИМАНИЕ: GitHub вернул усечённое дерево (>100k файлов)")
PY

rm -f /tmp/kvt-gh-tree.json
