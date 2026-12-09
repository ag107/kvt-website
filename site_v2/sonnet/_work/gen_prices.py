#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Генерирует HTML блоков цен (T123) и текст подписи (106) по листу PRICES_groups.md."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.join(ROOT, 'site_v2/sonnet/_work/prices_orig')
os.makedirs(OUT, exist_ok=True)

CSS = ("<style>.uc-kv-prices{box-sizing:border-box;width:100%;max-width:1160px;margin:0 auto;"
"font-family:Manrope,Arial,sans-serif;color:#14213D}"
".uc-kv-prices .kv-prices__title{margin:0 0 20px;font-family:Unbounded,Arial,sans-serif;font-size:32px;font-weight:500;line-height:1.12}"
".uc-kv-prices .kv-prices__descr{max-width:560px;margin:0 0 40px;font-size:16px;line-height:1.55}"
".uc-kv-prices .kv-prices__row{position:relative;display:grid;grid-template-columns:minmax(0,1fr) 200px;grid-template-areas:\"name price\" \"cond price\" \"term price\";column-gap:40px;align-items:start;padding:28px 0}"
".uc-kv-prices .kv-prices__row::after{content:\"\";position:absolute;left:0;right:0;bottom:0;height:1px;background:#E5E5E5}"
".uc-kv-prices .kv-prices__row:last-child::after{display:none}"
".uc-kv-prices .kv-prices__name{grid-area:name;margin:0 0 8px;font-family:Unbounded,Arial,sans-serif;font-size:19px;font-weight:500;line-height:1.25}"
".uc-kv-prices .kv-prices__cond{grid-area:cond;margin:0 0 4px;font-size:14px;line-height:1.35}"
".uc-kv-prices .kv-prices__term{grid-area:term;font-size:14px;line-height:1.35;color:#666F81}"
".uc-kv-prices .kv-prices__price{grid-area:price;display:flex;flex-wrap:wrap;align-items:baseline;justify-content:flex-end;gap:2px 6px;text-align:right}"
".uc-kv-prices .kv-prices__old{font-size:14px;font-weight:400;color:#666F81;text-decoration:line-through}"
".uc-kv-prices .kv-prices__new{font-family:Unbounded,Arial,sans-serif;font-size:19px;font-weight:500;line-height:1.3;white-space:nowrap}"
".uc-kv-prices .kv-prices__badge{display:inline-block;padding:0 8px;border-radius:8px;background:#E8F2ED;color:#1A7F4B;font-size:13px;font-weight:700;line-height:1.5;white-space:nowrap}"
"@media(max-width:960px){.uc-kv-prices{max-width:940px}"
".uc-kv-prices .kv-prices__title{padding:0 20px;font-size:26px}"
".uc-kv-prices .kv-prices__descr{margin-bottom:24px;padding:0 20px}"
".uc-kv-prices .kv-prices__row{grid-template-columns:1fr;grid-template-areas:\"name\" \"price\" \"cond\" \"term\";column-gap:0;padding:20px}"
".uc-kv-prices .kv-prices__name{font-size:18px;margin-bottom:0}"
".uc-kv-prices .kv-prices__price{justify-content:flex-start;margin-top:8px;text-align:left}"
".uc-kv-prices .kv-prices__cond{margin:8px 0 0}.uc-kv-prices .kv-prices__term{margin-top:4px}}</style>")

def nbsp(s):
    return s.replace(' ', '&nbsp;')

def row(name, cond, term, price, old=None, badge=None):
    h = ['<div class="kv-prices__row">',
         f'<div class="kv-prices__name">{name}</div>',
         f'<div class="kv-prices__cond">{cond}</div>']
    if term:
        h.append(f'<div class="kv-prices__term">{term}</div>')
    if old:
        h.append('<div class="kv-prices__price">'
                 f'<span class="kv-prices__old">{nbsp(old)}</span>'
                 f'<span class="kv-prices__new">{nbsp(price)}</span>'
                 f'<span class="kv-prices__badge">{nbsp(badge)}</span></div>')
    else:
        h.append(f'<div class="kv-prices__price"><span class="kv-prices__new">{nbsp(price)}</span></div>')
    h.append('</div>')
    return ''.join(h)

