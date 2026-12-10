#!/usr/bin/env python3
# KV-2026-12-10-01 п.5 и п.7: инвентарь ссылок и отступов по опубликованному HTML.
import csv, os, re, sys, html, json, subprocess
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor

BASE = "https://kv-techno.ru"
ROOT = "site_v2/sonnet"
PAGES_CSV = ROOT + "/tilda_pages.csv"
OUT_DIR = "/tmp/kvhtml"
os.makedirs(OUT_DIR, exist_ok=True)

# 16 оригиналов цен (добавлены 09-10.12, в старом CSV их нет)
PRICE_ORIGINALS = [458093109, 458095009, 458095409, 458095909, 458096209,
                   458096409, 458096709, 458096909, 458097409, 458098109,
                   458099009, 458099109, 458099709, 458100009, 458100209,
                   458100609]

pages = []
with open(PAGES_CSV, encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter=";"):
        if r["published"] != "да":
            continue
        alias = (r["alias"] or "").strip()
        pid = int(r["pageid"])
        path = "/" if pid == 19013450 else ("/" + alias if alias else "/page%s.html" % pid)
        pages.append({"pageid": pid, "path": path, "title": r["title"],
                      "folder": r["folder"], "role": r["role"]})
have = {p["pageid"] for p in pages}
for pid in PRICE_ORIGINALS:
    if pid not in have:
        pages.append({"pageid": pid, "path": "/shared-prices-%s" % pid,
                      "title": "SHARED · цены (оригинал)", "role": "shared",
                      "folder": "6 · Шапка, подвал, общие блоки (10254309)"})

# уточняем настоящий alias оригиналов по published HTML позже; пока — redirect/список
SLUG = {458093109: "shared-prices-e1", 458095009: "shared-prices-e2",
        458095409: "shared-prices-e3", 458095909: "shared-prices-e4",
        458096209: "shared-prices-e5", 458096409: "shared-prices-o1",
        458096709: "shared-prices-o2", 458096909: "shared-prices-o3",
        458097409: "shared-prices-o4", 458098109: "shared-prices-yu",
        458099009: "shared-prices-kvadro", 458099109: "shared-prices-oborud",
        458099709: "shared-prices-akcii", 458100009: "shared-prices-doplaty",
        458100209: "shared-prices-sudebnaya", 458100609: "shared-prices-zaliv"}
for p in pages:
    if p["pageid"] in SLUG:
        p["path"] = "/" + SLUG[p["pageid"]]

SPECIAL = {418694209: "header", 415637709: "footer"}


def fetch(p):
    url = BASE + p["path"]
    out = os.path.join(OUT_DIR, "%s.html" % p["pageid"])
    r = subprocess.run(["curl", "-s", "-L", "--max-time", "40",
                        "-A", "Mozilla/5.0 (kv-audit)", "-o", out,
                        "-w", "%{http_code}", url], capture_output=True, text=True)
    code = r.stdout.strip()
    try:
        code = int(code)
    except ValueError:
        code = 0
    return p, code, out


print("страниц:", len(pages), file=sys.stderr)
fetched = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for p, code, out in ex.map(fetch, pages):
        fetched[p["pageid"]] = (code, out)

REC_RE = re.compile(r'<div id="rec(\d+)"[^>]*>', re.S)
ATTR_STYLE = re.compile(r'style="([^"]*)"')
ATTR_CLASS = re.compile(r'class="([^"]*)"')
ATTR_TPL = re.compile(r'data-record-type="(\d+)"')
A_RE = re.compile(r'<a\b[^>]*href\s*=\s*["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', re.S | re.I)
TAG = re.compile(r"<[^>]+>")
ROBOTS = re.compile(r'<meta[^>]+name="robots"[^>]+content="([^"]*)"', re.I)


def norm_path(href):
    u = urlparse(html.unescape(href).strip())
    if u.netloc and u.netloc not in ("kv-techno.ru", "www.kv-techno.ru", "kv-techno.tilda.ws"):
        return None
    path = u.path or "/"
    if path.endswith("index.html"):
        path = path[:-10]
    return path or "/"


