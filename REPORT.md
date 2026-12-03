# REPORT · KV-2026-12-03-11

**Статус:** выполнено, ждёт приёмки. **Дата:** 03.12.2026, 02:57.
**Страница:** ДТП v2 `429078809` → рабочий адрес `/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp`; кейсы — шаблон `438809609`; шаблон страницы `438973509` `KV · T2 Услуга`.

## Итог

- **Часть А:** в Zero Block `6478925501` в H2 поставлен неразрывный пробел между «по» и «фото»; на 360 строки «Проверка» / «по фото», пара не рвётся.
- **Часть Б:** на странице не было якоря `chat` — все `#chat` только меняли hash. Якорь добавлен на Alias-блок `6353378901`; после правки все видимые `#chat` реальными кликами прокручивают к чату на 1440 и 360. Остальные ссылки проверены по DOM и коду ответа; исправлять нечего, кроме шаблона кейса (часть В).
- **Часть В:** адрес переключён. v2 (`429078809`) опубликована на рабочем адресе, H1/Title/Description — из листа; v1 (`48948579`) переименована в `OLD · ДТП v1 · 03.12`, получила `…-posle-dtp-v1-old`, снята с публикации и не удалена. BAK обеих сняты до переключения. Кейсы открываются, «← Назад» и кнопка ведут на рабочий адрес. Шаблон `KV · T2 Услуга` сохранён.

## Часть А. «Проверка по фото»

- Блок: Zero Block **`6478925501`**, элемент H2 `1796260933942000003`.
- Было: `Проверка по фото` (обычный пробел). Стало: `Проверка по\u00a0фото` — проверено по DOM: код символа **160**.
- 360: слова легли «Проверка» / «по фото»; Range пары «по фото» — один прямоугольник, `top 7306`, высота 30 px (перенос целиком, не по словам).
- Слова не менялись.

## Часть Б. Кнопки и ссылки

### Что исправлено

1. **Якорь `chat` (главная правка).** На опубликованной странице элемента с id `chat` не было (только `#kvchat` и `#kvchat-fab`): клик по `#chat` ставил hash, но `scrollY` оставался `0`. Якорь оригинала `6185157701` при Alias не переносился. На Alias-блок **`6353378901`** (оригинал `6185157701`, блок `43`) добавлен `rec_anchor=chat`; в DOM появился `rec6185157701_chat`. Опубликовано. После правки реальные клики прокручивают к чату, чат открыт с приветствием «Здравствуйте! Что случилось?».
2. **Ссылки шаблона кейса `438809609`** — см. часть В.
3. **Карточки кейсов** после смены alias перестроились сами: `/services/…-posle-dtp-v2/tpost/…` → `/services/…-posle-dtp/tpost/…`; ссылок на `-v2` на странице больше нет.
4. **Снят noindex черновика.** У `429078809` было `nosearch=on` → `<meta name="robots" content="noindex">`; у живой v1 `nosearch` был пуст. После переключения `nosearch` снят, страница переопубликована; `<meta name="robots">` на рабочем адресе отсутствует (200).

### Кнопки и ссылки содержания (1440 и 360)

| Раздел / элемент | Адрес | Результат 1440 | Результат 360 |
|---|---|---|---|
| 1. Первый экран · «Узнать стоимость» | `#chat` | клик: `scrollY 13303`, чат сверху 241, ширина 1160, приветствие | клик: `scrollY 17911`, чат 240, ширина 312 |
| 1. Первый экран · «Сначала показать фото эксперту» | `#chat` | то же | то же |
| 4. Плашка · «Узнать стоимость для своей машины» | `#chat` | то же | то же |
| 4. Плашка · слово «Цены» | `/prices` | 200 | 200 |
| 8. «Проверка по фото» · «Показать фото эксперту» | `#chat` | то же | то же |
| 9. «Начать с осмотра» | `#chat` | то же | то же |
| 10. Карточка статьи | `/blog/malo-vyplatili-po-osago` | 200 | 200 |
| 11а. Карточка 1 (Lexus) | `https://kv-techno.ru/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp/tpost/i47hfhanb1-…` | 200 | 200 |
| 11а. Карточка 2 (KIA) | `https://kv-techno.ru/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp/tpost/pughosnfx1-…` | 200 | 200 |
| 11а. Карточка 3 (Chevrolet) | `https://kv-techno.ru/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp/tpost/2j9b1neks1-…` | 200 | 200 |
| 13. Частые вопросы · «Задать вопрос» | `#chat` | то же | то же |
| 16. «Качество ремонта» | `/services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta` | 200 | 200 |
| 16. «Ущерб без ДТП» | `/services/ocenka-ushcherba-avtomobilya` | 200 | 200 |
| 16. «Все услуги по автомобилям» | `/ekspertiza-avtomobiley` | 200 | 200 |

