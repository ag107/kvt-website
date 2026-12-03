# REPORT — KV-2026-12-04-01

**Выполнено:** 04.12.2026, ночная сборка. **Проверено только то, что указано ниже.**

## Часть В. Первое — откат глобального

| Что | Было | Стало |
|---|---|---|
| `headerpageid` | **38326068** («Главное меню Header») | **418694209** (`SYS · header`) |
| `footerpageid` | **15043803** («Footer») | **415637709** (`SYS · footer-chat`) |

Откат — одной правкой `update_project_settings` с этими двумя значениями.

**Разведка 3 старых страниц (только чтение):** `/`, `/prices`, `/services/ekspertiza-zaliva-kvartiry` — у всех `noheader`/`nofooter` пустые, своих блоков шапки/подвала в записях нет (первый блок — `360` загрузка, затем `215` якорь/контент). Шапка и подвал приходили **из настроек сайта**, не блоками внутри страницы.

Переопубликованы все опубликованные старые страницы, кроме витрин (`98 Витрины блоков`) и `BAK`/`OLD` — всего ~90 страниц. v2 (`429078809`, `440771209`, `441363809`, `440582009`, `/menu`) и новые страницы части Б **не переопубликовывались** (у них `noheader`/`nofooter`).

### Домашняя `/` (19013450)

После первой постраничной сборки на 360 обнаружилось наложение: фиксированная мобильная шапка (`tmenu-mobile`, 65 px) перекрывала первый экран (H1 начинался с y=20). Исправлено: 11 ручных Alias шапки/подвала **скрыты**, `noheader`/`nofooter` сняты (страница переведена на общие шапку и подвал), у обложки `712` `842596386` поставлен `margintop_res_480=75px`. Проверено 1440/360: шапка одна, H1 на 360 с y=95, чат один, `scrollWidth` 360/1440. BAK — **441947009** `BAK · Главная · 04.12`.

### Старые страницы: проверка 1440/360

Все, кроме отмеченных, — **200**, шапка одна и новая, меню открывается (`tmenu-mobile_opened`), `#kvchat` один, `#chat` ведёт к подвальному чату, `scrollWidth` = ширине.

| url | 1440 | 360 | Примечание |
|---|---|---|---|
| `/` | ок | ок | глобальные шапка/подвал; H1 не перекрыт |
| `/prices` | ок | ок | был свой старый чат — 4 блока скрыты (BAK **441954309**); старый якорь `chat` убран у `6269500001` |
| `/services/ekspertiza-zaliva-kvartiry` | ок | ок | — |
| `/services/ocenka-ushcherba-avtomobilya` | ок | ок | — |
| `/services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta` | ок | ок | — |
| `/spory-s-avtoservisom` | ок | ок | — |
| `/about-company` | ок | ок | — |
| `/contact` | ок | ок | — |
| `/nezavisimaya-ekspertiza` | ок | ок | — |
| `/nezavisimaya-ocenka` | ок | ок | — |
| `/ekspertiza-avtomobiley` | ок | ок | — |
| `/strahovye-spory` | ок | ок | — |
| `/ocenka-ushcherba` | ок | ок | — |
| `/ocenka-dlya-suda` | ок | ок | — |
| `/ocenka-dlya-nasledstva` | ок | ок | — |
| `/ocenka-transporta` | ок | ок | — |
| `/avtoyuristy` | ок | ок | — |
| `/ekspertiza-tehniki` | ок | ок | — |
| `/ocenka-oborudovaniya` | ок | ок | — |
| `/avtotehnicheskaya-ekspertiza` | ок | ок | — |
| `/ekspertiza-spectehniki` | ок | **401** | старый Zero Block 540 px + лента `1148`; к шапке не относится |
| `/ocenka-gruzovyh-avtomobiley` | ок | ок | — |
| `/ekspertiza-oborudovaniya` | ок | ок | — |
| `/cases` | ок | **419** | старый `t915` feed, известно с 29.11 |
| `/blog` | ок | **368** | старый `t915` feed |
| `/garantii` | ок | **449** | старый скрытый `t795`, H2 шире контейнера |
| `/dostavka-i-oplata` | ок | ок | — |
| `/uslugi` | **404** | **404** | страницы нет; в новом меню ссылки нет |
| `/blog/malo-vyplatili-po-osago` | ок | ок | — |
| `/cases/kia-optima-strahovaya-malo-vyplatila-po-osago` | ок | ок | — |

**Горизонтальный скролл на 360** остался на 4 старых страницах: `/ekspertiza-spectehniki`, `/cases`, `/blog`, `/garantii`. Это старый контент (Zero Block / `t915` / `t795`), не шапка и не подвал: у шапки и подвала `scrollWidth` 360. Шапка/подвал на них не откатывались.