def parse_block(htmltext):
    """видимые блоки: список {rec, tplid, top, bottom, bg}"""
    blocks = []
    for m in REC_RE.finditer(htmltext):
        tag = m.group(0)
        rec = m.group(1)
        sm = ATTR_STYLE.search(tag)
        style = sm.group(1) if sm else ""
        tm = ATTR_TPL.search(tag)
        tpl = tm.group(1) if tm else ""
        cm = ATTR_CLASS.search(tag)
        cls = cm.group(1) if cm else ""
        top = bottom = None
        mt = re.search(r"padding-top:\s*([0-9.]+)px", style)
        mb = re.search(r"padding-bottom:\s*([0-9.]+)px", style)
        if mt:
            top = float(mt.group(1))
        if mb:
            bottom = float(mb.group(1))
        bg = re.search(r"background-color:\s*([^;\"]+)", style)
        blocks.append({"rec": rec, "tplid": tpl, "top": top, "bottom": bottom,
                       "bg": (bg.group(1).strip() if bg else ""), "cls": cls,
                       "start": m.start()})
    return blocks


headers = {"pages": [], "inbound": {}, "blocks": [], "store": [], "nosearch": {}}
hrefs_by_page = {}
header_links, footer_links = set(), set()

for p in pages:
    code, path = fetched[p["pageid"]]
    txt = open(path, encoding="utf-8", errors="ignore").read()
    noindex = False
    rm = ROBOTS.search(txt)
    if rm and "noindex" in rm.group(1).lower():
        noindex = True
    headers["nosearch"][p["pageid"]] = noindex
    links = set()
    for m in A_RE.finditer(txt):
        np = norm_path(m.group(1))
        if np:
            links.add(np)
            if p["pageid"] == 418694209:
                header_links.add(np)
            if p["pageid"] == 415637709:
                footer_links.add(np)
    hrefs_by_page[p["pageid"]] = links
    blocks = parse_block(txt)
    for b in blocks:
        headers["blocks"].append({"pageid": p["pageid"], "path": p["path"], "title": p["title"],
                                  "folder": p["folder"], "rec": b["rec"], "tplid": b["tplid"],
                                  "top": b["top"], "bottom": b["bottom"], "bg": b["bg"]})
    # магазин: rec с t-store внутри
    store_types = {"776", "786", "1025", "1024", "1102", "1119"}
    for b in blocks:
        seg = txt[b["start"]: txt.find('<div id="rec', b["start"] + 10) if txt.find('<div id="rec', b["start"] + 10) > 0 else len(txt)]
        if "t-store" in seg:
            titles = re.findall(r'class="t-store__card__title[^"]*"[^>]*>(.*?)<', seg, re.S)
            prices = re.findall(r'class="t-store__card__price[^"]*"[^>]*>(.*?)<', seg, re.S)

            def clean(x):
                return re.sub(r"\s+", " ", TAG.sub("", html.unescape(x))).strip()
            headers["store"].append({"pageid": p["pageid"], "path": p["path"],
                                     "rec": b["rec"], "tplid": b["tplid"],
                                     "titles": [clean(t) for t in titles],
                                     "prices": [clean(t) for t in prices]})

# входящие ссылки
path_by_id = {}
for p in pages:
    path_by_id[p["pageid"]] = p["path"]
for pid, links in hrefs_by_page.items():
    for lp in links:
        headers["inbound"].setdefault(lp, set()).add(pid)

with open("/tmp/audit.json", "w", encoding="utf-8") as f:
    json.dump({"pages": pages,
               "nosearch": headers["nosearch"],
               "blocks": headers["blocks"],
               "store": headers["store"],
               "inbound": {k: sorted(v) for k, v in headers["inbound"].items()},
               "header_links": sorted(header_links),
               "footer_links": sorted(footer_links),
               "codes": {str(pid): code for pid, (code, _) in fetched.items()}},
              f, ensure_ascii=False, indent=1)
print("готово: /tmp/audit.json", file=sys.stderr)
