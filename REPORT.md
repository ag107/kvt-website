# REPORT

| Поле | Значение |
|---|---|
| Задача | `KV-2026-11-30-04` |
| Страница | `T2 · services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp · ДТП` |
| Ссылка | https://kv-techno.tilda.ws/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp-v2 |
| Pageid | `429078809` |
| Публикация | да, черновик переопубликован; живая страница ДТП не тронута |

## 1. CSS

- Правила из head страницы перенесены в `site_v2/sonnet/kv.css` с комментариями: `#rec6353374501` и `#rec6364768401` (`580`, радиусы 20/24), `#rec6364772001` (`649`, карточка статьи). Архив до правки — `_work/archive/kv_30.11-2.css`.
- Туда же добавлены правила блоков 13–17: карточки FAQ `#rec… .t232`, метка нормы `#rec6374430301 .t-card__title`, карточки «Смежных услуг» `#rec6374466301 .t649__textwrapper`.
- CSS дописан в «Настройки сайта → Пользовательские CSS-стили» (v1 в начале не тронут, проверено: `.t-input-group.t-input-group_pm`, `.uc-rounded-card`, правила цен и отзывов v1 на месте).
- **Head страницы 429078809 пуст** (проверено `get_head_code`: пустая строка, 0 символов).
- Переопубликованы все v2-страницы, **кроме `TPL · shared`**: `/menu`, `SYS · header`, `SYS · header · до A3`, `SYS · footer-plain`, `SYS · footer-chat`, `SYS · test`, `Copy of SYS · test`, все `SYS · витрина · …`, `SYS · витрина · кейсы`.

## 2. Блоки 13–17 (по порядку)

| № | Блок Tilda | recordid | Что это |
|---|---|---|---|
| 13.1 | `43` | 6374219401 | H2 «Частые вопросы» |
| 13.2 | `267` ×13 | 6374242001, 6374288801, 6374299701, 6374303201, 6374309201, 6374314401, 6374328201, 6374339301, 6374351201, 6374361601, 6374370401, 6374380101, 6374394501 | 13 вопросов и ответов, ответ в коде, закрыт до клика |
| 13.3 | `106` | 6374409301 | «Не нашли свой вопрос? Задайте его в чате — ответит эксперт.» |
| 13.4 | `1331` | 6374422301 | кнопка «Задать вопрос» → `#chat` |
| 14 | `650` | 6374430301 | «Что говорит закон», 4 карточки 2×2, метка нормы белой плашкой |
| 15 | `121` Alias | 6374447201 | `SHARED · отзывы` (6351401801) |
| 16.1 | `649` | 6374466301 | «Смежные услуги», 2 карточки-ссылки на заголовках |
| 16.2 | `106` | 6374520801 | ссылка «Все услуги по автомобилям» → `/ekspertiza-avtomobiley` |
| 17 | `43` | 6374535901 | SEO-текст: H2 + 4 абзаца открыто |

Тексты FAQ, закона, смежных и SEO — дословно из листа; жирный в ответах — `<strong>`, абзацы — отдельными `<p>`, точки-маркеры — символом «•» как в листе.

## 3. Проверки (1440 и 360)

- **H1 один**: «Независимая экспертиза и оценка ущерба автомобиля после ДТП».
- **Title / Description** — из листа, без изменений; Description лежит в `meta_descr` и `descr`. На живой странице `<meta name="description">` совпадает.
- **Чат один**: `#kvchat` в DOM ровно один; все кнопки «Узнать стоимость» и кнопки чата ведут на `#chat` (обложка, плашка, «Проверка по фото», «Начать с осмотра», «Задать вопрос», ME503 «Стоимость»).
- **FAQ**: 13 карточек, у всех 13 текст ответа есть в коде (проверено `get_record_html` и DOM: `.t232__text` с непустым текстом, скрыт до клика). Раскрытие по клику работает.
- **360**: `scrollWidth = 360`, вбок не листается; карточки FAQ/закона/смежных — 320 px (поля 20), текст ответов 16 px, метки 14 px; ничего не налезает.
- **1440**: `scrollWidth = 1440`; FAQ-карточка 1160 (140…1300), текст в колонке 8/12 (733 px); закон 2×2 по 560, смежные 2 по 560; левые края совпадают.
- **Блок 15** — Alias на оригинал `SHARED · отзывы` 6351401801; звёзды и аватар отображаются.
- Скриншоты: `review/KV-2026-11-30-04/dtp_1440.png` и `dtp_360.png` — от FAQ до подвала (загружены в `ag107/kvt-website` через `gh-upload.sh`).