def block(h2, descr, rows, plain=None):
    h = [CSS, '<div class="kv-prices uc-kv-prices">', f'<h2 class="kv-prices__title">{h2}</h2>']
    if descr:
        h.append(f'<p class="kv-prices__descr">{descr}</p>')
    if plain:
        h.append(f'<p class="kv-prices__descr">{plain}</p>')
    if rows:
        h.append('<div class="kv-prices__list">' + ''.join(rows) + '</div>')
    h.append('</div>')
    return ''.join(h)

MKAД = 'Выезд в пределах МКАД входит в цену, за МКАД — 1&nbsp;000&nbsp;₽ за каждые начатые 5 км.'
LINK = '<p><a href="#chat">Проверить мой случай</a></p>'

G = {}

G['Э1 ДТП'] = dict(code=block('Цены на экспертизу после ДТП', 'Частным клиентам на легковой — скидка 20&nbsp;%.', [
    row('Одно заключение — по ОСАГО или по рынку', '6&nbsp;000&nbsp;₽ при выезде и осмотре, 6&nbsp;000&nbsp;₽ при выдаче.', '5 рабочих дней', '12&nbsp;000&nbsp;₽', old='15&nbsp;000&nbsp;₽', badge='−20&nbsp;%'),
    row('Два заключения — по ОСАГО и по рынку', '6&nbsp;000&nbsp;₽ при выезде и осмотре, 12&nbsp;000&nbsp;₽ при выдаче.', '5 рабочих дней', '18&nbsp;000&nbsp;₽', old='22&nbsp;500&nbsp;₽', badge='−20&nbsp;%'),
    row('Утрата товарной стоимости (УТС)', 'Вместе с экспертизой после ДТП.', 'в тот же срок', '+3&nbsp;000&nbsp;₽'),
    row('УТС отдельно', 'Без экспертизы ущерба.', '3–5 рабочих дней', '10&nbsp;000&nbsp;₽'),
    row('Перерасчёт калькуляции страховой по рыночным ценам', 'Без осмотра, одна оплата.', '2–3 рабочих дня', '7&nbsp;000&nbsp;₽'),
    row('Премиум-автомобиль', '15&nbsp;000&nbsp;₽ при выезде и осмотре, 15&nbsp;000&nbsp;₽ при выдаче.', '10 рабочих дней', '30&nbsp;000&nbsp;₽'),
    row('Мотоцикл, скутер', '9&nbsp;000&nbsp;₽ при выезде и осмотре, 9&nbsp;000&nbsp;₽ при выдаче.', '6 рабочих дней', '18&nbsp;000&nbsp;₽'),
]), note=f'<p>{MKAД} Организациям — цена без скидки. Для грузовиков и спецтехники цену покажет чат.</p>{LINK}')

G['Э2 Ущерб вне ДТП'] = dict(code=block('Цены на оценку ущерба автомобиля', 'Частным клиентам на легковой — скидка 20&nbsp;%.', [
    row('Заключение о стоимости ремонта', '6&nbsp;000&nbsp;₽ при выезде и осмотре, 6&nbsp;000&nbsp;₽ при выдаче.', '5 рабочих дней', '12&nbsp;000&nbsp;₽', old='15&nbsp;000&nbsp;₽', badge='−20&nbsp;%'),
    row('Премиум-автомобиль', '15&nbsp;000&nbsp;₽ при выезде и осмотре, 15&nbsp;000&nbsp;₽ при выдаче.', '10 рабочих дней', '30&nbsp;000&nbsp;₽'),
    row('Мотоцикл, скутер', '9&nbsp;000&nbsp;₽ при выезде и осмотре, 9&nbsp;000&nbsp;₽ при выдаче.', '6 рабочих дней', '18&nbsp;000&nbsp;₽'),
    row('Телеграмма виновнику или УК о вызове на осмотр', 'Отправляем сами.', '1 рабочий день', '1&nbsp;500&nbsp;₽'),
    row('Поиск адреса виновника или УК', 'Если адрес неизвестен.', '1–3 рабочих дня', '5&nbsp;000&nbsp;₽'),
    row('Претензия виновнику или УК', 'Составим. С отправкой — 12&nbsp;000&nbsp;₽.', '1–2 рабочих дня', '10&nbsp;000&nbsp;₽'),
]), note=f'<p>{MKAД} Организациям — цена без скидки. Для грузовиков и спецтехники цену покажет чат.</p>{LINK}')

