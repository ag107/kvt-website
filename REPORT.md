# REPORT — KV-2026-12-09-05

**Статус:** сделано
**Дата:** 2026-12-09 23:55
**Проект:** 3181437 (kv-techno.ru)

## 1. Оригиналы блоков цен

Все — в папке `6 · Шапка, подвал, общие блоки` (10254309), `nosearch`, шапка/подвал выключены. Блок цены — `131` (HTML, класс `uc-kv-prices`, вид блока 5а), подпись — `106` (14 px, `PnecGFutQQxx`, МКАД + ссылка `#chat`). У «Доплаты и скидки» и «Судебной экспертизы» подпись скрыта (блоки только для `/prices`).

| Оригинал | pageid | Блок цены | Подпись |
|---|---|---|---|
| `SHARED · цены · Э1 ДТП` | 458093109 | 6710027801 | 6710031701 |
| `SHARED · цены · Э2 Ущерб вне ДТП` | 458095009 | 6710044301 | 6710044401 |
| `SHARED · цены · Э3 Узлы и ремонт` | 458095409 | 6710055901 | 6710056001 |
| `SHARED · цены · Э4 Для суда` | 458095909 | 6710059101 | 6710059201 |
| `SHARED · цены · Э5 Техника` | 458096209 | 6710064001 | 6710064101 |
| `SHARED · цены · О1 Наследство` | 458096409 | 6710065901 | 6710066001 |
| `SHARED · цены · О2 Оценка для суда` | 458096709 | 6710068301 | 6710068401 |
| `SHARED · цены · О3 Бизнес` | 458096909 | 6710072201 | 6710072301 |
| `SHARED · цены · О4 Рыночная стоимость` | 458097409 | 6710073701 | 6710073801 |
| `SHARED · цены · Ю Юристы` | 458098109 | 6710078201 | 6710078301 |
| `SHARED · цены · Квадроцикл` | 458099009 | 6710080901 | 6710081001 |
| `SHARED · цены · Оборудование` | 458099109 | 6710081701 | 6710081801 |
| `SHARED · цены · Акции и доли` | 458099709 | 6710084801 | 6710084901 |
| `SHARED · цены · Доплаты и скидки` | 458100009 | 6710086601 | — (скрыта) |
| `SHARED · цены · Судебная экспертиза` | 458100209 | 6710089201 | — (скрыта) |
| `SHARED · цены · Залив` | 458100609 | 6710091601 (`650`) | 6710092401 |

Комментарий каждой страницы: «Оригинал блока цен <группа>. Правка цен — только здесь, на страницах Alias». Строки добавлены в `00_КАТАЛОГ.md`.

## 2. Alias на страницах и скрытые старые прайсы

На каждой странице — Alias цены + Alias подписи (в `/prices` — по порядку листа). Старые видимые прайсы скрыты (`toggle_page_block_visibility`), не удалены.

| Страница | Alias (recordid) | Скрыто старых |
|---|---|---|
| `/strahovye-spory` | Э1 6710095301 / 6710096001; Ю 6710096501 / 6710096801 | — |
| `/services/ocenka-utraty-tovarnoy-stoimosti` | Э1 6710039001 / 6710040601 | — |
| `/services/ocenka-ushcherba-avtomobilya` | Э2 6710099901 / 6710100301 | — |
| `/services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta` | Э3 6710103301 / 6710103401 | 965465081 (`858`) |
| `/services/ekspertiza-lkp-avtomobilya` | Э3 6710105801 / 6710106001 | — |
| `/services/ekspertiza-dvigatelya` | Э3 6710106901 / 6710107301 | — |
| `/services/ekspertiza-akpp` | Э3 6710114101 / 6710115601 | — |
| `/services/ekspertiza-rulevoy-reyki` | Э3 6710119701 / 6710120201 | — |
| `/spory-s-avtoservisom` | Э3 6710121101 / 6710121601; Ю 6710122001 / 6710122201 | — |
| `/ekspertiza-dlya-suda` | Э4 6710125801 / 6710127201 | — |
| `/services/ekspertiza-avtomobilya-dlya-suda` | Э4 6710128101 / 6710128401 | — |
| `/services/trasologicheskaya-ekspertiza` | Э4 6710129201 / 6710129501 | — |
| `/services/recenzii-na-ekspertizy` | Э4 6710129901 / 6710130701 | — |
| `/ekspertiza-spectehniki` | Э5 6710132601 / 6710133501 | — |
| `/services/ekspertiza-traktora` | Э5 6710134501 / 6710138501 | — |
| `/services/ekspertiza-selskohozyaystvennoy-tehniki` | Э5 6710138901 / 6710139201 | — |
| `/ocenka-dlya-nasledstva` | О1 6710141401 / 6710142001 | — |
| `/services/ocenka-avtomobilya-dlya-nasledstva` | О1 6710144101 / 6710144601 | 6517922201 (`513`) |
| `/ocenka-dlya-suda` | О2 6710152501 / 6710154401 | — |
| `/services/ocenka-avtomobilya-dlya-suda` | О2 6710155101 / 6710155301 | — |
| `/services/ocenka-nedvizhimosti-dlya-suda` | О2 6710155601 / 6710156301 | — |
| `/services/ocenka-imushchestva-pri-bankrotstve` | О3 6710162501 / 6710163801 | — |
| `/services/ocenka-stroitelnoy-tehniki` | О3 6710165101 / 6710165501 | — |
| `/dlya-biznesa` | О3 6710166601 / 6710167101 | — |
| `/services/ocenka-rynochnoj-stoimosti-avtomobilya` | О4 6710174201 / 6710178701 | 6517563501 (`513`), 6517565301 (`106`) |
| `/services/ocenka-motocikla` | О4 6710179401 / 6710180701 | — |
| `/ocenka-gruzovyh-avtomobiley` | О4 6710181001 / 6710181501 | — |
| `/avtoyuristy` | Ю 6710183601 / 6710184701 | — |
| `/services/ekspertiza-kvadrocikla` | Квадроцикл 6710186101 / 6710186701 | — |
| `/ekspertiza-oborudovaniya` | Оборудование 6710189201 / 6710189601 | — |
| `/services/otsenka-stankov` | Оборудование 6710190901 / 6710191101 | — |
| `/ocenka-oborudovaniya` | Оборудование 6710192101 / 6710192401 | — |
| `/services/ocenka-akciy-i-doley-dlya-nasledstva` | Акции и доли 6710187801 / 6710188001 | — |
| `/prices` | 24 Alias: 6710197701, 6710198201, 6710198501, 6710199101, 6710200401, 6710200501, 6710200901, 6710203101, 6710203801, 6710204601, 6710205301, 6710205601, 6710206201, 6710206301, 6710207001, 6710207601, 6710208001, 6710210201, 6710210801, 6710211101, 6710211501, 6710212401, 6710212801, 6710213501 | 36 блоков: 366704004, 1429406051, 751065206, 6269500001, 366697205, 246511730, 936915226, 751488099, 511580561, 383496373, 936948536, 751140026, 511585957, 352607577, 751140064, 936956256, 352711664, 559225506, 386153131, 352740054, 936979496, 352729668, 936984846, 248750662, 936990771, 751142826, 765271094, 366697490, 366406400, 352747965, 248750484, 352772552, 511570619, 248751571, 386154006, 386154297 |