Все 8 видимых `#chat` на 1440 и 7 видимых + «Стоимость» в мобильной полосе на 360 проверены **реальными кликами**: каждый прокручивает к чату, приветствие на месте, `scrollWidth` 1440 / 360, чат 1160 / 312 px.

### Шапка, подвал, Alias-блоки — существующие адреса (200)

`/`, `/about-company`, `/about-company#diploms`, `/about-company#otzyvy`, `/contact`, `/prices`, `/menu`, `/jobs`, `/policy`, `/policy#cookie`, `/nezavisimaya-ekspertiza`, `/nezavisimaya-ocenka`, `/ocenka-ushcherba`, `/ocenka-dlya-nasledstva`, `/ocenka-dlya-suda`, `/ocenka-transporta`, `/ocenka-gruzovyh-avtomobiley`, `/ocenka-oborudovaniya`, `/ekspertiza-avtomobiley`, `/ekspertiza-tehniki`, `/ekspertiza-oborudovaniya`, `/ekspertiza-spectehniki`, `/avtotehnicheskaya-ekspertiza`, `/avtoyuristy`, `/strahovye-spory`, `/spory-s-avtoservisom`, `/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp`, `/services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta`, `/services/ocenka-ushcherba-avtomobilya`, `/services/ocenka-rynochnoj-stoimosti-avtomobilya`, `/services/ekspertiza-zaliva-kvartiry`, `/blog`, `/blog/malo-vyplatili-po-osago`, `/cases`, `/garantii` — 200.

Адреса шапки/подвала, которые дали 404, перечислены ниже отдельным списком.

- `/cases`, `/blog`, `/garantii`, `/jobs`, `/menu`, `/policy` отдают 200, но в `page_list_v5.csv` их нет. Не трогал (в задании прямо сказано не трогать `/cases`).
- `tel:`, `mailto:`, Яндекс.Карты, VK, MAX, Google Drive — внешние/служебные, без изменений.

### 404 — страницы, которых ещё нет (допустимо)

1. `/ekspertiza-dlya-suda` — CSV: «Нет на сайте / Создать».
2. `/services/ocenka-utraty-tovarnoy-stoimosti` — «Создать».
3. `/services/trasologicheskaya-ekspertiza` — «Создать».
4. `/services/ekspertiza-lkp-avtomobilya` — «Перенести адрес (301)».
5. `/services/ekspertiza-dvigatelya` — «Создать».
6. `/services/ekspertiza-akpp` — «Создать».
7. `/services/ekspertiza-rulevoy-reyki` — «Перенести адрес (301)».
8. `/services/recenzii-na-ekspertizy` — «Нет на сайте», решения «Оставить адрес».
9. `/services/ekspertiza-selskohozyaystvennoy-tehniki` — «Перенести адрес (301)».
10. `/services/ocenka-nedvizhimosti-dlya-suda` — «Создать».
11. `/services/ocenka-imushchestva-pri-bankrotstve` — «Создать».
12. `/services/ocenka-avtomobilya-dlya-nasledstva` — «Создать».
13. `/services/ocenka-akciy-i-doley-dlya-nasledstva` — «Создать».
14. `/services/ocenka-nedvizhimosti-dlya-nasledstva` — «Создать».
15. `/services/ocenka-oruzhiya-dlya-nasledstva` — «Создать».
16. `/blog/dtp-bez-osago-u-vinovnika` — «Создать».
17. `/blog/kak-vzyskat-ushcherb-ot-zaliva` — «Создать».
18. `/blog/akt-o-zalive-kvartiry` — «Создать».
19. `/dlya-biznesa` — «Создать».
20. `/services/recenziya-na-ocenku` — «Создать».

### Ссылки на `-v2` до переключения

Были только в карточках кейсов — блок `3281` **`6476652301`**, 3 ссылки `https://kv-techno.ru/services/…-posle-dtp-v2/tpost/…`. После смены alias страница отрендерилась с новым путём; на странице `-v2` — 0 (проверено на `kv-techno.tilda.ws` и `kv-techno.ru`).

## Часть В. Переключение адреса

### v1 (старая страница)

- pageid **`48948579`**, исходное имя: «Независимая экспертиза автомобиля после ДТП в Москве для суда со страховой компанией и виновников ДТП, оценка ущерба».
- Папка: **`361701`** (в ней лежат v1-страницы услуг; имя папки MCP не отдаёт — листинга папок нет).
- Сейчас: имя **`OLD · ДТП v1 · 03.12`**, alias **`/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp-v1-old`**, **не опубликована**, **не удалена**.

