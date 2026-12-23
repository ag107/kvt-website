# TASK

| Поле | Значение |
|---|---|
| ID | `KV-2026-12-23-03` |
| Статус | новая |
| Обновлено | `2026-12-23` |
| Кто | Шеф: n8n, Битрикс, терминал (модель-исполнитель не нужна) |
| ТЗ | `site_v2/sonnet/build/ANALYTICS_tz.md`, этапы 2–3 |
| Забрать | `TASK.md`, `ops/chat-cid-read.json` |

ClientID Метрики в сделку (вариант A, через n8n). Файлы n8n архитектор прислал в чат: `Bitrix_Create_Metrika_Field.json`, `Web_Chat_Slots.json`, `Deal_Enrich.json`. Порядок важен: сначала поле и колонка, потом workflow, потом чат.

## 1. Поле сделки (2 минуты)

Импортировать `Bitrix_Create_Metrika_Field.json` в n8n → «Execute workflow». Последний узел покажет «Поле создано: UF_CRM_METRIKA_CLIENT_ID» или «Поле уже было». Ответ прислать в чат. Workflow после этого можно удалить.

## 2. Колонка в таблице n8n (1 минута)

Data Tables → `crm_ai_leads_v2` → добавить колонку `metrika_client_id`, тип String.

## 3. Два workflow (2 минуты)

Импортировать поверх текущих `Web_Chat_Slots.json` и `Deal_Enrich.json` (или вставить в открытый workflow), сохранить, оба активны. Что изменилось:
- `Web_Chat_Slots` → узел «Validate Web Slots»: принимает `ym` (ClientID) и пишет в колонку `metrika_client_id`; в «Upsert crm_ai_leads» добавлена колонка.
- `Deal_Enrich` → узел «Build Deal Fields»: одна строка — `metrika_client_id` → `UF_CRM_METRIKA_CLIENT_ID`.

Пока чат не передаёт `ym`, оба работают как раньше.

## 4. Чат — только чтение (1 минута)

```sh
sh scripts/gh-pull.sh ops/chat-cid-read.json
python3 scripts/tilda-mcp.py run ops/chat-cid-read.json
sh scripts/gh-upload.sh site_v2/sonnet/data/tilda/chat2_content.json
```

По этому файлу архитектор напишет пачку правки блока 2 чата: в отправку слотов добавится `ym` из cookie `_ym_uid`.

## 5. Метрика → Интеграции → «Сделки и клиенты из Битрикс24» (3 минуты)

Ответить в чате или скриншотом: подключено ли, какой портал, какие стадии стоят на «Заказ создан» и «Заказ оплачен», есть ли ошибки.

## Готово, когда

Ответ узла из п. 1, `chat2_content.json` в репозитории и ответ по п. 5 — в чате.
