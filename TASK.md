# TASK

| Поле | Значение |
|---|---|
| ID | `KV-2026-12-23-03` |
| Статус | новая |
| Обновлено | `2026-12-23`, 2-я редакция |
| Кто | Шеф: n8n, Битрикс, терминал (модель-исполнитель не нужна) |
| ТЗ | `site_v2/sonnet/build/ANALYTICS_tz.md`, этапы 2–3 |
| Забрать | `TASK.md`, `ops/chat-cid-read.json`, `scripts/landing-check.py`, `scripts/metrika-tracking.py` |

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

## 5. Интеграция Метрика–Битрикс24 — пока ничего не менять (2 минуты)

Схема — в ТЗ, раздел 3а (ждёт «да» в чате). Сейчас только ответить: как называется установленное «Расширенное» приложение (точное название в Маркетплейсе) и на каком шаге не получилось его настроить.

## 6. Посадочные, цели второго счётчика (2 минуты)

```sh
sh scripts/gh-pull.sh scripts/landing-check.py
sh scripts/gh-pull.sh scripts/metrika-tracking.py
python3 scripts/landing-check.py
python3 scripts/metrika-tracking.py --counter 98189971 --prefix c98189971
sh scripts/gh-upload.sh site_v2/sonnet/data/direct/landings.csv site_v2/sonnet/data/metrika/c98189971_*
```

Второй счётчик подключён к кампании — по его целям станет видно, за что кампания платит сейчас (цели `343…`).

## 7. Вебвизор (1 минута)

В счётчике он включён (`visor = 1`). Проверить, что пишет: Метрика → Вебвизор → последние 7 дней — есть записи? да / нет.

## Готово, когда

Ответ узла из п. 1, `chat2_content.json`, `landings.csv`, `c98189971_*` в репозитории; ответы по п. 5 и 7 — в чате.