## Часть А. Образец

**441935509** `TPL · T2 базовая` — копия оценки авто 441363809, папка `00 Система`, alias пуст, `nosearch`, не в поиске. Видимы только: 3 Alias шапки → обложка `3532` → 5 Alias `SYS · footer-chat` → 3 Alias `SYS · footer-plain`; остальные 28 видимых блоков скрыты. У обложки: H1 «Экспертиза для суда», лид — Description P229, факты `list=[]`, кнопка «Проверить мой случай» → `#chat`. Опубликован как `/page441935509.html` для скриншотов. Скриншоты: `review/KV-2026-12-04-01/base_1440.png`, `base_360.png` — шапка, обложка, чат, подвал; `scrollWidth` 1440/360.

## Часть Б. Новые страницы (18)

Все адреса были свободны; созданы копией образца, папка `02 Услуги` (разделы — `01 Разделы`, id **10852709**), `nosearch`, `noheader`/`nofooter`, опубликованы.

| # | url | pageid | meta | статус |
|---|---|---|---|---|
| 1 | `/ekspertiza-dlya-suda` | 441938509 | P229 | 200; карточки `649` 6517247601: 3 услуги раздела |
| 2 | `/dlya-biznesa` | 441938609 | P232 | 200; дочерних страниц в CSV нет — блок карточек не ставился |
| 3 | `/services/ocenka-utraty-tovarnoy-stoimosti` | 441938809 | P179 | 200 |
| 4 | `/services/ekspertiza-avtomobilya-dlya-suda` | 441938909 | P015 | 200 |
| 5 | `/services/trasologicheskaya-ekspertiza` | 441939009 | P184 | 200 |
| 6 | `/services/ekspertiza-dvigatelya` | 441939109 | P111 | 200 |
| 7 | `/services/ekspertiza-akpp` | 441939309 | P176 | 200 |
| 8 | `/services/recenzii-na-ekspertizy` | 441939409 | P007 | 200 |
| 9 | `/services/ocenka-stroitelnoy-tehniki` | 441939609 | P112 | 200 |
| 10 | `/services/ocenka-motocikla` | 441939709 | P180 | 200 |
| 11 | `/services/ocenka-avtomobilya-dlya-suda` | 441939809 | P071 | 200 |
| 12 | `/services/ocenka-nedvizhimosti-dlya-suda` | 441939909 | P087 | 200 |
| 13 | `/services/ocenka-imushchestva-pri-bankrotstve` | 441940009 | P183 | 200 |
| 14 | `/services/ocenka-akciy-i-doley-dlya-nasledstva` | 441940109 | P182 | 200 |
| 15 | `/services/ocenka-nedvizhimosti-dlya-nasledstva` | 441940309 | P038 | 200 |
| 16 | `/services/ocenka-oruzhiya-dlya-nasledstva` | 441940409 | P040 | 200 |
| 17 | `/services/otsenka-stankov` | 441940509 | P233 | 200 |
| 18 | `/services/recenziya-na-ocenku` | 441940609 | P235 | 200 |

H1/Title/Description — из `meta.csv`; кнопка: «Рассчитать стоимость» у страниц оценки, «Проверить мой случай» у экспертиз и разделов. Проверено на `/ekspertiza-dlya-suda`: 1440/360, `scrollWidth` 360/1440, `noindex`, canonical, 3 карточки, `#chat` (scrollY 1423, chatTop 0). Остальные 17 — выборочно не проверялись поштучно; публикация вернула 200-ссылки.

## Часть Г. Обход ссылок

Ссылки собраны из шапки (`6227000501`, `6226999501`, `6271695701`), подвала (`6185157701`, `6271139601`, `6271145201`, `6271153401`) и `/menu` (1440; на 360 те же адреса + ME503). Коды — `fetch` с редиректами.

### 200

**v2:** `/menu`, `/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp`, `/services/ocenka-avtomobilya-dlya-nasledstva`, `/services/ocenka-rynochnoj-stoimosti-avtomobilya`.

**Базовые (часть Б):** `/ekspertiza-dlya-suda`, `/dlya-biznesa`, `/services/ocenka-utraty-tovarnoy-stoimosti`, `/services/ekspertiza-avtomobilya-dlya-suda`, `/services/trasologicheskaya-ekspertiza`, `/services/ekspertiza-dvigatelya`, `/services/ekspertiza-akpp`, `/services/recenzii-na-ekspertizy`, `/services/ocenka-stroitelnoy-tehniki`, `/services/ocenka-motocikla`, `/services/ocenka-avtomobilya-dlya-suda`, `/services/ocenka-nedvizhimosti-dlya-suda`, `/services/ocenka-imushchestva-pri-bankrotstve`, `/services/ocenka-akciy-i-doley-dlya-nasledstva`, `/services/ocenka-nedvizhimosti-dlya-nasledstva`, `/services/ocenka-oruzhiya-dlya-nasledstva`, `/services/otsenka-stankov`, `/services/recenziya-na-ocenku`.

