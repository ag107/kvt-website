# TASK

| Поле | Значение |
|---|---|
| ID | `KV-2026-11-28-02` |
| Статус | **готово к исполнению** |
| Обновлено | `2026-11-28 23:30` |
| Страница | — (правка описаний, страниц не касается) |
| Лист | — |

## Цель

В описаниях адрес сайта — рабочий `kv-techno.tilda.ws` вместо `kv-techno.ru` (решение Шефа 28.11: «так надежнее, домен может поменяться»). Почта `start@kv-techno.ru` — это текст на сайте, её не меняем.

## Контекст

Архитектор уже заменил адрес в `main` в шести файлах: `ARCHITECT.md`, `CLAUDE.md`, `site_v2/sonnet/00_ИНСТРУМЕНТЫ.md`, `site_v2/sonnet/00_КАТАЛОГ.md`, `site_v2/sonnet/_work/handoff.md`, `site_v2/sonnet/tilda/БАЗА_БЛОКОВ_TILDA.md`. Отчёты `toolcheck_report.md` и `toolcheck2_report.md` — история, их не трогали.

## Что сделать

1. **До любого `gh-sync.sh`** забери эти файлы, иначе локальные копии вернут старый адрес:
   ```sh
   sh scripts/gh-pull.sh CLAUDE.md
   sh scripts/gh-pull.sh ARCHITECT.md
   sh scripts/gh-pull.sh site_v2/sonnet/00_ИНСТРУМЕНТЫ.md
   sh scripts/gh-pull.sh site_v2/sonnet/00_КАТАЛОГ.md
   sh scripts/gh-pull.sh site_v2/sonnet/_work/handoff.md
   sh scripts/gh-pull.sh site_v2/sonnet/tilda/БАЗА_БЛОКОВ_TILDA.md
   ```
2. Открой две ссылки из `БАЗА_БЛОКОВ_TILDA.md` на новом адресе (например `https://kv-techno.tilda.ws/menu` и `https://kv-techno.tilda.ws/page418694209.html`) — проверь, что отдают 200.
3. Дальше в отчётах и handoff пиши ссылки на страницы через `https://kv-techno.tilda.ws/…`.
4. `sh scripts/gh-sync.sh --dry-run` → `sh scripts/gh-sync.sh`.

## Критерии приёмки

- [ ] После sync в `main` во всех шести файлах нет `https://kv-techno.ru` (почта не считается).
- [ ] Обе ссылки из шага 2 отдают 200 — код ответа в отчёте.

## Не трогать

- почту `start@kv-techno.ru` и любые тексты, которые стоят на сайте;
- Tilda: ничего не правишь.

## Вопросы

Если адрес `kv-techno.tilda.ws` не открывает страницы — остановись и напиши в `REPORT.md`, раздел «Вопросы».
