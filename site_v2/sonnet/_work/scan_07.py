#!/usr/bin/env python3
# Разведка KV-2026-12-08-07: видимые блоки по живым страницам.
import csv, re, sys, json, ssl, urllib.request, concurrent.futures as cf
SSLCTX = ssl._create_unverified_context()

BASE = "https://kv-techno.ru/"
TARGETS = {"966116056", "962997186", "963007336"}
PAGES18 = {
 "38446750":"Э","38446758":"Э","38146035":"Э","38446728":"Э","38446732":"Э",
 "38446756":"Э","38465811":"Э","15092144":"Э","67221911":"Э",
 "38121450":"Ю","38117774":"Ю","38117786":"Ю",
 "38146036":"О","38146051":"О","71714203":"О","38146045":"О","38146041":"О","38145200":"О",
}

rows=[]
with open("site_v2/sonnet/tilda_pages.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter=";"):
        rows.append(r)

def url_for(r):
    alias=(r.get("alias") or "").strip().lstrip("/")
    if alias:
        return BASE+alias
    return BASE+"page"+r["pageid"]+".html"

def fetch(r):
    url=url_for(r)
    try:
        req=urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 scan"})
        with urllib.request.urlopen(req, timeout=25, context=SSLCTX) as resp:
            html=resp.read().decode("utf-8","replace")
            code=resp.status
    except Exception as e:
        return {"pageid":r["pageid"],"url":url,"err":str(e),"ids":[],"code":0,"faq":False}
    ids=set(re.findall(r'id="rec(\d+)"', html))
    faq = ("kv-faq-open" in html) or ("kv-faq" in html and "a[name=\"kv-faq" in html)
    return {"pageid":r["pageid"],"url":url,"err":"","ids":sorted(ids),"code":code,"faq":faq}

pub=[r for r in rows if (r.get("published") or "").strip().lower() in ("да","yes","1")]
print("published rows:", len(pub), file=sys.stderr)
res={}
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    for out in ex.map(fetch, pub):
        res[out["pageid"]]=out

# 1) где встречаются целевые recordid
print("== TARGETS ==")
for pid,o in sorted(res.items()):
    hit=TARGETS.intersection(o["ids"])
    if hit:
        print(pid, o["url"], "code",o["code"], "hits",sorted(hit))
# 2) видимые блоки 18 страниц
print("== 18 PAGES ==")
for pid,typ in PAGES18.items():
    o=res.get(pid)
    if not o:
        print(pid, typ, "NOT PUBLISHED/found")
        continue
    print(pid, typ, o["url"], "code",o["code"], "faq",o["faq"], "ids", " ".join(o["ids"]))
# 3) страницы с новым FAQ
print("== FAQ PAGES ==")
for pid,o in sorted(res.items()):
    if o["faq"]:
        print(pid, o["url"])
# dump
with open("site_v2/sonnet/_work/scan_07.json","w",encoding="utf-8") as f:
    json.dump(res,f,ensure_ascii=False)
