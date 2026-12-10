# Карточки «Все услуги» на страницах разделов

Статус: утверждено Шефом 10.12 («да» на блок «Все услуги раздела»; «Ок» на план по карте сайта). Источник адресов — `page_list_v5.csv`, карта сайта 10.12.

## Как устроено

- Зачем: пункт меню «Все услуги» ведёт на страницу раздела, а там нет ссылок на услуги (карта сайта: 33 услуги без ссылки со своего раздела, 6 услуг без единой ссылки).
- Вид (Шеф 10.12, замена `649` → в стиле новой главной): блок `650`, как карточки главной v5 (`U1_home_v5.md`): фон блока `#F4F5F7`, карточки белые, радиус 20, **полоса сверху** `#FCA311`, без рамки и тени. Заголовок карточки — шрифтом заголовков, строка — Manrope 16, вторичный цвет. Вся карточка — ссылка.
- Наведение (Шеф 10.12, «активными при наведении»): карточка поднимается на 2 px, появляется мягкая тень `0 8px 24px rgba(20,33,61,.08)`, курсор — рука, переход 0,2 с; на телефоне эффекта нет. Только настройками блока (Шеф 10.12): нет у `650` — взять блок карточек, который умеет это настройками (каталог, база блоков, витрина).
- Раскладка: 3 в ряд на 1440, 2 — на 960–1199, 1 — на 360. Ширина — 12 колонок.
- Отступы (§6): сверху 60 (телефон 40); **снизу 90 (телефон 60)** — следующий блок белый, фон другой, карточки не должны лежать на краю серого фона. Описание под H2 — пустое (никакого текста шаблона).
- Место: сразу после hero. Это главная задача страницы раздела — показать, что в нём есть.
- Блок на каждой странице свой (наборы разные), Alias не нужен.
- Заголовок блока H2 — в каждом разделе ниже.
- Карточка: **Заголовок** — строка → адрес.

---

## /nezavisimaya-ekspertiza — H2: Виды экспертизы
- **Экспертиза автомобиля** — после ДТП, ремонта, ущерба без ДТП → `/ekspertiza-avtomobiley`
- **Экспертиза для суда** — заключение к иску, трасология → `/ekspertiza-dlya-suda`
- **Грузовики и спецтехника** — ущерб, ремонт, поломки → `/ekspertiza-tehniki`
- **Оборудование** — поломка, брак, причина отказа → `/ekspertiza-oborudovaniya`
- **Залив квартиры** — ущерб отделке, мебели и технике → `/services/ekspertiza-zaliva-kvartiry`
- **Рецензия на экспертизу** — проверим чужое заключение → `/services/recenzii-na-ekspertizy`

## /nezavisimaya-ocenka — H2: Виды оценки
- **Ущерб** — машина, квартира, утрата стоимости → `/ocenka-ushcherba`
- **Транспорт** — рыночная стоимость авто, мото, грузовиков → `/ocenka-transporta`
- **Для суда** — раздел имущества, иск, банкротство → `/ocenka-dlya-suda`
- **Для наследства** — отчёт для нотариуса → `/ocenka-dlya-nasledstva`
- **Оборудование и станки** — для баланса, продажи, залога → `/ocenka-oborudovaniya`
- **Рецензия на оценку** — проверим чужой отчёт → `/services/recenziya-na-ocenku`

## /ekspertiza-avtomobiley — H2: Экспертиза автомобиля
- **После ДТП** — ущерб по ОСАГО и по рынку → `/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp`
- **Ущерб без ДТП** — дерево, яма, снег с крыши → `/services/ocenka-ushcherba-avtomobilya`
- **Качество ремонта** — сервис сделал плохо → `/services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta`
- **Покраска кузова** — толщина и качество ЛКП → `/services/ekspertiza-lkp-avtomobilya`
- **Двигатель** — причина поломки → `/services/ekspertiza-dvigatelya`
- **Коробка передач** — АКПП, МКПП, робот → `/services/ekspertiza-akpp`
- **Рулевая рейка** — стук, люфт, течь → `/services/ekspertiza-rulevoy-reyki`
- **Квадроцикл** — ущерб и ремонт → `/services/ekspertiza-kvadrocikla`
- **Для суда** — заключение к иску → `/services/ekspertiza-avtomobilya-dlya-suda`

## /ocenka-ushcherba — H2: Оценка ущерба
- **После ДТП** — ущерб по ОСАГО и по рынку → `/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp`
- **Машина без ДТП** — дерево, яма, снег с крыши → `/services/ocenka-ushcherba-avtomobilya`
- **Утрата товарной стоимости** — сколько машина потеряла в цене → `/services/ocenka-utraty-tovarnoy-stoimosti`
- **Залив квартиры** — ущерб отделке, мебели и технике → `/services/ekspertiza-zaliva-kvartiry`

