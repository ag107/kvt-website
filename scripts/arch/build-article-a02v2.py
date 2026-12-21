# -*- coding: utf-8 -*-
"""Статья «Мало по ОСАГО» v2: правим тексты в существующих блоках, новые разделы — вставкой по образцу соседних блоков. -> ops/article-a02v2-write.json"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from typograf import typograf, to_entities
T = lambda s: to_entities(typograf(s)).replace("755-П", "755\u2011П")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P, PG = 3181437, 64298835
md = open(os.path.join(ROOT, "site_v2/sonnet/build/A02_malo_osago_v2.md"), encoding="utf-8").read().split("\n---\n", 2)[1]
clean = lambda s: re.sub(r"^(✎★|✎|★)\s*", "", s.strip())
inline = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", clean(s))

def sec(head):
    blk = md.split("\n## " + head, 1)[1].split("\n## ", 1)[0]
    return [l for l in blk.split("\n")[1:] if l.strip() and not l.startswith("⚑")]

def html(lines):
    out, lst = "", False
    for ln in lines:
        m = re.match(r"^- (.+)", ln)
        if m:
            out += ("" if lst else "<ul>") + f"<li>{inline(m.group(1))}</li>"; lst = True; continue
        if lst: out += "</ul>"; lst = False
        if out and not out.endswith("</ul>"): out += "<br><br>"
        out += inline(ln)
    return out + ("</ul>" if lst else "")

def split_quote(lines):
    body = [l for l in lines if not l.startswith("[врезка]")]
    q = [l.replace("[врезка]", "").strip() for l in lines if l.startswith("[врезка]")]
    return body, q

ops = []
def upd(rid, **f): ops.append({"tool": "update_record", "args": {"projectid": P, "pageid": PG, "recordid": rid, "tab": "content", "fields": {k: T(v) for k, v in f.items()}}})
def add(after, tpl, src, name, **f):
    ops.append({"tool": "add_like", "as": name, "args": {"projectid": P, "pageid": PG, "tplid": tpl, "afterid": after,
                "src_pageid": PG, "src_recordid": src, "content": {k: T(v) for k, v in f.items()}}})

lead = re.search(r"^Лид ✎: (.+)$", md, re.M).group(1)
upd(6630280701, descr=lead)
intro = sec("Что делать, если страховая мало насчитала")
upd(879228325, descr=html([l for l in intro if not l.startswith("[содержание]") and not l.startswith("- ")]))
toc = ["Почему страховая насчитала мало", "Почему осмотр страховой бесплатный, а независимая экспертиза стоит денег",
       "Шаг 1. Запросите акт осмотра и расчёт", "Шаг 2. Закажите независимую экспертизу", "Шаг 3. Сравните результаты",
       "Шаг 4. Отправьте претензию страховой", "Шаг 5. Обратитесь к финансовому уполномоченному",
       "Если финансовый уполномоченный отказал", "Если подписали соглашение со страховой", "Пример из практики: Lexus IS",
       "Как проверить выплату по ОСАГО", "Как оформить заявку", "Что делать, если полная выплата по ОСАГО не покрывает ремонт",
       "Кто платит за экспертизу"]  # порядок как на странице
upd(887447200, text="<br>".join(toc))
# 1. Почему страховая насчитала мало
upd(887560330, title="Почему страховая насчитала мало"); upd(879665854, text=html(sec("Почему страховая насчитала мало")))
# 2. новое после 879665854
add(879665854, 43, 887560330, "n1h", title="Почему осмотр страховой бесплатный, а независимая экспертиза стоит денег")
add("$n1h", 106, 879665854, "n1t", text=html(sec("Почему осмотр страховой бесплатный")))
# шаги
steps = [("Шаг 1. Запросите акт осмотра и расчёт", 879626416, 887537494, None),
         ("Шаг 2. Закажите независимую экспертизу", 887585425, 887542855, 879932008),
         ("Шаг 3. Сравните результаты", 887589220, 887542870, None),
         ("Шаг 4. Отправьте претензию страховой", 887591218, 887542972, 887440021),
         ("Шаг 5. Обратитесь к финансовому уполномоченному", 887592970, 887543038, None),
         ("Если финансовый уполномоченный отказал", 887632939, 887543101, None)]
for h, rh, rt, rq in steps:
    body, q = split_quote(sec(h))
    upd(rh, title=h); upd(rt, text=html(body))
    if rq: upd(rq, text=html(q))
add(887543101, 43, 887560330, "n2h", title="Если подписали соглашение со страховой")
add("$n2h", 106, 879665854, "n2t", text=html(sec("Если подписали соглашение")))
upd(887635621, title="Пример из практики: Lexus IS"); upd(887635780, text=html(sec("Пример из практики")))
upd(887636602, title="Как проверить выплату по ОСАГО"); upd(887636722, text=html(sec("Как проверить выплату")))
DTP = "/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp"
apply_ = sec("Как оформить заявку")
apply_[-1] = f"Как проходит экспертиза — на <a href=\"{DTP}\">странице экспертизы после ДТП</a>, цены — на <a href=\"/prices\">странице цен</a>."
apply_[0] = apply_[0].replace("в чате на сайте", "в <a href=\"#chat\">чате</a> на сайте")
upd(887637223, text=html(apply_))
body, q = split_quote(sec("Что делать, если полная выплата"))
upd(887637697, title="Что делать, если полная выплата по ОСАГО не покрывает ремонт"); upd(887638186, text=html(body)); upd(887640067, text=html(q))
add(887640067, 43, 887560330, "n3h", title="Кто платит за экспертизу")
add("$n3h", 106, 879665854, "n3t", text=html(sec("Кто платит за экспертизу")))
upd(887641030, text=html(sec("Заключение")))
ops.append({"tool": "edit_record", "args": {"projectid": P, "pageid": PG, "recordid": 887543101, "tab": "content"}, "expect": "редкое исключение"})
ops.append({"tool": "card_img", "args": {"projectid": P, "image_url": "https://raw.githubusercontent.com/ag107/kvt-website/main/media/IMG_0006.jpg",
            "alt": "Эксперт КВ-Техно осматривает разбитую переднюю часть машины",
            "targets": [[pg, r, "Страховая насчитала мало"] for pg, r in [(15162056, 7112218401), (429078809, 6364772001), (38117774, 7112217501), (38121450, 7112217801)]]}})
for pg in (PG, 15162056, 429078809, 38117774, 38121450):
    ops.append({"tool": "publish_page", "args": {"projectid": P, "pageid": pg}})
json.dump(ops, open(os.path.join(ROOT, "ops", "article-a02v2-write.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(ops))