`/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp` не тронута (свой блок 5а). Где блока цен по листу нет (недвижимость и оружие для наследства, `/services/recenziya-na-ocenku`) — ничего не ставилось.

## 3. Цены в текстах, расходящиеся с листом

Не правил (по заданию — список Шефу):

- `/services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta`, FAQ `1119` **965465231**: «Срочный выезд, дополнительно — **от 5000 ₽**». В листе «Срочное заключение — **+10 000 ₽**» (блок «Доплаты и скидки»).
- `/services/ocenka-rynochnoj-stoimosti-avtomobilya`, текст **6630595101**: «Для нотариуса — 3 000 ₽. Для суда: по документам 5 000 ₽, с осмотром 10 000 ₽. Для продажи, баланса и лизинга — 10 000 ₽» — это цены других групп (О1/О2/О3), на странице О4; с листом О4 не совпадают по составу.

Остальные цены в hero-блоках совпали с листами групп (УТС 3 000/10 000, ЛКП 10 000/25 000, двигатель 20 000, АКПП 13 000, рейка 12 000, рецензия 15 000, квадроцикл 9 000, оценка для суда 5 000/10 000, наследство 3 000). Полный список упоминаний — `site_v2/sonnet/data/prices_on_site.csv`.

## 4. Сводка `prices_on_site.csv`

| Состояние | Упоминаний `₽`/«руб» | Страниц с ценами |
|---|---|---|
| До | 479 | 50 |
| После | 1014 | 50 |

Файлы: `site_v2/sonnet/data/prices_on_site.csv` (после) и `site_v2/sonnet/_work/archive/prices_on_site_before_2026-12-09.csv` (до; локальный архив). Рост — за счёт самих новых блоков цен; страниц с ценами столько же. Чат и подвал в подсчёт не входили.

## 5. Проверка

Скрипт `site_v2/sonnet/_work/check_prices_pages.py` (curl): **35 адресов** (34 страницы + `/prices`) отдают **200**, на каждой найден H2 своего блока (на `/strahovye-spory` и `/spory-s-avtoservisom` — по два; на `/prices` — все 13 заголовков), старые заголовки прайсов на `/prices` — **0**. Три страницы без блока по листу — 200, `uc-kv-prices` — 0. Скриншоты не делались (Шеф 09.12).

Ссылки для проверки:
- `/prices` — https://kv-techno.tilda.ws/prices
- Э1 — https://kv-techno.tilda.ws/strahovye-spory
- Э2 — https://kv-techno.tilda.ws/services/ocenka-ushcherba-avtomobilya
- Э3 — https://kv-techno.tilda.ws/services/ekspertiza-lkp-avtomobilya
- Э4 — https://kv-techno.tilda.ws/ekspertiza-dlya-suda
- Э5 — https://kv-techno.tilda.ws/ekspertiza-spectehniki
- О1 — https://kv-techno.tilda.ws/ocenka-dlya-nasledstva
- О2 — https://kv-techno.tilda.ws/ocenka-dlya-suda
- О3 — https://kv-techno.tilda.ws/dlya-biznesa
- О4 — https://kv-techno.tilda.ws/services/ocenka-rynochnoj-stoimosti-avtomobilya
- Ю — https://kv-techno.tilda.ws/avtoyuristy
- Квадроцикл — https://kv-techno.tilda.ws/services/ekspertiza-kvadrocikla
- Оборудование — https://kv-techno.tilda.ws/ekspertiza-oborudovaniya
- Акции и доли — https://kv-techno.tilda.ws/services/ocenka-akciy-i-doley-dlya-nasledstva

## Вопросы

1. FAQ «Срочный выезд от 5000 ₽» на странице «после ремонта» (965465231) против «+10 000 ₽» в листе — менять ли текст FAQ?
2. На `/services/ocenka-rynochnoj-stoimosti-avtomobilya` текст 6630595101 перечисляет цены наследства/суда/бизнеса — оставить как есть?
