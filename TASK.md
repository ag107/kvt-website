# TASK

| Поле | Значение |
|---|---|
| ID | `KV-2026-12-07-04` |
| Статус | **к выполнению** |
| Обновлено | `2026-12-07` |

`KV-2026-12-07-03` — **принято**. Ответы на вопросы отчёта: шапку и подвал в `blocks` не перечислять; `trust` — только v2-оригиналы; `/menu` и черновик главной — служебные; 10 адресов `/blog/…` создаём по `page_list_v5.csv` («Создать»), 301 со старых адресов — после создания.

**Начни с `sh scripts/gh-pull.sh`.** Картинки не открывай.

## Решения Шефа (перенести в `handoff.md`)

- 07.12: на короткие страницы услуг ставим блоки доверия: «Преимущества по типу, Отзывы, персона эксперт или оценщик или юрист, дипломы и сертификаты». В планах: «цены, примеры работ по типу, FAQ» — не в этой задаче.
- 07.12: на короткие статьи блога доверие не ставим («Нет, только услуги»).

## Что сделать

Первый проход по блокам (`CLAUDE.md`, правило 07.12). На **23 короткие страницы услуг** под первым экраном (`3532`, у `/ekspertiza-dlya-suda` — после `649`) поставить Alias в таком порядке:

1. преимущества по типу страницы;
2. персона по типу;
3. документы по типу — **все** Alias сборки, как на странице наследства 440771209 (заголовок, вкладки, две ленты, два списка);
4. `SHARED · отзывы` 6351401801.

Остальное на страницах не трогать. Оригиналы — только из `00_КАТАЛОГ.md`, раздел «Оригиналы для Alias».

| Тип | Преимущества | Персона | Документы |
|---|---|---|---|
| Экспертиза | `SHARED · преимущества · экспертиза` 6295551001 | `SHARED · эксперт · Канушин` 6351401701 | `SHARED · документы · экспертиза` |
| Оценка | `SHARED · преимущества · оценка` 6503172901 | `SHARED · оценщик · Горобец` 6503227401 | `SHARED · документы · оценка` |

**Экспертиза (13):** 441938509 `/ekspertiza-dlya-suda` · 441938609 `/dlya-biznesa` · 441938809 `/services/ocenka-utraty-tovarnoy-stoimosti` · 441938909 `/services/ekspertiza-avtomobilya-dlya-suda` · 441939009 `/services/trasologicheskaya-ekspertiza` · 441939109 `/services/ekspertiza-dvigatelya` · 441939309 `/services/ekspertiza-akpp` · 441939409 `/services/recenzii-na-ekspertizy` · 441979709 `/services/ekspertiza-lkp-avtomobilya` · 441980009 `/services/ekspertiza-rulevoy-reyki` · 441980109 `/services/ekspertiza-traktora` · 441980209 `/services/ekspertiza-selskohozyaystvennoy-tehniki` · 441980309 `/services/ekspertiza-kvadrocikla`

**Оценка (10):** 441939609 `/services/ocenka-stroitelnoy-tehniki` · 441939709 `/services/ocenka-motocikla` · 441939809 `/services/ocenka-avtomobilya-dlya-suda` · 441939909 `/services/ocenka-nedvizhimosti-dlya-suda` · 441940009 `/services/ocenka-imushchestva-pri-bankrotstve` · 441940109 `/services/ocenka-akciy-i-doley-dlya-nasledstva` · 441940309 `/services/ocenka-nedvizhimosti-dlya-nasledstva` · 441940409 `/services/ocenka-oruzhiya-dlya-nasledstva` · 441940509 `/services/otsenka-stankov` · 441940609 `/services/recenziya-na-ocenku`

Юриста-персоны в каталоге нет — не ставить, в отчёте одной строкой.

Статьи блога 441979109, 441979309, 441979509 — не трогать.

После прохода опубликовать все 23 страницы.

## Проверка

- По каждой из 23 страниц: recordid поставленных Alias и на какой оригинал они ведут (из `get_record`) — таблицей.
- Выборочно 3 страницы (две экспертизы, одна оценка) на 1440 и 360: `scrollWidth` = ширине окна, блоки идут в нужном порядке, ничего не налезает, консоль без ошибок.
- Все 23 адреса отдают 200 на `kv-techno.ru`.

## Отчёт

`REPORT.md`: таблица Alias, итог выборочной проверки, вопросы. Скриншоты 3 страниц, по одному на 1440 и 360 (видимая часть с блоками доверия): `review/KV-2026-12-07-04/`. `handoff.md` — решения выше; строку в `pages_inventory.csv` у каждой из 23 страниц обновить (`trust`, `blocks`).
