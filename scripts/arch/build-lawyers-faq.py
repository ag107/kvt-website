#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Архитектор, 21.12: собирает ops/lawyers-faq-write.json из build/FAQ_lawyers_v6.md.
Оригиналы общих наборов (заголовок, А 1–15, Б 16–24) — на TPL · shared, на страницы — Alias.
Свои карточки страниц — прямо на страницу. Старый FAQ v1 (6 блоков) — скрыть. Правка 6705744301."""
import json, re, html

SRC = "site_v2/sonnet/build/FAQ_lawyers_v6.md"
PRJ = 3181437
SHARED = 415637809
SHARED_AFTER = 6986933701           # «Преимущества юристов» на TPL · shared
PAGES = {  # pageid: (url, старый 664, свои вопросы, набор Б)
    38117774: ("/avtoyuristy", 615915927, [], True),
    38117786: ("/spory-s-avtoservisom", 615916161, [26, 27, 28, 29], False),
    38121450: ("/strahovye-spory", 615980455, [25], True),
}
OLD_ALIASES = [605819694, 608691296, 608708741, 608697440, 615908204]  # старый заголовок и 4 вопроса v1

def parse():
    s = open(SRC, encoding="utf-8").read()
    qs = {}
    for m in re.finditer(r"\*\*(\d+)\. ([^\n]*?)\*\*\n(.*?)(?=\n\n|\n\*\*|\n##|\Z)", s, re.S):
        qs[int(m.group(1))] = (m.group(2).strip(), m.group(3).strip())
    assert len(qs) == 29, len(qs)
    return qs

def to_html(q, a):
    lines = a.split("\n")
    out, ul, ol = [], [], []
    def flush():
        nonlocal ul, ol
        if ul: out.append("<ul>" + "".join(f"<li>{x}</li>" for x in ul) + "</ul>"); ul = []
        if ol: out.append("<ol>" + "".join(f"<li>{x}</li>" for x in ol) + "</ol>"); ol = []
    for ln in lines:
        e = html.escape(ln.strip(), quote=False)
        if ln.startswith("• "): ol and flush(); ul.append(e[2:])
        elif re.match(r"\d+\. ", ln): ul and flush(); ol.append(re.sub(r"^\d+\. ", "", e))
        else: flush(); out.append(f"<p>{e}</p>")
    flush()
    return f"<h3>{html.escape(q, quote=False)}</h3>" + "".join(out)

CARD_SET = {"margintop": "0px", "marginbottom": "0px", "align": "left", "columns": "12", "prefix": "0",
            "margintop_res_480": "0px", "marginbottom_res_480": "0px"}
HEAD_SET = {"margintop": "75px", "marginbottom": "40px", "align": "left", "blockbackground": "#FFFFFF", "columns": "8",
            "animationoff": "on", "title_tag": "h2", "title_typo": "{\"styleid\":\"vLEXyJZ5x3df\"}",
            "margintop_res_480": "45px", "marginbottom_res_480": "24px"}

def card(ops, pageid, after, name, q, a):
    ops.append({"tool": "add_record", "args": {"pageid": pageid, "projectid": PRJ, "tplid": 106, "afterid": after}, "as": name})
    ops.append({"tool": "update_record", "args": {"pageid": pageid, "projectid": PRJ, "recordid": "$" + name, "tab": "content", "fields": {"text": to_html(q, a)}}})
    ops.append({"tool": "update_record", "args": {"pageid": pageid, "projectid": PRJ, "recordid": "$" + name, "tab": "settings", "fields": CARD_SET}})
    ops.append({"tool": "update_record", "args": {"pageid": pageid, "projectid": PRJ, "recordid": "$" + name, "only_field": "rec_anchor", "rec_anchor": "kv-faq-open", "fields": {}}})
    return "$" + name

def main():
    qs = parse()
    ops = []
    # 1. Оригиналы на TPL · shared
    ops.append({"tool": "add_record", "args": {"pageid": SHARED, "projectid": PRJ, "tplid": 43, "afterid": SHARED_AFTER}, "as": "fh"})
    ops.append({"tool": "update_record", "args": {"pageid": SHARED, "projectid": PRJ, "recordid": "$fh", "tab": "content", "fields": {"title": "Частые вопросы", "descr": ""}}})
    ops.append({"tool": "update_record", "args": {"pageid": SHARED, "projectid": PRJ, "recordid": "$fh", "tab": "settings", "fields": HEAD_SET}})
    ops.append({"tool": "update_record", "args": {"pageid": SHARED, "projectid": PRJ, "recordid": "$fh", "only_field": "rec_anchor", "rec_anchor": "faq", "fields": {}}})
    after = "$fh"
    for n in range(1, 25):
        after = card(ops, SHARED, after, f"s{n}", *qs[n])
    ops.append({"tool": "edit_record", "args": {"pageid": SHARED, "projectid": PRJ, "recordid": "$s24", "tab": "content"}, "expect": "196", "show": True})
    # 2. Страницы
    for i, (pid, (url, old664, own, with_b)) in enumerate(PAGES.items()):
        p = f"p{i}"
        if pid == 38117774:
            ops.append({"tool": "patch", "args": {"pageid": pid, "projectid": PRJ, "recordid": 6705744301, "tab": "content",
                        "replace": [["descr", "Сумму требования считает наш эксперт-техник — заключение и юрист в одной компании.",
                                     "Сумму требования считает наш эксперт-техник, а заключение юрист получит сам — бумаги носить не придётся."]]}, "show": True})
        def alias(after, orig, nm):
            ops.append({"tool": "add_record", "args": {"pageid": pid, "projectid": PRJ, "tplid": 121, "afterid": after}, "as": nm})
            ops.append({"tool": "update_record", "args": {"pageid": pid, "projectid": PRJ, "recordid": "$" + nm, "tab": "content", "fields": {"aliasrecord": orig}}})
            return "$" + nm
        after = alias(old664, "$fh", f"{p}h")
        for n in range(1, 25 if with_b else 16):
            after = alias(after, f"$s{n}", f"{p}a{n}")
        for n in own:
            after = card(ops, pid, after, f"{p}q{n}", *qs[n])
        # закрывающая строка (как в старом FAQ), отступ снизу 75
        nm = f"{p}end"
        ops.append({"tool": "add_record", "args": {"pageid": pid, "projectid": PRJ, "tplid": 106, "afterid": after}, "as": nm})
        ops.append({"tool": "update_record", "args": {"pageid": pid, "projectid": PRJ, "recordid": "$" + nm, "tab": "content", "fields": {"text": "<p>Не нашли свой вопрос — напишите в <a href=\"#chat\">чат</a>.</p>"}}})
        ops.append({"tool": "update_record", "args": {"pageid": pid, "projectid": PRJ, "recordid": "$" + nm, "tab": "settings", "fields": {**CARD_SET, "margintop": "24px", "marginbottom": "75px", "columns": "8", "margintop_res_480": "16px", "marginbottom_res_480": "45px"}}})
        # скрыть старый FAQ v1
        for j, orig in enumerate(OLD_ALIASES):
            ops.append({"tool": "find_alias", "args": {"pageid": pid, "projectid": PRJ, "aliasrecord": orig}, "as": f"{p}o{j}"})
            ops.append({"tool": "toggle_page_block_visibility", "args": {"pageid": pid, "projectid": PRJ, "recordid": f"${p}o{j}"}, "expect": "y", "show": True})
        ops.append({"tool": "toggle_page_block_visibility", "args": {"pageid": pid, "projectid": PRJ, "recordid": old664}, "expect": "y", "show": True})
        ops.append({"tool": "publish_page", "args": {"pageid": pid, "projectid": PRJ}, "show": True})
    json.dump(ops, open("ops/lawyers-faq-write.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(ops), "вызовов")

main()