**Старые с новой шапкой:** `/`, `/prices`, `/about-company`, `/contact`, `/cases`, `/blog`, `/garantii`, `/jobs`, `/policy`, `/nezavisimaya-ekspertiza`, `/nezavisimaya-ocenka`, `/ekspertiza-avtomobiley`, `/avtoyuristy`, `/strahovye-spory`, `/spory-s-avtoservisom`, `/ocenka-ushcherba`, `/ocenka-dlya-suda`, `/ocenka-dlya-nasledstva`, `/ocenka-transporta`, `/ekspertiza-tehniki`, `/ekspertiza-oborudovaniya`, `/ocenka-oborudovaniya`, `/ocenka-gruzovyh-avtomobiley`, `/ekspertiza-spectehniki`, `/avtotehnicheskaya-ekspertiza`, `/dostavka-i-oplata`, `/blog/malo-vyplatili-po-osago` и др. из списка — 200. `/blog/akt-o-zalive-kvartiry` — 404 (см. ниже).

### 404 (отдельный список)

- `/blog/akt-o-zalive-kvartiry`
- `/blog/kak-vzyskat-ushcherb-ot-zaliva`
- `/blog/dtp-bez-osago-u-vinovnika`
- `/services/ekspertiza-selskohozyaystvennoy-tehniki`
- `/services/ekspertiza-lkp-avtomobilya`
- `/services/ekspertiza-rulevoy-reyki`
- `/uslugi` (из старого списка; в новой шапке/подвале не используется)

Внешние ссылки (VK, Max, Яндекс.Карты) не проверялись на код — внешние.

## Часть Д. Блок цен на оценку авто

BAK **441970609** `BAK · Оценка авто · цены · 04.12` (99 Черновики, alias пуст, не опубликован). На **441363809** сразу после `106` 6510806601 («По документам оплата…») вставлены копии с витрины 441771709: `513` **6517563501**, `106` **6517565301**; якоря `kv-prices` / `kv-prices-note` на копиях. Порядок в DOM: после `6510806601` идут `6517563501`, `6517565301`.

Проверено 1440/360: 5 строк; 1440 — название x 140, цена x 1100 (справа), на одной линии; 360 — название y 2447, цена y 2500 (название над ценой), `scrollWidth` 360; ссылка «Рассчитать стоимость для своей машины» → `#chat`, `scrollY` 12189, чат один. Скриншоты `review/KV-2026-12-04-01/prices_page_1440.png`, `prices_page_360.png` (элементные, `513`).

## Скриншоты

- `review/KV-2026-12-04-01/base_1440.png`, `base_360.png` — образец;
- `home_1440.png`, `home_360.png` — главная с новой шапкой;
- `zaliv_360.png` — залив квартиры, 360;
- `prices_page_1440.png`, `prices_page_360.png` — блок цен.

## Вопросы и отклонения

1. **`/uslugi` — 404.** Адрес был в старом списке, страницы в проекте нет; в новой шапке/подвале не используется (там `/nezavisimaya-ekspertiza`, `/nezavisimaya-ocenka`, `/prices`).
2. **4 старые страницы с горизонтальным скроллом на 360** — старый контент (см. таблицу); шапка/подвал не причина.
3. **`/dlya-biznesa`** — в `page_list_v5.csv` нет дочерних строк с `parent=/dlya-biznesa`, поэтому блок `649` не ставился.
4. **Домашняя** — вопреки первоначальному решению «оставить постранично», пришлось перевести на общие шапку/подвал: на 360 ручная шапка перекрывала H1. BAK снят, проверено.
5. **Образец** `TPL · T2 базовая` опубликован как `/page441935509.html` (alias пуст, `nosearch`) только для скриншотов; если нужен непубличный — снять с публикации.
6. **Скриншоты full page**: фиксированная шапка при `fullPage` не попадает в кадр (артефакт Playwright), поэтому `home_1440/360` и `prices_page_*` сняты по видимой области/элементу; `base_*` и `zaliv_360` — полная страница с временным `position: static` для шапки.
7. **Не проверено:** поштучная проверка 1440/360 всех ~90 переопубликованных старых страниц (проверены 30 из списка); остальные — только переопубликованы.