### Ссылки (статусы, `https://kv-techno.tilda.ws/…`)

**200**: `/about-company`, `/about-company#diploms`, `/about-company#otzyvy`, `/cases`, `/blog`, `/garantii`, `/contact`, `/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp`, `/services/ocenka-ushcherba-avtomobilya`, `/services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta`, `/services/ocenka-rynochnoj-stoimosti-avtomobilya`, `/ekspertiza-avtomobiley`, `/services/ekspertiza-zaliva-kvartiry`, `/ocenka-dlya-nasledstva`, `/ocenka-dlya-suda`, `/ocenka-gruzovyh-avtomobiley`, `/ekspertiza-spectehniki`, `/ocenka-oborudovaniya`, `/avtoyuristy`, `/strahovye-spory`, `/spory-s-avtoservisom`, `/prices`, `/ekspertiza-tehniki`, `/ekspertiza-oborudovaniya`, `/ocenka-ushcherba`, `/ocenka-transporta`, `/avtotehnicheskaya-ekspertiza`, `/blog/malo-vyplatili-po-osago`, `/nezavisimaya-ekspertiza`, `/nezavisimaya-ocenka`, `/jobs`, `/policy`, `/policy#cookie`, `/menu`; внешние: Google Drive PDF, `yandex.ru/maps`, `vk.ru`, `max.ru` — 200.

**404** (все — старые адреса из шапки/подвала и `page_list_v5.csv`, страницы ещё не созданы; **ни один 404 не относится к ссылкам блоков 13–17**, новые ссылки все 200):
`/services/ocenka-utraty-tovarnoy-stoimosti`, `/blog/akt-o-zalive-kvartiry`, `/blog/kak-vzyskat-ushcherb-ot-zaliva`, `/services/ocenka-nedvizhimosti-dlya-suda`, `/services/ocenka-nedvizhimosti-dlya-nasledstva`, `/services/ocenka-avtomobilya-dlya-nasledstva`, `/services/ocenka-akciy-i-doley-dlya-nasledstva`, `/services/ocenka-oruzhiya-dlya-nasledstva`, `/ekspertiza-dlya-suda`, `/services/recenzii-na-ekspertizy`, `/services/recenziya-na-ocenku`, `/services/ekspertiza-selskohozyaystvennoy-tehniki`, `/services/ocenka-imushchestva-pri-bankrotstve`, `/dlya-biznesa`, `/services/trasologicheskaya-ekspertiza`, `/services/ekspertiza-lkp-avtomobilya`, `/services/ekspertiza-dvigatelya`, `/services/ekspertiza-akpp`, `/services/ekspertiza-rulevoy-reyki`, `/blog/dtp-bez-osago-u-vinovnika`.

## 4. Что меняла на весь сайт

- `kv.css` (файл + «Пользовательские CSS-стили»): перенос правил страницы из head и новые правила блоков 13–17.
- Переопубликованы все v2-страницы, кроме `TPL · shared`.
- `TPL · shared`, `SYS · …`-контент, живая страница ДТП, `/menu`, шапка и подвал — не менялись.

## 5. Вопросы

Нет. Известные 404 — старые адреса шапки/подвала, ждут создания страниц (не ссылки этой задачи).
