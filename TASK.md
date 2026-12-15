# TASK

| Поле | Значение |
|---|---|
| ID | `KV-2026-12-15-03` |
| Статус | **к выполнению** |
| Обновлено | `2026-12-15` |
| Профиль Zed | **KV · Статистика** |
| Темы | — |
| Забрать | `TASK.md` |

`KV-2026-12-15-02` — **принято** (снимок сайта). **Новый чат.** Только чтение Метрики: ничего не настраивать. Результат — сырые таблицы, разбирает архитектор. Не анализируй и не пересказывай цифры.

## Что выгрузить

1. `yd_metrika_counters_get` — найти счётчик сайта kv-techno.ru. `yd_metrika_goals_get` — список целей (id, название).
2. Отчёты через `yd_metrika_report`, период `date1=2026-09-15`, `date2=2026-12-15`, если не сказано иначе. Во всех — фильтр по визитам со входом на цены: `filters=ym:s:startURL=@'/prices'`. Метрики везде: `ym:s:visits,ym:s:bounceRate,ym:s:pageDepth,ym:s:avgVisitDurationSeconds`.

| Файл | dimensions | Дополнительно |
|---|---|---|
| `prices_sources.csv` | `ym:s:lastTrafficSource` | — |
| `prices_phrases.csv` | `ym:s:lastSearchPhrase` | `limit=300`, `sort=-ym:s:visits` |
| `prices_devices.csv` | `ym:s:deviceCategory` | — |
| `prices_exit.csv` | `ym:s:endURL` | `limit=30`, `sort=-ym:s:visits` |
| `prices_weeks.csv` | `ym:s:startOfWeek` | — |
| `prices_goals.csv` | — | метрики: `ym:s:visits` + `ym:s:goal<ID>reaches` по каждой цели из п. 1 |
| `compare_goals.csv` | `ym:s:startURL` | как `prices_goals`, но фильтр `ym:s:startURL=@'/prices' OR ym:s:startURL=@'posle-dtp' OR ym:s:startURL=='https://kv-techno.ru/'`, `limit=10` |

Если отчёт отказал из-за имени поля — один раз попробовать ближайшее (`ym:s:searchPhrase` вместо `ym:s:lastSearchPhrase` и т. п.), не вышло — строка «не выгружено: <ошибка>» в отчёт.

3. Каждую таблицу — CSV (`;`), первая строка — заголовки, без итоговых строк, в `site_v2/sonnet/data/metrika/`. Файлы маленькие — уходят обычным `gh-sync.sh`.

## Отчёт — до 10 строк

Счётчик (id), число целей, по каждому файлу — строк выгружено или ошибка.

Конец задачи — по `CLAUDE.md`.
