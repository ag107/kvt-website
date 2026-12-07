# Изображения для главной v5 — промпты (07.12)

Нужны только вырезки объектов: плитки первого экрана, шапки разделов, виды техники. Статьи, иконки, люди и кейсы — не здесь (у людей и кейсов реальные фото).

Шапки разделов берут ту же картинку, что плитка объекта, — отдельно их не генерировать.

## Стиль — как у нынешних `media/kv-kind-*.jpg`

Фотореалистичный 3D-рендер, один объект, **строго сбоку, капотом вправо**, на чисто белом фоне, мягкий студийный свет, мягкая тень под колёсами. Цвета — как у настоящей техники (стройтехника жёлтая, трактор зелёный), без брендов.

**Правила набора**, чтобы картинки выглядели одной серией:
- один ракурс (профиль, вправо) и один свет у всех;
- объект целиком в кадре, по центру, поля примерно 8 % по краям;
- без логотипов, надписей, номеров, людей;
- формат 3:2, 1536×1024; потом фон убрать, сохранить PNG;
- сначала сгенерировать **Такси**, сохранить как стиль (или seed) и остальные делать от него.

Лицензия: генерировать только на тарифе, где картинки можно использовать на коммерческом сайте.

## Общая часть промпта (добавлять к каждому)

> photorealistic 3D render, generic unbranded vehicle, strict side profile view facing right, isolated on pure white background, soft even studio lighting, soft contact shadow under the wheels, realistic materials, clean and new condition, entire object in frame, centered with margins, no logos, no brand badges, no text, no license plate, no people, product catalog style

Для оборудования и недвижимости в общей части замените `generic unbranded vehicle, strict side profile view facing right, … under the wheels` на `generic unbranded object, three-quarter front view, … under the object`.

## Что генерировать

### Новые (10)

| Файл | Где | Промпт (начало) |
|---|---|---|
| `kv-kind-taxi.png` | Коммерческий · Такси | a yellow mid-size sedan taxi with a blank roof taxi light and a black-and-white checker stripe along the side |
| `kv-kind-gruzovik.png` | Коммерческий · Грузовики свыше 3,5 т | a medium-duty two-axle box truck with a white rectangular cargo box and a dark blue cab |
| `kv-kind-pricep.png` | Коммерческий · Прицепы и полуприцепы | a standalone semi-trailer with grey curtain sides, three axles, landing legs down, no tractor unit |
| `kv-kind-dorozhnaya.png` | Спецтехника · Строительная и дорожная | a yellow tandem road roller compactor with two smooth steel drums |
| `kv-kind-pogruzchik.png` | Спецтехника · Погрузчики | a yellow forklift truck with a black mast and forks lowered |
| `kv-kind-kran.png` | Спецтехника · Краны | a truck-mounted mobile crane with a yellow telescopic boom fully retracted on a four-axle chassis |
| `kv-kind-buldozer.png` | Спецтехника · Бульдозеры | a yellow crawler bulldozer with the front blade lowered to the ground |
| `kv-kind-traktor.png` | Спецтехника · Тракторы и сельхозтехника | a green four-wheel agricultural tractor with large rear wheels and a closed cab |
| `kv-oborudovanie.png` | Плитка и шапка «Оборудование» | an industrial CNC milling machine in light grey and white with a dark control panel |
| `kv-nedvizhimost.png` | Плитка и шапка «Недвижимость» | a modern five-storey residential apartment building, light facade, front view slightly from the left |

### Переделать для единой серии (по желанию, 4)

У нынешних видны чужие марки (на мотоцикле — надпись производителя, фургон и тягач узнаваемы), ракурс у части — вправо, у части — влево.

| Файл | Промпт (начало) |
|---|---|
| `kv-kind-moto.png` | a red generic sport motorcycle with a full fairing |
| `kv-kind-furgon.png` | a white large panel van with a high roof |
| `kv-kind-gruzovye.png` | a dark blue two-axle semi-truck tractor unit without a trailer |
| `kv-kind-spectech.png` | a white street sweeper truck with rotating front brushes |

## Проверка перед отдачей исполнителю

- Все картинки рядом на светлом фоне `#F4F5F7`: один ракурс, свет, масштаб.
- В плитке 160×90 каждый вид узнаётся без подписи: тягач отличается от грузовика, прицеп — от фургона.
- Нигде нет букв, логотипов, номеров.
