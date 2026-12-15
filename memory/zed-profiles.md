# Профили Zed для исполнителя (15.12)

Зачем: сервер Tilda отдаёт больше 300 инструментов (~130 тыс. токенов описаний в каждый запрос). Профиль включает только нужные — порядка 10–25.

## Как поставить

**Через окно (проще):** палитра команд → `agent: manage profiles` → «Create profile» → имя из таблицы → «Configure MCP tools» → у сервера Tilda отметить только инструменты из таблицы; встроенные — чтение, правка файлов, поиск, терминал. Повторить для каждого профиля.

**Через settings.json:** вставить блок ниже в `settings.json` Zed (внутрь `"agent"`, если он уже есть). Заменить `TILDA` на имя сервера Tilda, как оно написано в Settings → AI → MCP Servers. В профиле «Статистика» заменить `STATS_TOOLS` на инструменты `stats_*`, которые нужны (или включить их галочками в окне).

| Профиль | Когда | Инструменты Tilda |
|---|---|---|
| KV · Правка | правка существующих блоков (большинство задач) | get_pages, get_page_settings, get_page_records, edit_record, update_record, get_record_html, toggle_page_block_visibility, publish_page, upload_image |
| KV · Сборка | новые блоки, страницы, библиотека (+ Playwright: открыть, ширина, снимок, `evaluate`) | Правка + add_record, duplicate_record, move_selected_records, reorder_page_blocks, tpls_categories, tpls_list, update_page_settings, add_blank_page, duplicate_page, add_new_folder, rename_folder, list_library_blocks, add_library_block_to_page, add_page_block_to_library, sync_library_block_from_page, get_library_block_settings, update_library_block_settings |
| KV · Настройки и SEO | мета, код, CSS, редиректы, техфайлы | get_pages, get_page_settings, update_page_settings, get_project_settings, update_project_settings, get_head_code, update_page_head_code, update_project_head_code, get_project_css_code, get_redirect_301s, get_robots_txt, get_sitemap_xml, get_llms_txt, get_statistics_settings, get_yandex_webmaster_status, publish_page |
| KV · Статистика | данные посещаемости | `stats_get_site_top_table`, `get_statistics_settings` + Яндекс Метрика: `yd_metrika_counters_get`, `yd_metrika_counter_get`, `yd_metrika_goals_get`, `yd_metrika_report` |
| KV · Без Tilda | скрипты по HTML, файлы, отчёты | Tilda выключен; Playwright — только снимки для архитектора |

Не включены нигде: Zero Block, Vibe, импорт сайтов, формы и интеграции, письма, магазин (`store_*`), участники и курсы (`members_*`), ленты (`feeds_*`), `page_preview`, удаление страниц и блоков, `fetch` и веб-поиск Zed (страницы — `curl` в терминале).

Профиль указан в шапке каждого задания.

Готовый блок `"agent"` (с текущими разрешениями Шефа) — `memory/zed-agent-settings.json`. Профиль по умолчанию — «KV · Правка».
