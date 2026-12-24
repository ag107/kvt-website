# Тема: инструменты Tilda MCP и профили Zed

Профиль указан в шапке задания. Другие инструменты в профиле не включены — не ищи их.

| Профиль | Для чего | Инструменты Tilda |
|---|---|---|
| Правка | существующие блоки | `get_pages`, `get_page_settings`, `get_page_records`, `edit_record`, `update_record`, `get_record_html`, `toggle_page_block_visibility`, `publish_page`, `upload_image` |
| Сборка | новые блоки | Правка + `add_record`, `duplicate_record`, `move_selected_records`, `reorder_page_blocks`, `tpls_categories`, `tpls_list`, `update_page_settings`, `add_blank_page`, `duplicate_page`, `add_new_folder`, `rename_folder`, `list_library_blocks`, `add_library_block_to_page`, `add_page_block_to_library`, `sync_library_block_from_page`, `get_library_block_settings`, `update_library_block_settings` |
| Настройки и SEO | проект, мета, код, техфайлы | `get_pages`, `get_page_settings`, `update_page_settings`, `get_project_settings`, `update_project_settings`, `get_head_code`, `update_page_head_code`, `update_project_head_code`, `get_project_css_code`, `get_redirect_301s`, `get_robots_txt`, `get_sitemap_xml`, `get_llms_txt`, `get_statistics_settings`, `get_yandex_webmaster_status`, `publish_page` |
| Статистика | данные посещаемости | `stats_get_site_top_table`, `get_statistics_settings`, Яндекс Метрика `yd_metrika_*` (4) |
| Без Tilda | скрипты по HTML, файлы, отчёты | Tilda выключен; Playwright — снимки |

## Как экономить
- **Читать сайт — скриптом** по опубликованному HTML (`curl` + разбор): в контекст попадает только итог скрипта (5–10 строк), не код страницы. Инструменты Tilda — для записи.
- `edit_record` — с `tab` и `only_field`, только нужные поля. Не перечитывать блок, который уже читал и не менял.
- Однотипные правки — пачкой, минимумом вызовов.
- Проверять только то, что сделал в задаче: свои блоки на своих страницах. Браузер — только если задание просит.
- Заметки по инструменту (select — value, `button_styles` — JSON-строка и т. п.) — `00_ПРАВИЛА.md` §13.