G['Э3 Узлы и ремонт'] = dict(code=block('Цены на экспертизу качества ремонта', 'Цены для легковых автомобилей.', [
    row('Кузов, покраска, техобслуживание', '10&nbsp;000&nbsp;₽ при выезде и осмотре, 15&nbsp;000&nbsp;₽ при выдаче.', '7–10 рабочих дней', '25&nbsp;000&nbsp;₽'),
    row('Подвеска, рулевое управление, тормоза', '12&nbsp;000&nbsp;₽ при выезде и осмотре, 18&nbsp;000&nbsp;₽ при выдаче.', '7–10 рабочих дней', '30&nbsp;000&nbsp;₽'),
    row('Коробка передач: АКПП, МКПП, робот', '13&nbsp;000&nbsp;₽ при выезде и осмотре, 19&nbsp;500&nbsp;₽ при выдаче. Вариаторы не исследуем.', '7–10 рабочих дней', '32&nbsp;500&nbsp;₽'),
    row('Электрооборудование и электроника', '13&nbsp;000&nbsp;₽ при выезде и осмотре, 19&nbsp;500&nbsp;₽ при выдаче.', '7–10 рабочих дней', '32&nbsp;500&nbsp;₽'),
    row('Двигатель', '20&nbsp;000&nbsp;₽ при выезде и осмотре, 30&nbsp;000&nbsp;₽ при выдаче.', '7–10 рабочих дней', '50&nbsp;000&nbsp;₽'),
]), note=f'<p>{MKAД} Для премиум-автомобилей, мотоциклов и техники цену покажет чат.</p>{LINK}')

G['Э4 Для суда'] = dict(code=block('Цены на экспертизу для суда', 'Частным клиентам на легковой — скидка 20&nbsp;% на заключение о стоимости ремонта.', [
    row('Заключение о стоимости ремонта — для иска', '6&nbsp;000&nbsp;₽ при выезде и осмотре, 6&nbsp;000&nbsp;₽ при выдаче.', '5 рабочих дней', '12&nbsp;000&nbsp;₽', old='15&nbsp;000&nbsp;₽', badge='−20&nbsp;%'),
    row('Рецензия на чужое заключение', 'По документам, одна оплата.', '5–10 рабочих дней', '15&nbsp;000&nbsp;₽'),
    row('Рецензия с осмотром машины', '9&nbsp;000&nbsp;₽ при выезде и осмотре, 9&nbsp;000&nbsp;₽ при выдаче.', '5–10 рабочих дней', '18&nbsp;000&nbsp;₽'),
    row('Трасологическая экспертиза — до суда', 'Как получились повреждения. Легковой автомобиль.', '7–10 рабочих дней', '15&nbsp;000&nbsp;₽'),
    row('Трасологическая экспертиза — по назначению суда', 'Сумму назовёт менеджер, когда увидит материалы дела.', '—', '40&nbsp;000–350&nbsp;000&nbsp;₽'),
]), note=f'<p>{MKAД} Организациям — цена без скидки. Для грузовиков и спецтехники цену покажет чат.</p>{LINK}')

