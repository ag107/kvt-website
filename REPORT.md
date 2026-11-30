# REPORT — KV-2026-11-30-01

| Поле | Значение |
|---|---|
| ID задачи | `KV-2026-11-30-01` |
| Статус | **выполнено** |
| Дата | 2026-11-30, 01:08 |
| Исполнитель | Zed + Tilda MCP |

**Проверка:** https://kv-techno.tilda.ws/page415257409.html (`SYS · test`, pageid **415257409**), опубликована.
Оба блока на странице — Alias на `TPL · shared`; сама `TPL · shared` (415637809) в этой сессии **переопубликована** (см. §7).

## 1. Звёзды и аватар в отзывах

### 1.1. Исходные правила v1 (дословно)

Найдены в «Настройки сайта» → «Пользовательские CSS-стили» (`get_project_css_code`), раздел v1. Head страницы **103126236** пуст (`get_head_code`), T123 на ней нет — правила только в общем CSS.

```css
/* Отзывы размер круга #rec1670115571 */
.uc-testimonials .t1186__card_circle .t1186__bgimg {
  max-width: 60px;
  max-height: 60px;
  min-height: 60px;
}

/* Рейтинг в отзывах #rec1670115571 */

.uc-testimonials .t-text-clamp__inner::before {
content: "";
  width: 84px;
  height: 16px;
  display: flex;
  background-image: url("https://static.tildacdn.com/tild3530-6664-4939-b932-333730396631/star.svg");
  background-position: center center;
  position: relative;
  margin-bottom: 7px;
  background-size: 20%;
}
```

В v1 это работало через класс `uc-testimonials` на блоке: в опубликованном HTML v1 у `#rec1679497331` стоит `class="r t-rec … uc-testimonials"`. У копии в v2 в записи есть `data-custom-class="uc-testimonials"`, но в опубликованном HTML класса нет — поэтому правила v1 к `#rec6351401801` не применялись.

### 1.2. Новые правила (в `kv.css`)

```css
/* uc-kv-shared-reviews · 1186 · аватар как в v1: круг 60 px (шаблон даёт 100, на телефоне 50) · 30.11 */
#rec6351401801 .t1186__card_circle .t1186__bgimg { max-width: 60px; max-height: 60px; min-height: 60px; }

/* uc-kv-shared-reviews · 1186 · звёзды над текстом отзыва как в v1 (::before у .t-text-clamp__inner,
   84×16, пять звёзд по 16 px); в v1 фоновая star.svg цвета #FFCC00, янтарь #FCA311 даём маской · 30.11 */
#rec6351401801 .t-text-clamp__inner::before {
  content: "";
  display: block;
  width: 84px;
  height: 16px;
  margin-bottom: 7px;
  background-color: #FCA311;
  -webkit-mask-image: url("https://static.tildacdn.com/tild3530-6664-4939-b932-333730396631/star.svg");
  mask-image: url("https://static.tildacdn.com/tild3530-6664-4939-b932-333730396631/star.svg");
  -webkit-mask-size: 20%;
  mask-size: 20%;
  -webkit-mask-position: center center;
  mask-position: center center;
  -webkit-mask-repeat: repeat;
  mask-repeat: repeat;
}
```

Почему маска: `star.svg` залит цветом `#FFCC00`, а задан `#FCA311`; маска берёт форму звезды из того же файла и красит её нужным цветом.

Проверено в браузере на `SYS · test`: `::before` — `84px`, фон `rgb(252, 163, 17)`, `mask-image` — та же `star.svg`; аватар — `max-width/height/min-height: 60px` на 1440 и 360.

## 2. Число отзывов

`bdescr` блока 6351401801: было «78 отзывов • 106 оценок», стало «**80 отзывов · 108 оценок**». Цифра 5.0 и оформление (крупный рейтинг, ссылки на Яндекс Карты) оставлены как были; ничего не проверял и не искал (решение 37).

В браузере текст рейтинга: «КВ-Техно / 5.0 / 80 отзывов · 108 оценок».

## 3. Цитата эксперта

В блоке `544` один rich-text (`text`) на факты, цитату и ссылку, отдельных полей нет. Поэтому цитата обёрнута в `<em>` (слова не менялись), а вид задан CSS:

```css
/* uc-kv-shared-expert · 544 · должность: цвет #666F81 (шаблон рисует #666) · 30.11 */
#rec6351401701 .t544__descr { color: #666F81; }

/* uc-kv-shared-expert · 544 · факты над цитатой: Manrope 14 #666F81; в блоке один стиль
   на весь rich text, поэтому факты и цитата разводятся CSS; селектор глубже, чем инлайн-стиль блока · 30.11 */
#rec6351401701 .t544 .t544__text { font-family: Manrope, sans-serif; font-size: 14px; line-height: 1.5; color: #666F81; }

/* uc-kv-shared-expert · 544 · цитата: курсив, слева полоса #FCA311 3 px с отступом 20 px,
   Manrope 18 #14213D, на 360 — 16; цитата в rich text обёрнута в тег em · 30.11 */
#rec6351401701 .t544 .t544__text em { display: inline-block; vertical-align: top; border-left: 3px solid #FCA311; padding-left: 20px; font-family: Manrope, sans-serif; font-style: italic; font-size: 18px; line-height: 1.45; color: #14213D; }
@media screen and (max-width: 640px) {
  #rec6351401701 .t544 .t544__text em { font-size: 16px; }
}
```

Селектор `#rec… .t544 .t544__text` (не `#rec… .t544__text`) взят потому, что у блока есть собственный `<style>` с `#rec6351401701 .t544__text{font-size:…16px}` той же специфичности и он идёт позже; более глубокий селектор даёт 14 px.

Проверено в браузере: 1440 — факты `14px` `rgb(102,111,129)`, цитата `18px/italic`, полоса `3px rgb(252,163,17)`, `padding-left 20px`; 360 — цитата `16px`; должность `rgb(102,111,129)`. Текст цитаты не изменён.

## 4. `№ 4126`

В фактах эксперта поставлено `№&nbsp;4126` (неразрывный пробел). На 360 «№ 4126» не рвётся (видно на `expert_360.png`).

## 5. Серая точка справа от рейтинга на 360

Это служебный элемент слайдера отзывов `.t1186__scroll-icon-wrapper` (анимированный серый кружок-подсказка), в шаблоне он показывается ≤960 px. Скрыт:

```css
/* uc-kv-shared-reviews · 1186 · серая точка-подсказка листания справа от рейтинга на телефоне
   не нужна (Шеф 30.11) · 30.11 */
#rec6351401801 .t1186__scroll-icon-wrapper { display: none; }
```

Проверено: `display: none` на 360 и 1440; на `reviews_360.png` точки нет.

## 6. Копия `kv.css`

- Перед правкой: `_work/archive/kv_30.11.css` (копия `site_v2/sonnet/kv.css`).
- `site_v2/sonnet/kv.css` дополнен блоком 30.11 (7 новых правил).
- В Tilda: «Настройки сайта» → «Пользовательские CSS-стили» — v1-часть оставлена дословно, KV-часть заменена целиком.
- Сверка: скачал опубликованный `https://kv-techno.tilda.ws/custom.css` и сравнил часть после маркера `/* ===== КВ-Техно v2 · kv.css … */` с `kv.css` — **difflib: 0 различий**.

## 7. Публикации

Опубликованы (после правки CSS и блоков): `SYS · test` 415257409, `TPL · shared` 415637809, `SYS · footer-plain` 415637609, `SYS · footer-chat` 415637709, `SYS · header` 418694209, `/menu` 418859509, `SYS · витрина · кейсы` 428142609 и витрины блоков 417535609, 418401309, 418817209, 418821509, 418833109, 418833209, 418833309, 418863709, 420509409, 421913709, 423707709, 423707809.

## 8. Копия `BAK`

Страница **429066709**, имя `BAK · TPL · shared · 30.11`, папка `90 v1 Архив` (10259009), `nosearch`, `noheader`/`nofooter`, комментарий «Копия ДО правки: эксперт 544 и отзывы 1186 (задача KV-2026-11-30-01). Не публиковать». Снята `duplicate_page(415637809)` до правок; не опубликована.

## 9. Скриншоты (`review/KV-2026-11-30-01/`)

| Файл | Что |
|---|---|
| `expert_1440.png` | блок эксперта `#rec6351401701`, 1440 |
| `expert_360.png` | блок эксперта `#rec6351401701`, 360 |
| `reviews_1440.png` | блок отзывов `#rec6351401801`, 1440 |
| `reviews_360.png` | блок отзывов `#rec6351401801`, 360 |

## 10. Проверки вида

- 1440: `document.documentElement.scrollWidth` = **1440**; 360: **360** — страница вбок не листается.
- Текст от 14 px: факты эксперта 14, должность 14, цитата 18/16.
- Ничего не налезает: цитата на 360 укладывается в 320 px контента (`left 20`, `right 340`).

## 11. Что не сделано / вопросы

- В Tilda MCP нет удаления страницы, поэтому старые копии `BAK · TPL · shared · 29.11`, `29.11-2`, `29.11-3` остаются; сейчас 4 копии. Удалить лишние может Шеф в интерфейсе.
- В отзыве «Дмитрий М.» (lid `1765815149172`) нет аватара — так было в исходном блоке; контент не менял.