- Удаление (`delete_record`, `delete_selected_records`, `delete_library_block`) — нет в профилях и требует подтверждения Шефа.
- Снимок сайта: `python3 scripts/site-snapshot.py`, отправка — `sh scripts/gh-upload.sh site_v2/sonnet/data/snapshot/part-NN.json` по одному файлу (в sync его нет: лимит 2 МБ).
- Метрика: не через агента. `python3 scripts/metrika-export.py` (токен `METRIKA_TOKEN` и `METRIKA_COUNTER` в `.env.local`) → `site_v2/sonnet/data/metrika/*.csv`. Агент не переписывает таблицы в чат: данные в файлы пишет только скрипт.
- Yandex MCP (Шеф 16.12): сервер `~/mcp/yandex-ads-mcp`, запуск только `run.sh`; токены — `~/mcp/yandex-ads-mcp/.env` (`YD_OAUTH_TOKEN` на все сервисы, не печатать и не копировать в проект). Метрика работает: счётчики `69311524` (kv-techno.ru), `98189971` (Локомотивный проезд). Директ — `API error 58` (заявка на API не одобрена). Изменяющие вызовы — только с `confirm: true`.
- Вебмастер: `python3 scripts/webmaster-export.py [--url /путь]` → `site_v2/sonnet/data/webmaster/` (запросы страницы и все страницы, 2 недели); отправка — `sh scripts/gh-upload.sh <файл>` по одному (в sync нет: большие). Токен с правом Вебмастера — `YD_WEBMASTER_TOKEN` в `~/mcp/yandex-ads-mcp/.env`.
- `get_page_records` с `include_html=true` показывает скрытые блоки: `off="y"` в HTML записи (проверено 16.12, /prices). Без `include_html` признака нет.
- Кнопка отдельным блоком — `1331`, стиль `ZOTlW`, `size=lg` (каталог, `/menu`). `106` (TX01) — только текст, кнопки в нём нет.
- Модель `deepseek-v4.1-flash` в Zed ломает вызовы инструментов (теги `DSML` в тексте, бесконечный хвост) — для заданий с Tilda не использовать (16.12).
- **Tilda без модели (16.12):** `python3 scripts/tilda-mcp.py run ops/<пачка>.json` — прямые вызовы `https://tilda.ru/api/mcp/` (curl, JSON-RPC; токен `TILDA_MCP_TOKEN` в `.env.local`; после `initialize` нужен заголовок `MCP-Protocol-Version`). Пачки пишет архитектор, запускает Шеф. Схемы — `data/tilda/tools.json` (147 инструментов без магазина/курсов). Ответы — `data/tilda/` (не в синке, только `gh-upload`). Механические правки — так, модель-исполнитель — только где нужно суждение.
- Таблица цен `792` имеет свою кнопку: `bbuttontitle`, `bbuttonlink` (content), `bbutton_styles` (settings). Кнопка «Рассчитать стоимость» → `#chat` стоит в 9 оригиналах (Шеф 16.12), стиль `GzesUkBVR` md.
- `reorder_page_blocks` в списке инструментов нет; перенос — `move_selected_records` (после `recordid`).
- `tilda-mcp.py` операция `patch`: читает вкладку блока, проверяет, что поле есть / подстрока встречается ровно 1 раз, и только тогда пишет. Для правок существующих текстов — только так (16.12). `as` + `$имя` — recordid нового блока внутри пачки.
- Мигание открытого меню на телефоне (16.12): причина — конфликт настроек меню в UI и правок через MCP; Шеф починил в UI. `ops/screen-fouc.json` не нужен (не запускать). Если запускался `menu-fouc` — в custom.css лишняя безвредная строка с меткой `kv-menu-fouc`.
- **17.12, ошибка:** `redirects_add` принял чужой пустой список за список редиректов и записал поверх — 13 старых 301 стёрлись; восстановлены из `data/tilda/redirects_before.json` (сейчас 21). Исправлено: пустой список не принимается; `update_project_redirects_301` заменяет весь список — только после чтения и с копией.
- **Alias через API (проверено 17.12):** `add_record` tplid `121` (afterid) → `update_record` content `fields: {"aliasrecord": "<оригинал>"}` → `edit_record` показывает `aliasrecord` и `aliasparentpageid`. В пачке: `find_alias` (найти Alias на оригинал на странице) + `as`/`$имя`.
- `title_tag` в настройках блока = тег **заголовка блока** (группа «Block header»), для заголовков разделов — `h2` (Шеф 17.12: проверять H2 на заголовках разделов).
- **Копия блока на другую страницу (24.12):** операция `copy_block` (src_pageid/src_recordid → pageid, `beforeid`; `replace`, `bump`, `must`). Прерванный запуск продолжать с `resume: <recordid>`, иначе она остановится: блок уже есть.
- **Пустые настройки образца Tilda в `record` не отдаёт (24.12):** без явной пустой строки новый блок берёт умолчание (`531`: `prefix` 1 — сдвиг на колонку). `copy_block` теперь передаёт пустые сам; на Tilda это ещё не проверено.
- **Списки (`list`) приходят строкой JSON с `\uXXXX` внутри (24.12):** перед поиском русского текста раскрывать `json.loads`.
- **Тень карточек — настройка `shadow`** (3532, 650, 248, 3281), наше значение `0px 12px 32px rgba(20,33,61,0.1)`; в `531` поля нет. Значения вида искать в настройках своих блоков, а не в коде Tilda (Шеф 24.12).
- Другие операции (23–24.12): `showcase` — витрина из категорий библиотеки; `team_text` — тексты людей по имени; `hide_blocks` — скрыть по recordid или оригиналу Alias.
- **Alias — ограничения Tilda (справка, проверено 24.12):** на одной странице не больше одного Alias на один оригинал — работает только первый; Alias не ставить на страницу, где лежит оригинал. Повторяющийся блок на странице (кнопка, разделитель) — свои блоки, одинаковые настройки — операцией `add_like`. Ошибка 24.12: 7 Alias разделителя 7238679001 на /prices — заменить своими блоками.
