#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Архитектор, 21.12: перевод FAQ с 106 (+CSS kv-faq-open) на 248 TX13 (фон, скругление, H3 — настройками).
Собирает ops/faq-248-write.json. Старые 106 и их Alias — скрыть (не удалять). Тексты — через typograf.py.
Страницы: 3 юристов, «ДТП» (429078809), «Качество ремонта» (67221911). /prices — отдельной пачкой."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from typograf import typograf

PRJ, SHARED = 3181437, 415637809
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
ns = {}; exec(open("scripts/arch/build-lawyers-faq.py", encoding="utf-8").read().replace("\nmain()\n", "\n"), ns)
QS = ns["parse"]()
ORIG = json.load(open("site_v2/sonnet/data/faq_lawyers_originals.json"))
OLD = {i + 1: v for i, v in enumerate(ORIG["A"] + ORIG["B"])}          # №1–24 → 106-оригинал

def card_set(last=False):
    return {"margintop": "0px", "marginbottom": "75px" if last else "12px", "margintop_res_480": "0px",
            "marginbottom_res_480": "45px" if last else "8px", "columns": "8", "prefix": "0", "align": "left",
            "bgcolor": "#F4F5F7", "bordersize": "0", "borderradius": "16px", "borderradius_res_480": "16px",
            "shadow": "", "title_tag": "h3", "title_typo": "{\"styleid\":\"MPXMI\"}", "text_typo": "{\"styleid\":\"RtEJhxvF\"}"}

def split(h):
    h = typograf(h)
    m = re.match(r"\s*<h3>(.*?)</h3>(.*)$", h, re.S)
    assert m, h[:80]
    return m.group(1).strip(), m.group(2).strip()

def page_texts(pid):
    d = json.load(open(f"site_v2/sonnet/data/tilda/recs_html_{pid}.json", encoding="utf-8"))
    out = {}
    for x in json.loads(d["content"][0]["text"]):
        m = re.search(r'<div field="text" class="t-text[^"]*">(.*?)</div> </div>', x.get("html", ""), re.S)
        if m and "<h3>" in m.group(1):
            out[int(x["recordid"])] = m.group(1)
    return out

ops = []
def add248(pid, after, name, html, last=False):
    t, body = split(html)
    ops.append({"tool": "add_record", "args": {"pageid": pid, "projectid": PRJ, "tplid": 248, "afterid": after}, "as": name})
    ops.append({"tool": "update_record", "args": {"pageid": pid, "projectid": PRJ, "recordid": "$" + name, "tab": "content", "fields": {"title": t, "text": body}}})
    ops.append({"tool": "update_record", "args": {"pageid": pid, "projectid": PRJ, "recordid": "$" + name, "tab": "settings", "fields": card_set(last)}})
    return "$" + name

def hide(pid, rid):
    ops.append({"tool": "toggle_page_block_visibility", "args": {"pageid": pid, "projectid": PRJ, "recordid": rid}, "expect": "y"})

def swap_alias(pid, old_orig, new_orig, tag):
    ops.append({"tool": "find_alias", "args": {"pageid": pid, "projectid": PRJ, "aliasrecord": old_orig}, "as": tag + "o"})
    ops.append({"tool": "add_record", "args": {"pageid": pid, "projectid": PRJ, "tplid": 121, "afterid": "$" + tag + "o"}, "as": tag + "n"})
    ops.append({"tool": "update_record", "args": {"pageid": pid, "projectid": PRJ, "recordid": "$" + tag + "n", "tab": "content", "fields": {"aliasrecord": new_orig}}})
    hide(pid, "$" + tag + "o")

def swap_own(pid, old_rid, html, name, last=False):
    add248(pid, old_rid, name, html, last)
    hide(pid, old_rid)

# 1. Новые оригиналы №1–24 на TPL · shared
after = 7103714001
NEW = {}
for n in range(1, 25):
    after = add248(SHARED, after, f"n{n}", ns["to_html"](*QS[n]))
    NEW[n] = after
ops.append({"tool": "edit_record", "args": {"pageid": SHARED, "projectid": PRJ, "recordid": "$n17", "tab": "content"}, "expect": "<li>", "show": True})

# 2. Свои карточки юристов: автосервис №26–29, страховые №25
AVTO = {26: 7103764901, 27: 7103765401, 28: 7103766201, 29: 7103767101}
AV_NEW = {}
for n, rid in AVTO.items():
    swap_own(38117786, rid, ns["to_html"](*QS[n]), f"av{n}")
    AV_NEW[rid] = f"$av{n}"
swap_own(38121450, 7103793501, ns["to_html"](*QS[25]), "st25")

# 3. Alias общих наборов на 3 страницах юристов
for pid, nums, p in ((38117774, range(1, 25), "y"), (38117786, range(1, 16), "a"), (38121450, range(1, 25), "s")):
    for n in nums:
        swap_alias(pid, OLD[n], NEW[n], f"{p}{n}_")

# 4. «ДТП»: свои 13 карточек + 9 Alias
DTP = 429078809
T = page_texts(DTP)
own_dtp = [6630581201, 6630581301, 6630581401, 6630581701, 6630581901, 6630582001, 6630582201,
           6630582301, 6630582401, 6630582601, 6630582801, 6630582901, 6630583001]
for i, rid in enumerate(own_dtp):
    swap_own(DTP, rid, T[rid], f"d{i}")
for n in (16, 17, 18, 19, 22, 23, 24, 20, 21):
    swap_alias(DTP, OLD[n], NEW[n], f"dA{n}_")

# 5. «Качество ремонта»: свои 11 карточек (последняя — отступ 75) + 3 Alias автосервиса
REM = 67221911
T = page_texts(REM)
own_rem = [7018632201, 7018633801, 7018634201, 7018634601, 7018635201, 7018635801, 7018636301,
           7018636701, 7018637601, 7018639201, 7018639601]
for i, rid in enumerate(own_rem):
    swap_own(REM, rid, T[rid], f"r{i}", last=(rid == 7018639601))
for old in (7103764901, 7103765401, 7103767101):
    swap_alias(REM, old, AV_NEW[old], f"rA{old % 1000}_")

for pid in (38117774, 38117786, 38121450, DTP, REM):
    ops.append({"tool": "publish_page", "args": {"pageid": pid, "projectid": PRJ}, "show": True})
json.dump(ops, open("ops/faq-248-write.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(ops), "вызовов")