## /ekspertiza-dlya-suda — H2: Экспертиза для суда
- **Автомобиль** — заключение к иску о ремонте → `/services/ekspertiza-avtomobilya-dlya-suda`
- **Автотехническая** — как произошло ДТП → `/avtotehnicheskaya-ekspertiza`
- **Трасологическая** — откуда повреждения → `/services/trasologicheskaya-ekspertiza`
- **Рецензия на экспертизу** — проверим чужое заключение → `/services/recenzii-na-ekspertizy`

## /ocenka-dlya-suda — H2: Оценка для суда
- **Автомобиль** — раздел имущества, иск → `/services/ocenka-avtomobilya-dlya-suda`
- **Квартира, дом, доля** — раздел имущества, иск → `/services/ocenka-nedvizhimosti-dlya-suda`
- **Банкротство** — имущество должника → `/services/ocenka-imushchestva-pri-bankrotstve`
- **Рецензия на оценку** — проверим чужой отчёт → `/services/recenziya-na-ocenku`

## /ekspertiza-tehniki — H2: Грузовики и техника
- **Спецтехника** — экскаваторы, погрузчики, краны → `/ekspertiza-spectehniki`
- **Грузовики и автобусы** — ущерб, ремонт, оценка → `/ocenka-gruzovyh-avtomobiley`
- **Тракторы** — ущерб и поломки → `/services/ekspertiza-traktora`
- **Сельхозтехника** — комбайны, навесное, прицепное → `/services/ekspertiza-selskohozyaystvennoy-tehniki`
- **Строительная техника** — оценка для продажи и баланса → `/services/ocenka-stroitelnoy-tehniki`
- **Оборудование** — поломка, брак, причина отказа → `/ekspertiza-oborudovaniya`

## /ocenka-oborudovaniya — H2: Оборудование и станки
- **Экспертиза оборудования** — поломка, брак, причина отказа → `/ekspertiza-oborudovaniya`
- **Оценка станков** — для баланса, продажи, залога → `/services/otsenka-stankov`
- **Строительная техника** — оценка для продажи и баланса → `/services/ocenka-stroitelnoy-tehniki`

## /ocenka-transporta — H2: Оценка транспорта
- **Автомобиль** — рыночная стоимость → `/services/ocenka-rynochnoj-stoimosti-avtomobilya`
- **Мотоцикл** — рыночная стоимость → `/services/ocenka-motocikla`
- **Грузовики и автобусы** — рыночная стоимость → `/ocenka-gruzovyh-avtomobiley`
- **Строительная техника** — рыночная стоимость → `/services/ocenka-stroitelnoy-tehniki`

## /ocenka-dlya-nasledstva — H2: Оценка для наследства
- **Автомобиль** — отчёт для нотариуса → `/services/ocenka-avtomobilya-dlya-nasledstva`
- **Квартира, дом** — отчёт для нотариуса → `/services/ocenka-nedvizhimosti-dlya-nasledstva`
- **Акции и доли** — отчёт для нотариуса → `/services/ocenka-akciy-i-doley-dlya-nasledstva`
- **Оружие** — отчёт для нотариуса → `/services/ocenka-oruzhiya-dlya-nasledstva`

## /avtoyuristy — H2: Чем помогают юристы
- **Страховые споры** — ОСАГО, КАСКО, доплата → `/strahovye-spory`
- **Спор с автосервисом** — претензия, возврат денег, суд → `/spory-s-avtoservisom`
- **Экспертиза после ДТП** — основа для претензии и иска → `/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp`

## /dlya-biznesa — H2: Услуги для компаний
- **Грузовики и автобусы** — ущерб, ремонт, оценка → `/ocenka-gruzovyh-avtomobiley`
- **Спецтехника** — экскаваторы, погрузчики, краны → `/ekspertiza-spectehniki`
- **Сельхозтехника** — комбайны, тракторы, навесное → `/services/ekspertiza-selskohozyaystvennoy-tehniki`
- **Оборудование и станки** — экспертиза и оценка → `/ocenka-oborudovaniya`
- **Банкротство** — оценка имущества должника → `/services/ocenka-imushchestva-pri-bankrotstve`
- **Залив офиса или склада** — ущерб отделке и имуществу → `/services/ekspertiza-zaliva-kvartiry`

---

## Главная — две карточки в текущий блок

Блок карточек главной `6551283501` (`131`, HTML). Ремонт и залив **оставить** (Шеф 10.12: трафик). Добавить по формату соседних карточек («Заголовок. Строка»):
- **Юристы.** Претензия, суд с виновником, спор со страховой и автосервисом → `/avtoyuristy`
- **Грузовики и спецтехника.** Ущерб, качество ремонта, оценка для продажи и баланса → `/ekspertiza-tehniki`

Куда в блоке: юристы — рядом с карточкой «После ДТП»; техника — в группу «Компаниям и ИП». Если сетка блока ломается от лишних карточек — стоп, вопрос Шефу.