G['Э5 Техника'] = dict(code=block('Цены на экспертизу ущерба техники', 'Заключение о стоимости ремонта. Цену для вашей техники покажет чат.', [
    row('Мотоблоки, самоходные газонокосилки, швонарезчики', '10&nbsp;000&nbsp;₽ при выезде и осмотре, 5&nbsp;000&nbsp;₽ при выдаче.', '5 рабочих дней', '15&nbsp;000&nbsp;₽'),
    row('Пикапы, фургоны, микроавтобусы, прицепы, минитракторы, навесное и прицепное оборудование', '10&nbsp;000&nbsp;₽ при выезде и осмотре, 12&nbsp;500&nbsp;₽ при выдаче.', '8 рабочих дней', '22&nbsp;500&nbsp;₽'),
    row('Грузовики, тягачи, автобусы, тракторы до 300&nbsp;л.с., мини-экскаваторы, вилочные погрузчики', '15&nbsp;000&nbsp;₽ при выезде и осмотре, 22&nbsp;500&nbsp;₽ при выдаче.', '13 рабочих дней', '37&nbsp;500&nbsp;₽'),
    row('Экскаваторы до 40&nbsp;т, бульдозеры, фронтальные погрузчики, автокраны до 25&nbsp;т, катки, грейдеры, автовышки', '18&nbsp;000&nbsp;₽ при выезде и осмотре, 27&nbsp;000&nbsp;₽ при выдаче.', '15 рабочих дней', '45&nbsp;000&nbsp;₽'),
    row('Комбайны, харвестеры, асфальтоукладчики, карьерные самосвалы, автокраны 25–60&nbsp;т, экскаваторы свыше 40&nbsp;т', '24&nbsp;000&nbsp;₽ при выезде и осмотре, 36&nbsp;000&nbsp;₽ при выдаче.', '20 рабочих дней', '60&nbsp;000&nbsp;₽'),
    row('Башенные, козловые и мостовые краны, карьерные экскаваторы, автокраны свыше 60&nbsp;т', '60&nbsp;000&nbsp;₽ при выезде и осмотре, 90&nbsp;000&nbsp;₽ при выдаче.', '30 рабочих дней', '150&nbsp;000&nbsp;₽'),
]), note=f'<p>Выезд в пределах МКАД входит в цену, за МКАД — 1&nbsp;000&nbsp;₽ за каждые начатые 5 км до каждой площадки. Организациям с несколькими единицами — скидка от 5&nbsp;%.</p>{LINK}')

G['О1 Наследство'] = dict(code=block('Цены на оценку для нотариуса', 'Оценка по документам, без осмотра. Одна оплата.', [
    row('Автомобиль, мотоцикл', 'По документам.', '1–2 рабочих дня', '3&nbsp;000&nbsp;₽'),
    row('Пикап, фургон, микроавтобус, прицеп', 'По документам.', '2–3 рабочих дня', '4&nbsp;500&nbsp;₽'),
    row('Грузовик, тягач, автобус', 'По документам.', '2–4 рабочих дня', '6&nbsp;000&nbsp;₽'),
]), note=f'<p>Для спецтехники цену покажет чат.</p>{LINK}')

G['О2 Оценка для суда'] = dict(code=block('Цены на оценку для суда', '', [
    row('Автомобиль — по документам', 'Одна оплата.', '1–2 рабочих дня', '5&nbsp;000&nbsp;₽'),
    row('Автомобиль — с осмотром', '5&nbsp;000&nbsp;₽ при выезде и осмотре, 5&nbsp;000&nbsp;₽ при выдаче.', '2–5 рабочих дней', '10&nbsp;000&nbsp;₽'),
    row('Квартира, комната, доля — по документам', 'Одна оплата.', '2–3 рабочих дня', '5&nbsp;000&nbsp;₽'),
    row('Квартира, комната, доля — с осмотром', '3&nbsp;500&nbsp;₽ при выезде и осмотре, 3&nbsp;500&nbsp;₽ при выдаче.', '2–5 рабочих дней', '7&nbsp;000&nbsp;₽'),
    row('Дом с участком, нежилое помещение', '7&nbsp;500&nbsp;₽ при выезде и осмотре, 7&nbsp;500&nbsp;₽ при выдаче.', '5–7 рабочих дней', '15&nbsp;000&nbsp;₽'),
]), note=f'<p>{MKAД} Для грузовиков и спецтехники цену покажет чат.</p>{LINK}')

