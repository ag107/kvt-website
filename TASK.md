# TASK

| Поле | Значение |
|---|---|
| ID | `KV-2026-12-23-01` |
| Статус | новая |
| Обновлено | `2026-12-23` |
| Кто | Шеф в терминале (модель-исполнитель не нужна) |
| ТЗ | `site_v2/sonnet/build/ANALYTICS_tz.md`, этапы 1 и 5 |
| Забрать | `TASK.md`, `scripts/metrika-history.py`, `scripts/direct-recon.py` |

Разведка-2: когда перестали работать связка с CRM и коллтрекинг, что стало с заявками после снятия форм и квиза, куда сейчас идут деньги в Директе. **Только чтение**: ни в Метрике, ни в Директе ничего не меняется.

## 1. Скрипты (3 минуты)

```sh
sh scripts/gh-pull.sh scripts/metrika-history.py
sh scripts/gh-pull.sh scripts/direct-recon.py
python3 scripts/metrika-history.py
python3 scripts/direct-recon.py
sh scripts/gh-upload.sh site_v2/sonnet/data/metrika/history_* site_v2/sonnet/data/direct/*
```

Если токен Директа лежит под другим именем — впишите его в `~/mcp/yandex-ads-mcp/.env` как `YD_DIRECT_TOKEN=…`. Строка вывода с «ОШИБКА» — прислать вывод целиком, без повтора.

## 2. Файлы n8n (для этапа 2, вариант A)

Скачать из n8n текущие workflow целиком (Download → JSON) и прислать в чат архитектору файлами:
- `Web_Chat_Slots`
- `Deal_Enrich`

## 3. Два числа в чат

1. Сколько сделок в месяц сейчас (примерно, за ноябрь–декабрь).
2. Доля звонков — если найдёте в финмодели, вставьте цифру или кусок текста: соседний проект архитектору не виден.

## Готово, когда

Файлы `history_*` и `direct/*` в репозитории, два JSON и два числа — в чате. `REPORT.md` не нужен.
