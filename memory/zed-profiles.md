# Профили Zed для исполнителя (15.12)

Зачем: сервер Tilda отдаёт больше 300 инструментов (~130 тыс. токенов описаний в каждый запрос). Профиль включает только нужные — порядка 10–25.

## Как поставить

**Через окно (проще):** палитра команд → `agent: manage profiles` → «Create profile» → имя из таблицы → «Configure MCP tools» → у сервера Tilda отметить только инструменты из таблицы; встроенные — чтение, правка файлов, поиск, терминал. Повторить для каждого профиля.

**Через settings.json:** вставить блок ниже в `settings.json` Zed (внутрь `"agent"`, если он уже есть). Заменить `TILDA` на имя сервера Tilda, как оно написано в Settings → AI → MCP Servers. В профиле «Статистика» заменить `STATS_TOOLS` на инструменты `stats_*`, которые нужны (или включить их галочками в окне).

| Профиль | Когда | Инструменты Tilda |
|---|---|---|
| KV · Правка | правка существующих блоков (большинство задач) | get_pages, get_page_settings, get_page_records, edit_record, update_record, get_record_html, toggle_page_block_visibility, publish_page, upload_image |
| KV · Сборка | новые блоки, страницы, библиотека | Правка + add_record, duplicate_record, move_selected_records, reorder_page_blocks, tpls_categories, tpls_list, update_page_settings, add_blank_page, duplicate_page, add_new_folder, rename_folder, list_library_blocks, add_library_block_to_page, add_page_block_to_library, sync_library_block_from_page, get_library_block_settings, update_library_block_settings |
| KV · Настройки и SEO | мета, код, CSS, редиректы, техфайлы | get_pages, get_page_settings, update_page_settings, get_project_settings, update_project_settings, get_head_code, update_page_head_code, update_project_head_code, get_project_css_code, get_redirect_301s, get_robots_txt, get_sitemap_xml, get_llms_txt, get_statistics_settings, get_yandex_webmaster_status, publish_page |
| KV · Статистика | данные посещаемости | только `stats_*` |
| KV · Без Tilda | скрипты по HTML, файлы, отчёты | сервер Tilda выключен |

Не включены нигде: Zero Block, Vibe, импорт сайтов, формы и интеграции, письма, магазин (`store_*`), участники и курсы (`members_*`), ленты (`feeds_*`), `page_preview`, удаление страниц и блоков, `fetch` и веб-поиск Zed (страницы — `curl` в терминале).

Профиль указан в шапке каждого задания.

```json
{
  "agent": {
    "profiles": {
      "kv-pravka": {
        "name": "KV · Правка",
        "tools": {
          "read_file": true,
          "edit_file": true,
          "grep": true,
          "find_path": true,
          "list_directory": true,
          "create_directory": true,
          "terminal": true,
          "now": true,
          "thinking": true,
          "diagnostics": false,
          "fetch": false,
          "web_search": false,
          "delete_path": false
        },
        "enable_all_context_servers": false,
        "context_servers": {
          "TILDA": {
            "tools": {
              "get_pages": true,
              "get_page_settings": true,
              "get_page_records": true,
              "edit_record": true,
              "update_record": true,
              "get_record_html": true,
              "toggle_page_block_visibility": true,
              "publish_page": true,
              "upload_image": true
            }
          }
        }
      },
      "kv-sborka": {
        "name": "KV · Сборка",
        "tools": {
          "read_file": true,
          "edit_file": true,
          "grep": true,
          "find_path": true,
          "list_directory": true,
          "create_directory": true,
          "terminal": true,
          "now": true,
          "thinking": true,
          "diagnostics": false,
          "fetch": false,
          "web_search": false,
          "delete_path": false
        },
        "enable_all_context_servers": false,
        "context_servers": {
          "TILDA": {
            "tools": {
              "get_pages": true,
              "get_page_settings": true,
              "get_page_records": true,
              "edit_record": true,
              "update_record": true,
              "get_record_html": true,
              "toggle_page_block_visibility": true,
              "publish_page": true,
              "upload_image": true,
              "add_record": true,
              "duplicate_record": true,
              "move_selected_records": true,
              "reorder_page_blocks": true,
              "tpls_categories": true,
              "tpls_list": true,
              "update_page_settings": true,
              "add_blank_page": true,
              "duplicate_page": true,
              "add_new_folder": true,
              "rename_folder": true,
              "list_library_blocks": true,
              "add_library_block_to_page": true,
              "add_page_block_to_library": true,
              "sync_library_block_from_page": true,
              "get_library_block_settings": true,
              "update_library_block_settings": true
            }
          }
        }
      },
      "kv-seo": {
        "name": "KV · Настройки и SEO",
        "tools": {
          "read_file": true,
          "edit_file": true,
          "grep": true,
          "find_path": true,
          "list_directory": true,
          "create_directory": true,
          "terminal": true,
          "now": true,
          "thinking": true,
          "diagnostics": false,
          "fetch": false,
          "web_search": false,
          "delete_path": false
        },
        "enable_all_context_servers": false,
        "context_servers": {
          "TILDA": {
            "tools": {
              "get_pages": true,
              "get_page_settings": true,
              "update_page_settings": true,
              "get_project_settings": true,
              "update_project_settings": true,
              "get_head_code": true,
              "update_page_head_code": true,
              "update_project_head_code": true,
              "get_project_css_code": true,
              "get_redirect_301s": true,
              "get_robots_txt": true,
              "get_sitemap_xml": true,
              "get_llms_txt": true,
              "get_statistics_settings": true,
              "get_yandex_webmaster_status": true,
              "publish_page": true
            }
          }
        }
      },
      "kv-stats": {
        "name": "KV · Статистика",
        "tools": {
          "read_file": true,
          "edit_file": true,
          "grep": true,
          "find_path": true,
          "list_directory": true,
          "create_directory": true,
          "terminal": true,
          "now": true,
          "thinking": true,
          "diagnostics": false,
          "fetch": false,
          "web_search": false,
          "delete_path": false
        },
        "enable_all_context_servers": false,
        "context_servers": {
          "TILDA": {
            "tools": {
              "STATS_TOOLS": true
            }
          }
        }
      },
      "kv-bez-tilda": {
        "name": "KV · Без Tilda",
        "tools": {
          "read_file": true,
          "edit_file": true,
          "grep": true,
          "find_path": true,
          "list_directory": true,
          "create_directory": true,
          "terminal": true,
          "now": true,
          "thinking": true,
          "diagnostics": false,
          "fetch": false,
          "web_search": false,
          "delete_path": false
        },
        "enable_all_context_servers": false,
        "context_servers": {}
      }
    }
  }
}
```