G['О3 Бизнес'] = dict(code=block('Цены на оценку для бизнеса', 'Рыночная или ликвидационная стоимость — для баланса, продажи, банкротства, возврата из лизинга.', [
    row('Легковой автомобиль, мотоцикл', '5&nbsp;000&nbsp;₽ при выезде и осмотре, 5&nbsp;000&nbsp;₽ при выдаче.', '2–5 рабочих дней', '10&nbsp;000&nbsp;₽'),
    row('Пикап, фургон, микроавтобус, прицеп', '10&nbsp;000&nbsp;₽ при выезде и осмотре, 5&nbsp;000&nbsp;₽ при выдаче.', '3–8 рабочих дней', '15&nbsp;000&nbsp;₽'),
    row('Грузовик, тягач, автобус, вилочный погрузчик', '10&nbsp;000&nbsp;₽ при выезде и осмотре, 10&nbsp;000&nbsp;₽ при выдаче.', '4–10 рабочих дней', '20&nbsp;000&nbsp;₽'),
    row('Экскаватор, бульдозер, фронтальный погрузчик, автокран до 25&nbsp;т', '10&nbsp;000&nbsp;₽ при выезде и осмотре, 15&nbsp;000&nbsp;₽ при выдаче.', '5–13 рабочих дней', '25&nbsp;000&nbsp;₽'),
    row('Комбайн, асфальтоукладчик, автокран 25–60&nbsp;т', '12&nbsp;000&nbsp;₽ при выезде и осмотре, 18&nbsp;000&nbsp;₽ при выдаче.', '6–15 рабочих дней', '30&nbsp;000&nbsp;₽'),
    row('Башенный кран, карьерный экскаватор', '24&nbsp;000&nbsp;₽ при выезде и осмотре, 36&nbsp;000&nbsp;₽ при выдаче.', '12–30 рабочих дней', '60&nbsp;000&nbsp;₽'),
    row('Заключение для списания автомобиля', 'Техническое состояние, целесообразность ремонта, годные остатки.', '5–7 рабочих дней', '18&nbsp;000&nbsp;₽'),
]), note=f'<p>{MKAД} Скидка за количество: от 2 единиц — 5&nbsp;%, от 5 — 10&nbsp;%, от 10 — 15&nbsp;%, от 25 — 20&nbsp;%, от 50 — 25&nbsp;%.</p>{LINK}')

G['О4 Рыночная стоимость'] = dict(code=block('Цены на оценку рыночной стоимости', '', [
    row('Легковой автомобиль, мотоцикл, скутер', '5&nbsp;000&nbsp;₽ при выезде и осмотре, 5&nbsp;000&nbsp;₽ при выдаче.', '2–5 рабочих дней', '10&nbsp;000&nbsp;₽'),
    row('Пикап, фургон, микроавтобус, прицеп', '10&nbsp;000&nbsp;₽ при выезде и осмотре, 5&nbsp;000&nbsp;₽ при выдаче.', '3–8 рабочих дней', '15&nbsp;000&nbsp;₽'),
    row('Грузовик, тягач, автобус', '10&nbsp;000&nbsp;₽ при выезде и осмотре, 10&nbsp;000&nbsp;₽ при выдаче.', '4–10 рабочих дней', '20&nbsp;000&nbsp;₽'),
]), note=f'<p>{MKAД} Для спецтехники цену покажет чат.</p>{LINK}')

