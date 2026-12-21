# -*- coding: utf-8 -*-
"""Статья /blog/malo-vyplatili-po-osago из build/A02_malo_osago.md: разделы на 43 (H2+текст), старые блоки скрыть, фото 005 в карточки. -> ops/article-a02-write.json"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from typograf import typograf, to_entities
T = lambda s: to_entities(typograf(s))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P, PG, COVER = 3181437, 64298835, 6630280701
SRC = (415637809, 7103677001)
DTP = "/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp"
OLD = [879228325, 887447200, 887560330, 879665854, 879626416, 887537494, 887585425, 887542855, 879932008, 887589220,
       887542870, 887591218, 887542972, 887440021, 887592970, 887543038, 887632939, 887543101, 887635621, 887635780,
       887636602, 887636722, 887637121, 887637223, 887637697, 887638186, 887640067, 887640823, 887641030, 879929401]

md = open(os.path.join(ROOT, "site_v2/sonnet/build/A02_malo_osago.md"), encoding="utf-8").read().split("\n---\n", 1)[1]
lead = re.search(r"^Лид: (.+)$", md, re.M).group(1)
inline = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", re.sub(r"\s*\[сеть[^\]]*\]", "", s))

def body(lines):
    out, lst = [], None
    for ln in lines:
        m_ol, m_ul = re.match(r"^\d+\. (.+)", ln), re.match(r"^- (.+)", ln)
        if m_ol or m_ul:
            tag = "ol" if m_ol else "ul"
            if lst != tag:
                if lst: out.append(f"</{lst}>")
                out.append(f"<{tag}>"); lst = tag
            out.append(f"<li>{inline((m_ol or m_ul).group(1))}</li>")
        else:
            if lst: out.append(f"</{lst}>"); lst = None
            if ln.strip(): out.append(("<br><br>" if out and not out[-1].endswith(">") or (out and out[-1].endswith("</ol>") is False and out[-1].endswith("</ul>") is False and not out[-1].startswith("<")) else "") + inline(ln))
    if lst: out.append(f"</{lst}>")
    html = ""
    for piece in out:
        if html and not piece.startswith("<") and not html.endswith(">"):
            html += "<br><br>"
        elif html and not piece.startswith("<") and html.endswith(("</ol>", "</ul>")):
            html += "<br>"
        html += piece.replace("<br><br>", "", 1) if piece.startswith("<br><br>") and not html else piece
    return html

secs = []
for blk in re.split(r"\n## ", md)[1:]:
    head, *rest = blk.strip("\n").split("\n")
    secs.append([head, [l for l in rest if l.strip()]])
# последний раздел: ссылки
secs[-1][1] = [secs[-1][1][0],
    f"Как проходит экспертиза, смотрите на <a href=\"{DTP}\">странице экспертизы после ДТП</a>, цены — на <a href=\"/prices\">странице цен</a>. Или ответьте на несколько вопросов в <a href=\"#chat\">чате</a>: покажем цену для вашей машины."]

ops, prev = [{"tool": "update_record", "args": {"projectid": P, "pageid": PG, "recordid": COVER, "tab": "content", "fields": {"descr": T(lead)}}}], COVER
for i, (h, lines) in enumerate(secs):
    last = i == len(secs) - 1
    b = body(lines).replace("6-П", "6\u2011П").replace("755-П", "755\u2011П")
    ops.append({"tool": "add_like", "as": f"s{i}", "args": {
        "projectid": P, "pageid": PG, "tplid": 43, "afterid": prev, "src_pageid": SRC[0], "src_recordid": SRC[1],
        "settings": {"margintop": "60px" if i == 0 else "48px", "marginbottom": "75px" if last else "0px",
                     "margintop_res_480": "40px" if i == 0 else "32px", "marginbottom_res_480": "45px" if last else "0px",
                     "descr_typo": "{\"styleid\":\"RtEJhxvF\"}"},
        "content": {"title": T(h), "descr": T(b)}}})
    prev = f"$s{i}"
for r in OLD:
    ops.append({"tool": "toggle_page_block_visibility", "args": {"projectid": P, "pageid": PG, "recordid": r}, "expect": "y"})
ops.append({"tool": "card_img", "args": {"projectid": P, "image_url": "https://raw.githubusercontent.com/ag107/kvt-website/main/media/IMG_0006.jpg",
            "alt": "Эксперт КВ-Техно осматривает разбитую переднюю часть машины",
            "targets": [[pg, r, "Страховая насчитала мало"] for pg, r in [(15162056, 7112218401), (429078809, 6364772001), (38117774, 7112217501), (38121450, 7112217801)]]}})
for pg in (PG, 15162056, 429078809, 38117774, 38121450):
    ops.append({"tool": "publish_page", "args": {"projectid": P, "pageid": pg}})
json.dump(ops, open(os.path.join(ROOT, "ops", "article-a02-write.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(ops), "разделов", len(secs))
for o in ops[1:3]: print(o["args"]["content"]["title"], "|", o["args"]["content"]["descr"][:300])
