#!/usr/bin/env python3
# KV-2026-12-10-03: повторный поиск «осмотр» + «офис/парковк» по опубликованным страницам.
# Текст видимых блоков: убираем <script>/<style>. Ловим близость (<=200 знаков).
import csv, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor

BASE = "https://kv-techno.ru"
ROOT = "site_v2/sonnet"
PAGES_CSV = ROOT + "/tilda_pages.csv"
OUT_DIR = "/tmp/kvhtml3b"
os.makedirs(OUT_DIR, exist_ok=True)

pages = []
with open(PAGES_CSV, encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter=";"):
        if r.get("published") != "да":
            continue
        alias = (r.get("alias") or "").strip()
        pid = int(r["pageid"])
        path = "/" if pid == 19013450 else ("/" + alias if alias else "/page%s.html" % pid)
        pages.append({"pageid": pid, "path": path, "title": r.get("title", ""),
                      "folder": r.get("folder", "")})

def fetch(p):
    out = os.path.join(OUT_DIR, "%s.html" % p["pageid"])
    r = subprocess.run(["curl","-s","-L","--max-time","45","-A","Mozilla/5.0 (kv-audit)",
                        "-o",out,"-w","%{http_code}", BASE + p["path"] + "?cb=1"],
                       capture_output=True, text=True)
    try: code=int(r.stdout.strip())
    except ValueError: code=0
    return p, code, out

res={}
with ThreadPoolExecutor(max_workers=8) as ex:
    for p,code,out in ex.map(fetch,pages): res[p["pageid"]]=(code,out)

REC_RE=re.compile(r'<div\s+id="rec(\d+)"[^>]*>',re.S)
SCRIPT=re.compile(r'<script\b.*?</script>',re.S|re.I)
STYLE=re.compile(r'<style\b.*?</style>',re.S|re.I)
TAG=re.compile(r'<[^>]+>')
S=re.compile(r'осмотр',re.I)
O=re.compile(r'офис|парковк',re.I)

rows=[]
for p in pages:
    code,out=res[p["pageid"]]
    if code!=200 or not os.path.exists(out): continue
    html=open(out,encoding='utf-8',errors='ignore').read()
    html=SCRIPT.sub(' ',html); html=STYLE.sub(' ',html)
    for m in S.finditer(html):
        s,e=m.start(),m.end()
        lo=max(0,s-200); hi=min(len(html),e+200)
        win=html[lo:hi]
        if not O.search(win): continue
        last=None
        for r in REC_RE.finditer(html,0,s): last=r
        rid=last.group(1) if last else '?'
        frag=re.sub(r'\s+',' ',TAG.sub(' ',html[max(0,s-90):s+120])).strip()
        rows.append((p["pageid"],p["path"],rid,frag))

# dedupe by page+rec+first 60 chars
seen=set(); uniq=[]
for pid,path,rid,frag in rows:
    k=(pid,rid,frag[:60])
    if k in seen: continue
    seen.add(k); uniq.append((pid,path,rid,frag))

print("всего совпадений:",len(rows),"уникальных:",len(uniq))
pages_with={}
for pid,path,rid,frag in uniq: pages_with.setdefault(pid,[]).append((rid,frag))
print("страниц:",len(pages_with))
import json
json.dump([{"pageid":pid,"path":path,"rid":rid,"frag":frag} for pid,path,rid,frag in uniq],
          open("/tmp/osmotr_scan.json","w"), ensure_ascii=False, indent=1)
# краткий вывод по страницам
for pid,path in sorted({(x[0],x[1]) for x in uniq}):
    recs=sorted({r for (pp,pa,r,f) in uniq if pp==pid})
    print(pid, path, "recs=", ",".join(recs))
