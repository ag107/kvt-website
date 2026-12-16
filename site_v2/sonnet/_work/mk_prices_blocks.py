import re, sys, json

raw = """[{"tplid":950,"recordid":350486147},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710027801,"recordid":6710197701},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710031701,"recordid":6710198201},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710044301,"recordid":6710198501},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710044401,"recordid":6710199101},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710078201,"recordid":6710200401},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710078301,"recordid":6710200501},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710055901,"recordid":6710200901},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710056001,"recordid":6710203101},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710059101,"recordid":6710203801},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710059201,"recordid":6710204601},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710064001,"recordid":6710205301},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710064101,"recordid":6710205601},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710073701,"recordid":6710206201},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710073801,"recordid":6710206301},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710072201,"recordid":6710207001},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710072301,"recordid":6710207601},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710068301,"recordid":6710208001},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710068401,"recordid":6710210201},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710065901,"recordid":6710210801},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710066001,"recordid":6710211101},{"tplid":121,"alias_original_tplid":650,"aliasrecord":6710091601,"recordid":6710211501},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6710092401,"recordid":6710212401},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710086601,"recordid":6710212801},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6710089201,"recordid":6710213501},{"tplid":215,"recordid":366704004},{"tplid":215,"recordid":1429406051},{"tplid":33,"recordid":1429369551},{"tplid":1040,"recordid":1375191921},{"tplid":121,"alias_original_tplid":43,"aliasrecord":6185157701,"recordid":6896149701},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6265520301,"recordid":6896149801},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6265530101,"recordid":6896149901},{"tplid":121,"alias_original_tplid":131,"aliasrecord":6446719901,"recordid":6896150001},{"tplid":121,"alias_original_tplid":106,"aliasrecord":6185167501,"recordid":6896150101},{"tplid":121,"alias_original_tplid":43,"aliasrecord":5859038701,"recordid":5861356401},{"tplid":121,"alias_original_tplid":131,"aliasrecord":5859038801,"recordid":5861361701},{"tplid":121,"alias_original_tplid":131,"aliasrecord":5859039001,"recordid":5861362201},{"tplid":121,"alias_original_tplid":106,"aliasrecord":5859039101,"recordid":5861362801},{"tplid":106,"recordid":751065206},{"tplid":215,"recordid":366697205},{"tplid":106,"recordid":936915226},{"tplid":33,"recordid":246511730},{"tplid":215,"recordid":751488099},{"tplid":121,"alias_original_tplid":792,"aliasrecord":964980136,"recordid":511580561},{"tplid":215,"recordid":383496373},{"tplid":121,"alias_original_tplid":792,"aliasrecord":964980146,"recordid":936948536},{"tplid":215,"recordid":751140026},{"tplid":121,"alias_original_tplid":792,"aliasrecord":964980286,"recordid":511585957},{"tplid":296,"recordid":352607577},{"tplid":215,"recordid":751140064},{"tplid":121,"alias_original_tplid":792,"aliasrecord":964980201,"recordid":936956256},{"tplid":215,"recordid":352711664},{"tplid":121,"alias_original_tplid":792,"aliasrecord":964980231,"recordid":559225506},{"tplid":1015,"recordid":936962076},{"tplid":396,"recordid":386153131},{"tplid":215,"recordid":352740054},{"tplid":121,"alias_original_tplid":792,"aliasrecord":964980256,"recordid":936979496},{"tplid":1015,"recordid":936976866},{"tplid":431,"recordid":352711542},{"tplid":33,"recordid":352729668},{"tplid":106,"recordid":936984846},{"tplid":431,"recordid":352722504},{"tplid":215,"recordid":248750662},{"tplid":121,"alias_original_tplid":792,"aliasrecord":964980326,"recordid":936990771},{"tplid":215,"recordid":751142826},{"tplid":121,"alias_original_tplid":792,"aliasrecord":964980331,"recordid":765271094},{"tplid":215,"recordid":366697490},{"tplid":121,"alias_original_tplid":248,"aliasrecord":366405512,"recordid":366406400},{"tplid":431,"recordid":352747965},{"tplid":215,"recordid":248750484},{"tplid":121,"alias_original_tplid":792,"aliasrecord":964980321,"recordid":352772552},{"tplid":121,"alias_original_tplid":503,"aliasrecord":348536920,"recordid":511570619},{"tplid":215,"recordid":248751571},{"tplid":690,"recordid":386154006},{"tplid":396,"recordid":386154297}]"""

recs = json.loads(raw)
html_ids = re.findall(r'id="rec(\d+)"', open("/tmp/prices.html", encoding="utf-8", errors="ignore").read())
from collections import Counter
cnt = Counter(html_ids)

rows = ["n;recordid;tplid;hidden;alias_of;title"]
missing = []
alias_n = 0
for i, r in enumerate(recs, 1):
    al = r.get("aliasrecord", "")
    if al:
        alias_n += 1
    probe = al if al else r["recordid"]
    # get_page_records вернул только tplid/recordid/aliasrecord: флага hidden нет.
    # "нет" — блок (или его оригинал) есть в опубликованном HTML, значит виден.
    # "не проверено" — в опубликованном HTML его нет: скрыт или не опубликован.
    if cnt.get(str(probe), 0):
        hid = "нет"
    else:
        hid = "не проверено"
        missing.append((i, r["recordid"], r["tplid"], probe))
    rows.append("%d;%d;%d;%s;%s;" % (i, r["recordid"], r["tplid"], hid, al))

open("site_v2/sonnet/data/prices_blocks.csv", "w", encoding="utf-8").write("\n".join(rows) + "\n")
print("rows:", len(recs), "aliases:", alias_n, "hidden=нет:", len(recs) - len(missing), "hidden=не проверено:", len(missing))
print("published-html ids:", len(html_ids), "unique:", len(cnt))
print("absent from published html:", len(missing))
for m in missing:
    print("  n=%d rec=%d tpl=%d probe=%s" % m)
