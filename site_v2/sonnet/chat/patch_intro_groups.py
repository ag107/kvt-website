#!/usr/bin/env python3
"""Чат КВ-Техно, блок 2: первый экран — сразу дело клиента, кнопки в двух группах.

    python3 patch_intro_groups.py <код блока 2 из Tilda> <куда записать>

Меняет три места и останавливается с ошибкой, если хоть одно не нашлось:
  1) узел intro: «Здравствуйте! Что случилось?» и кнопки в группах «Для себя» /
     «Для организации или ИП». Одно нажатие = кто клиент + что случилось;
  2) функция кнопок: умеет подписи групп ({header}) и метку data-kind для Метрики;
  3) стиль подписи группы (по правому краю, как кнопки).
Остальная логика чата не меняется. Версия 2026-12-02.
"""
import re, sys

INTRO = ('intro:{type:"question",text:"Здравствуйте! Что случилось?",options:['
 '{header:"Для себя"},'
 '{label:"ДТП с другой машиной",kind:"private",set:{client_kind:"private",direction:"dtp"},next:"dtp_entry"},'
 '{label:"Дерево, яма, вандализм",kind:"private",set:{client_kind:"private",direction:"non_traffic_damage"},next:"ntd_entry"},'
 '{label:"Некачественный ремонт",kind:"private",set:{client_kind:"private",direction:"repair_quality"},next:"rq_entry"},'
 '{label:"Отказ в гарантии",kind:"private",set:{client_kind:"private",direction:"repair_quality",rq_context:"dealer_warranty"},next:"offer_rq_r1"},'
 '{label:"Возврат автомобиля",kind:"private",set:{client_kind:"private",direction:"repair_quality",rq_context:"purchase_defect"},next:"offer_rq_r1"},'
 '{label:"Залив квартиры",kind:"private",set:{client_kind:"private",direction:"flooding"},next:"flood_rooms_ask"},'
 '{label:"Оценка для наследства, суда",kind:"private",set:{client_kind:"private"},next:"menu_other"},'
 '{label:"Другое",ghost:!0,kind:"private",set:{client_kind:"private"},next:"root_menu"},'
 '{header:"Для организации или ИП · оплата по счёту"},'
 '{label:"ДТП, повреждение техники",kind:"company",set:{client_kind:"company",direction:"dtp"},next:"dtp_entry"},'
 '{label:"Возврат из аренды, лизинга",kind:"company",set:{client_kind:"company",direction:"non_traffic_damage",ntd_event:"lease_return",culprit_party:"tenant"},next:"offer_lease_return"},'
 '{label:"Списать или продать технику",kind:"company",set:{client_kind:"company"},next:"corp_old_tc"},'
 '{label:"Договор на год, тендер",kind:"company",set:{client_kind:"company"},next:"corp_contract"},'
 '{label:"Другое",ghost:!0,kind:"company",set:{client_kind:"company"},next:"root_menu"}'
 ']},corp_tc_ask:')

CSS = ('#kvchat .kc-group{flex-basis:100%;margin:10px 0 0;text-align:right;font-size:13px;'
       'line-height:1.4;color:var(--kc-muted)}#kvchat .kc-group:first-child{margin-top:0}')

def main(src, dst):
    s = open(src, encoding="utf-8").read()
    if "kc-group" in s:
        sys.exit("Уже пропатчено (есть kc-group) — ничего не делаю.")
    # 1) intro
    s, n = re.subn(r'intro:\{type:"question",text:"[^"]*",options:\[.*?\]\},corp_tc_ask:', lambda m: INTRO, s, count=1, flags=re.S)
    if n != 1: sys.exit("ОШИБКА: не нашёл узел intro перед corp_tc_ask")
    # 2) подписи групп и data-kind в функции кнопок
    a = 'e.forEach(e=>{let t;e.href?'
    if s.count(a) != 1: sys.exit("ОШИБКА: место 2а (e.forEach…e.href) найдено %d раз" % s.count(a))
    s = s.replace(a, 'e.forEach(e=>{if(e.header){n.append(se("p","kc-group",e.header));return}let t;e.href?')
    b = 't.type="button",t.onclick=()=>function(e){'
    if s.count(b) != 1: sys.exit("ОШИБКА: место 2б (t.type=\"button\",t.onclick) найдено %d раз" % s.count(b))
    s = s.replace(b, 't.type="button",e.kind&&(t.dataset.kind=e.kind),t.onclick=()=>function(e){')
    # 3) стиль
    if s.count("</style>") < 1: sys.exit("ОШИБКА: нет </style>")
    s = s.replace("</style>", CSS + "</style>", 1)
    s = s.replace("Версия 2026-11-23", "Версия 2026-12-02 (первый экран — группы)", 1)
    open(dst, "w", encoding="utf-8").write(s)
    print("Готово: 3 места изменены →", dst)

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
