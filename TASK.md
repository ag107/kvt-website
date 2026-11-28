# TASK

| Поле | Значение |
|---|---|
| ID | `KV-2026-11-28-01` |
| Статус | **принято 2026-11-28** — не выполнять повторно |
| Обновлено | `2026-11-28 22:40` |
| Страница | — (настройка связки, страниц не касается) |
| Лист | — |

## Цель

Перейти на новую схему связки: архитектор сам пишет в репозиторий задания и листы, картинки лежат отдельно в `media/`. Ничего из того, что архитектор уже залил, не должно затереться.

## Контекст

Архитектор залил в `main`:
- `ARCHITECT.md` — новая роль архитектора;
- `site_v2/sonnet/build/T2_zaliv.md`, `site_v2/sonnet/build/T2_ocenka_avto.md` — листы, которых в репозитории не было;
- `scripts/gh-sync.sh` — теперь не отправляет `TASK.md`, `ARCHITECT.md` и `site_v2/sonnet/build/` (их пишет архитектор);
- `scripts/gh-upload.sh` — картинки и PDF без `GH_PATH` кладёт в `media/<имя>`;
- `CONNECT.md` — таблица ролей: листы пишет архитектор, исполнитель их читает;
- этот `TASK.md`.

## Что сделать

1. **До любого `gh-sync.sh`** забери файлы архитектора, иначе старые локальные копии затрут новые:
   ```sh
   sh scripts/gh-pull.sh scripts/gh-sync.sh
   sh scripts/gh-pull.sh scripts/gh-upload.sh
   sh scripts/gh-pull.sh CONNECT.md
   sh scripts/gh-pull.sh ARCHITECT.md
   sh scripts/gh-pull.sh site_v2/sonnet/build/T2_zaliv.md
   sh scripts/gh-pull.sh site_v2/sonnet/build/T2_ocenka_avto.md
   ```
2. `CLAUDE.md`, «Правила работы с изображениями», п. 3–4: файл по умолчанию уходит в `media/<имя>`, ссылка `https://raw.githubusercontent.com/ag107/kvt-website/main/media/<имя>`. Архитектор `media/` не читает. Пункт 6 (про `_work/scans/`) поправь под новый путь.
3. В `CONNECT.md` — раздел «Про сканы в репозитории»: замени текст на «картинки — только в `media/`, архитектор её не читает». Остальное в `CONNECT.md` не меняй, его уже поправил архитектор.
4. Проверь в Tilda, что ни в одном блоке нет ссылки `raw.githubusercontent.com` (везде `static.tildacdn.com`). Сканы из `main` **не удаляй** — удалит архитектор после твоего отчёта.
5. `sh scripts/gh-sync.sh --dry-run`, потом `sh scripts/gh-sync.sh`.
6. Обнови `_work/handoff.md`, раздел «Связка с архитектором»: листы пишет архитектор, картинки в `media/`, порядок «сначала `gh-pull`, потом работа, потом `gh-sync`».

## Критерии приёмки

- [ ] В `main` файлы из шага 1 остались в версии архитектора (сравни с `gh-pull` после своего sync — разницы нет).
- [ ] `--dry-run` показывает строки «не трогаю (пишет архитектор)» для `TASK.md`, `ARCHITECT.md`, `build/*`.
- [ ] `CLAUDE.md` и `CONNECT.md` говорят про `media/`, старого пути `_work/scans/` как места заливки нет.
- [ ] В отчёте: есть ли в блоках Tilda ссылки `raw.githubusercontent.com` — да/нет; если да, список recordid.
- [ ] `handoff.md` обновлён.

## Проверки, которые обязан прогнать исполнитель

- [ ] вывод `gh-sync.sh --dry-run` — приложить в отчёт
- [ ] поиск `raw.githubusercontent.com` по блокам — как искала и что нашла

## Не трогать

- листы `build/*.md`, `ARCHITECT.md`, `TASK.md`;
- сканы в `main`;
- Tilda: только чтение, ничего не правишь.

## Вопросы

Если что-то из шага 1 не забирается или `gh-sync.sh` ведёт себя не так, как описано, — остановись и напиши в `REPORT.md`, раздел «Вопросы».
