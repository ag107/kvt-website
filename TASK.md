# TASK

| Поле | Значение |
|---|---|
| ID | `KV-2026-12-15-02` |
| Статус | **к выполнению** — заменено 15.12, 23:20 |
| Обновлено | `2026-12-15` |
| Профиль Zed | **KV · Без Tilda** |
| Темы | — |
| Забрать | `TASK.md`, `scripts/site-snapshot.py` |

`KV-2026-12-15-01` — принято частично; карту дорабатывает архитектор сам по снимку сайта. **Скрипт `blocks_map.py` не править.**

Задача `KV-2026-12-15-01` закрыта — **не возвращайся к ней**.

**Новый чат. Задача на 5 команд — не разбирай код, не открывай результат, только запусти.**

1. Забрать по одному: `sh scripts/gh-pull.sh CLAUDE.md`, `sh scripts/gh-pull.sh CONNECT.md`, `sh scripts/gh-pull.sh scripts/repo-manifest.txt`, `sh scripts/gh-pull.sh scripts/site-snapshot.py`. Твой локальный `CLAUDE.md` был старым и при sync затёр новый — теперь `CLAUDE.md` и `CONNECT.md` из sync убраны.
2. `python3 scripts/site-snapshot.py` — печатает 4 строки итога.
3. Если упал с ошибкой — один раз пришли текст ошибки в отчёт и остановись. Не исправляй сам.
4. `REPORT.md` — 4 строки итога скрипта, больше ничего.
5. Конец задачи по `CLAUDE.md` (active, строка в progress, `gh-sync.sh --dry-run`, `gh-sync.sh`). Проверь в выводе dry-run, что `site_v2/sonnet/data/snapshot/part-*.json` уходят.