### BAK до переключения

- **`438972109`** — `BAK · ДТП v1 · 03.12`, копия `48948579`, папка `99 Черновики` (`10259109`), не опубликована, alias пуст.
- **`438972309`** — `BAK · ДТП v2 · 03.12`, копия `429078809`, папка `99 Черновики`, не опубликована, alias пуст. Снята после правок части А и якоря чата — это состояние черновика перед переключением.

### v2 (рабочая страница)

- pageid **`429078809`**, имя `T2 · services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp · ДТП`.
- Alias: **`/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp`**, опубликована; `nosearch` снят (см. «Что исправлено», п. 4).
- H1: «Независимая экспертиза и оценка ущерба автомобиля после ДТП» — из листа, дословно.
- Title: «Независимая экспертиза автомобиля после ДТП в Москве — оценка ущерба по ОСАГО и по рынку» — из листа.
- Description: «Независимый эксперт осмотрит машину после аварии и посчитает ущерб по ОСАГО и по рынку. Выезд и осмотр — 6 000 ₽, в пределах МКАД выезд входит в стоимость.» — из листа.
- Папка: оставлена `99 Черновики` (`10259109`). Папки с рабочими страницами услуг v2 нет: `02 Услуги` (`10258609`) существует, но в списке страниц нет ни одной с ней. По заданию — оставил и пишу (вопрос ниже).

### Кейсы и шаблон

- `/tpost/<uid>` → **301** → `/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp/tpost/<uid>-…` → **200** на `kv-techno.tilda.ws` и `kv-techno.ru` (все 3 поста).
- Шаблон **`438809609`**: «← Назад» → `/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp` (запасной адрес; `history.back()` при referrer с kv-techno сохранён), кнопка «Узнать стоимость» → `/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp#chat`. Опубликован. Проверено: «← Назад» открывает ДТП, кнопка — ДТП + `#chat`, чат виден с приветствием.
- На всех трёх страницах кейсов ссылок на `-v2` нет.

### Проверки после переключения

- `https://kv-techno.tilda.ws/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp` — **200**, новый H1.
- `https://kv-techno.ru/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp` — **200**, новый H1.
- `…-posle-dtp-v2` — **404** на обоих доменах. Редиректы не добавлял.
- `…-posle-dtp-v1-old` — **404** на обоих доменах (страница снята с публикации).
- Ссылки на `-v2` на странице — **0**; шапка и подвал не содержат `-v2`.
- `<meta name="robots" content="noindex">` на рабочем адресе **нет** (noindex черновика снят; у v1 индексирование было включено).
- `#chat` повторно проверены на рабочем адресе: 1440 — 8/8, 360 — 7/7 + мобильная полоса; на `kv-techno.ru` клик по кнопке первого экрана прокручивает к чату (`scrollY 13303`, чат 1160, приветствие).
- `scrollWidth`: 1440 и 360.

### Шаблон страницы

- **`438973509`** — `KV · T2 Услуга`, `is_tpl=y`, папка `00 Система` (`10254309`), не опубликован, alias пуст. Снят с рабочей страницы `429078809` после всех правок.

## Скриншоты

- `review/KV-2026-12-03-11/dtp_1440.png` — первый экран рабочего адреса, 1440×900.
- `review/KV-2026-12-03-11/dtp_360.png` — первый экран, 360×800.
- `review/KV-2026-12-03-11/photo_check_360.png` — блок «Проверка по фото», 360×651.
- Загружены: `https://raw.githubusercontent.com/ag107/kvt-website/main/review/KV-2026-12-03-11/dtp_1440.png`, `…/dtp_360.png`, `…/photo_check_360.png` (все 200).

## Не сделано / вопросы

1. **Папка рабочей страницы.** `429078809` осталась в `99 Черновики` — папки с рабочими v2-услугами нет; `02 Услуги` (`10258609`) пуста. Переложить в `02 Услуги`?
2. **Карточки кейсов отдают абсолютный адрес** `https://kv-techno.ru/...` (так рендерит блок `3281` по ленте; поля для относительной ссылки в MCP нет). Путь после переключения правильный, `-v2` нет. Правку не делал.
3. `/cases`, `/blog`, `/garantii`, `/jobs`, `/menu`, `/policy` — 200, но отсутствуют в `page_list_v5.csv`; оставлены как есть.

## Не трогал

Домены, редиректы и настройки проекта; старую ленту `841268923011` и `/cases`; другие страницы v1; чат (ядро и надстройку); `kv-v2`; `TASK.md`, `ARCHITECT.md`, `build/*.md`.
