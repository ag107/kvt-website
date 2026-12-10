#!/usr/bin/env python3
# KV-2026-12-10-03: найти ВИДИМЫЕ экземпляры блоков про осмотр у офиса
# (1) Zero Block «Площадка недалеко от офиса» — оригинал 346686538
# (2) «Осмотр скрытых повреждений на партнёрском сервисе возле офиса» — оригинал 962997186
# Ищем в опубликованном HTML все страницы и вытаскиваем recordid блока-обёртки.
import csv, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor

BASE = "https://kv-techno.ru"
ROOT = "site_v2/sonnet"
PAGES_CSV = ROOT + "/tilda_pages.csv"
OUT_DIR = "/tmp/kvhtml3"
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
    url = BASE + p["path"]
    out = os.path.join(OUT_DIR, "%s.html" % p["pageid"])
    r = subprocess.run(["curl", "-s", "-L", "--max-time", "45",
                        "-A", "Mozilla/5.0 (kv-audit)", "-o", out,
                        "-w", "%{http_code}", url], capture_output=True, text=True)
    try:
        code = int(r.stdout.strip())
    except ValueError:
        code = 0
    return p, code, out

print("страниц published:", len(pages))
res = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for p, code, out in ex.map(fetch, pages):
        res[p["pageid"]] = (code, out)

# разметка: блоки <div id="recNNN" ...>
REC_RE = re.compile(r'<div\s+id="rec(\d+)"[^>]*>', re.S)
# фразы
PH = {
    "346686538": [r'недалеко от офиса', r'Площадка недалеко'],
    "962997186": [r'скрытых повреждений', r'партн[её]рском сервисе'],
}
ph_re = {k: re.compile("|".join(v), re.I) for k, v in PH.items()}
tag_re = re.compile(r"<[^>]+>")

def block_for_phrase(html, m):
    """recordid ближайшего <div id=recNNN>, открытого перед найденной фразой."""
    start = m.start()
    last = None
    for r in REC_RE.finditer(html, 0, start):
        last = r
    rid = last.group(1) if last else "?"
    s = max(0, start - 400)
    frag = tag_re.sub(" ", html[s:start + 260])
    frag = re.sub(r"\s+", " ", frag).strip()
    return rid, frag

hits = []
for pid, (code, out) in sorted(res.items()):
    if code != 200 or not os.path.exists(out):
        continue
    html = open(out, encoding="utf-8", errors="ignore").read()
    for key, rx in ph_re.items():
        found = list(rx.finditer(html))
        if not found:
            continue
        rids = set()
        for m in found:
            rid, frag = block_for_phrase(html, m)
            rids.add(rid)
        p = next(x for x in pages if x["pageid"] == pid)
        hits.append((pid, p["path"], key, sorted(rids), len(found)))

print("\n=== СОВПАДЕНИЯ (видимые) ===")
for pid, path, key, rids, n in hits:
    print("%s | %s | block=%s | recs=%s | n=%d" % (pid, path, key, ",".join(rids), n))
print("\nвсего страниц с совпадением:", len({h[0] for h in hits}))
