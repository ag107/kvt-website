#!/usr/bin/env python3
import csv, io
# страницы и их тип
T={"38446750":"Э","38446758":"Э","38146035":"Э","38446728":"Э","38446732":"Э","38446756":"Э","38465811":"Э","15092144":"Э","67221911":"Э","38121450":"Ю","38117774":"Ю","38117786":"Ю","38146036":"О","38146051":"О","71714203":"О","38146045":"О","38146041":"О","38145200":"О"}
common_remove={"A:rec609510895","A:rec609001928"}
extra={
 "15092144":{"A:rec962997186","A:rec963007336","A:rec826537169","1050"},
 "38465811":{"A:rec963007336","A:rec963044551","1050"},
 "67221911":{"A:rec964980231","A:rec964980321","A:rec348536920","A:rec966042166","A:rec1695918841","1050"},
}
def transform(pid,typ,blocks):
    toks=[t.strip() for t in blocks.split("→")] if blocks else []
    out=[]
    for t in toks:
        if t=="A:rec605579057":
            if typ in ("Э","Ю"):
                out.append("A:rec6476652301")
            continue
        if t=="A:rec764098206" and pid in ("15092144","67221911"):
            out.append("A:rec6476652301"); continue
        if t in common_remove or t in extra.get(pid,set()):
            continue
        out.append(t)
    return " → ".join(out)
rows=list(csv.DictReader(open("site_v2/sonnet/pages_inventory.csv",newline="",encoding="utf-8"),delimiter=";"))
fields=list(rows[0].keys())
changed=0
for r in rows:
    pid=r["pageid"]
    if pid in T:
        nb=transform(pid,T[pid],r.get("blocks",""))
        r["blocks"]=nb
        note=(r.get("note") or "").strip()
        add="KV-2026-12-08-07: скрыты v1-призывы/цены; кейсы → 6476652301"
        r["note"]=(note+("; " if note else "")+add)
        changed+=1
with open("site_v2/sonnet/pages_inventory.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=fields,delimiter=";",lineterminator="\n")
    w.writeheader(); w.writerows(rows)
print("inventory changed",changed)

# tilda_pages.csv: имя папки для 11127009
tp=list(csv.DictReader(open("site_v2/sonnet/tilda_pages.csv",newline="",encoding="utf-8"),delimiter=";"))
tf=list(tp[0].keys())
n=0
for r in tp:
    if "(11127009)" in (r.get("folder") or ""):
        r["folder"]=r["folder"].replace("0 · Удалить (11127009)","XXXX 0 · Удалить (11127009)")
        n+=1
with open("site_v2/sonnet/tilda_pages.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=tf,delimiter=";",lineterminator="\n")
    w.writeheader(); w.writerows(tp)
print("tilda_pages rows updated",n)