G['Ю Юристы'] = dict(code=block('Цены на услуги юриста', '', [
    row('Претензия в страховую', 'Составим. С отправкой — 10&nbsp;000&nbsp;₽.', '1–2 рабочих дня', '7&nbsp;000&nbsp;₽'),
    row('Претензия виновнику, УК, соседям, автосервису', 'Составим. С отправкой — 12&nbsp;000&nbsp;₽.', '1–2 рабочих дня', '10&nbsp;000&nbsp;₽'),
    row('Правовая позиция по заключению', 'Что делать дальше и какие шансы в суде.', '3–5 рабочих дней', '10&nbsp;000&nbsp;₽'),
    row('Представительство в суде — Москва в пределах МКАД', 'Ведём дело до решения суда.', '—', '80&nbsp;000&nbsp;₽'),
    row('Представительство в суде — Московская область', 'Ведём дело до решения суда.', '—', '110&nbsp;000&nbsp;₽'),
]), note=f'<p>Консультация по ущербу бесплатна: юрист скажет, возьмётся ли за дело.</p>{LINK}')

G['Квадроцикл'] = dict(code=block('Цены на экспертизу квадроцикла', '', [
    row('Заключение о стоимости ремонта', '9&nbsp;000&nbsp;₽ при выезде и осмотре, 9&nbsp;000&nbsp;₽ при выдаче.', '6 рабочих дней', '18&nbsp;000&nbsp;₽'),
]), note=f'<p>{MKAД}</p>{LINK}')

G['Оборудование'] = dict(code=block('Сколько стоит', '', [], plain='Цену назовём, когда получим техническое задание: что за оборудование, сколько единиц, где стоит и какие вопросы нужно решить.'), note=LINK)

G['Акции и доли'] = dict(code=block('Цены на оценку акций и долей для нотариуса', '', [
    row('Акции или облигации', 'За каждого эмитента. По документам, одна оплата.', '5–7 рабочих дней', '3&nbsp;300&nbsp;₽'),
    row('Доля в ООО или бизнес', 'По документам, одна оплата.', '7–15 рабочих дней', '16&nbsp;500&nbsp;₽'),
]), note=LINK)

G['Доплаты и скидки'] = dict(code=block('Доплаты и скидки', '', [
    row('Выезд за МКАД', 'За каждые начатые 5 км до каждой точки осмотра.', '', '1&nbsp;000&nbsp;₽'),
    row('Срочное заключение', 'По согласованию с менеджером.', '', '+10&nbsp;000&nbsp;₽'),
    row('Заверенная бумажная копия', 'За копию.', '', '1&nbsp;000&nbsp;₽'),
    row('Электронная копия с ЭЦП', '', '', '1&nbsp;000&nbsp;₽'),
    row('Электронная копия без ЭЦП', '', '', 'бесплатно'),
    row('Скидка за количество', 'Для организаций: от 2 единиц — 5&nbsp;%, от 5 — 10&nbsp;%, от 10 — 15&nbsp;%, от 25 — 20&nbsp;%, от 50 — 25&nbsp;%. Со скидкой частным клиентам не суммируется.', '', '—'),
]), note='')

G['Судебная экспертиза'] = dict(code=block('Судебная экспертиза по назначению суда', '', [
    row('Судебная экспертиза', 'Сумму назовёт менеджер по определению суда.', '', '50&nbsp;000–300&nbsp;000&nbsp;₽'),
    row('Письмо в суд о согласии провести экспертизу', 'После оплаты.', '', '500&nbsp;₽'),
]), note='')

for name, d in G.items():
    safe = name.replace(' ', '_').replace('/', '-')
    pretty = d['code'].replace('><', '>\n<').replace('}', '}\n')
    with open(os.path.join(OUT, safe + '.html'), 'w') as f:
        f.write(pretty)
    with open(os.path.join(OUT, safe + '.note.html'), 'w') as f:
        f.write(d['note'])
print('groups', len(G))
for name, d in G.items():
    print(name, len(d['code']), len(d['note']))
