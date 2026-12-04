# Пачка 2 — наполнение (поставлено Шефом 04.12)

Шеф 04.12, 00:37: «поставить дополнительные задачи — сделать их во вторую пачку». Порядок — по спросу (`page_list_v5.csv`, `demand`).

## Статьи блога (13): тексты

Базовые страницы есть только у трёх из подвала (задание KV-2026-12-04-02). Для каждой статьи — лист `build/T3_<slug>.md` по `pages/T3_article.md`, потом сборка.

| Спрос | Адрес |
|---|---|
| 4 056 | `/blog/kak-vzyskat-ushcherb-ot-zaliva` |
| 3 813 | `/blog/kak-prohodit-nezavisimaya-ekspertiza-posle-dtp` |
| 3 596 | `/blog/akt-o-zalive-kvartiry` |
| 2 908 | `/blog/kak-uznat-rynochnuyu-stoimost-avtomobilya` |
| 2 867 | `/blog/kak-osporit-ekspertizu` |
| 2 354 | `/blog/kak-prohodit-ekspertiza-zaliva` |
| 1 312 | `/blog/na-mashinu-upalo-derevo` |
| 955 | `/blog/spory-s-karsheringom` |
| 802 | `/blog/kak-opisat-obstoyatelstva-dtp` |
| 293 | `/blog/dosudebnaya-pretenziya-v-strahovuyu-kompaniyu` |
| 90 | `/blog/dtp-po-vine-dorozhnyh-sluzhb` |
| 0 | `/blog/dtp-bez-osago-u-vinovnika` |
| 0 | `/blog/vozmeshchenie-ushcherba-bez-iznosa` |

## Базовые страницы услуг и разделов → полные

23 страницы из ночной сборки и задания 04-02: короткий лист (как оценка авто) → сборка → снять `nosearch`. Сначала 301-страницы (ЛКП и др.: на них уже идёт трафик), затем по спросу.

## Каталог: товары → переходники (Шеф 04.12, «A»)

По `_work/catalog_map_04-12.csv` (задание 04-06) архитектор назначает каждому товару цель (наша страница или ближайший раздел), исполнитель ставит `buttonlink` и проверяет 301. При пересборке старых страниц блок каталога заменяется карточками `649`.

## Прочее

- Залив v2 по `build/T2_zaliv_short.md` (утверждён 03.12) — перевод адреса после «ок» Шефа.
- Блок цен на наследство, ДТП, залив (на ДТП заменяет текст «Сколько стоит…»; блок — после «Как проходит»).
- 4 старые страницы с прокруткой вбок на 360: `/ekspertiza-spectehniki`, `/cases`, `/blog`, `/garantii`.
- v2-страницы (ДТП, наследство, оценка авто, 404, `/menu`, базовые) — перевести на общие шапку и подвал, убрать Alias.
- `/dlya-biznesa`: нет дочерних страниц в `page_list_v5.csv` — решить, какие карточки.
- Порядок чтения в блоке цен: цена в коде раньше названия (экранные чтецы).
