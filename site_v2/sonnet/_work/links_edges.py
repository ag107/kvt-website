#!/usr/bin/env python3
# KV-2026-12-10-04: рёбра внутренних ссылок из опубликованного HTML (166 страниц).
# Только чтение Tilda; результат — site_v2/sonnet/data/links_edges.csv
import csv, os, re, sys, html, json, subprocess
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor

BASE = "https://kv-techno.ru"
ROOT = "site_v2/sonnet"
PAGES_CSV = ROOT + "/tilda_pages.csv"
OUT_CSV = ROOT + "/data/links_edges.csv"
OUT_DIR = "/tmp/kvedge"
os.makedirs(OUT_DIR, exist_ok=True)

DOMAINS = {"kv-techno.ru", "www.kv-techno.ru", "kv-techno.tilda.ws"}

# id блоков шапки / подвала / мобильной полосы в опубликованном HTML (одинаковы на всех страницах)
HEADER_IDS = {"6227000501", "6226999501", "6271696401"}          # ряд 1272, каталог ME500A, поиск 985
MOBILE_IDS = {"6271695701", "6271153401"}                        # полоса телефона 1272_3, ME503 (975)
FOOTER_IDS = {"6185157701", "6265520301", "6265530101", "6446719901",
              "6185167501", "6271139601", "6271145201"}          # 43, 3×чат, 106, 977, 106
SHARED_PAGE = 14984444                                           # /contact — есть все блоки шапки/подвала
CATALOG_BLOCK = "6226999501"

PRICE_ORIGINALS = {
    458093109: "shared-prices-e1", 458095009: "shared-prices-e2", 458095409: "shared-prices-e3",
    458095909: "shared-prices-e4", 458096209: "shared-prices-e5", 458096409: "shared-prices-o1",
    458096709: "shared-prices-o2", 458096909: "shared-prices-o3", 458097409: "shared-prices-o4",
    458098109: "shared-prices-yu", 458099009: "shared-prices-kvadro", 458099109: "shared-prices-oborud",
    458099709: "shared-prices-akcii", 458100009: "shared-prices-doplaty",
    458100209: "shared-prices-sudebnaya", 458100609: "shared-prices-zaliv",
}

REC_RE = re.compile(r'<div\s+id="rec(\d+)"[^>]*>', re.S)
ATTR_TPL = re.compile(r'data-record-type="(\d+)"')
A_RE = re.compile(r'<a\b[^>]*?href\s*=\s*(["\'])(.*?)\1[^>]*>(.*?)</a>', re.S | re.I)
TAG = re.compile(r'<[^>]+>')
SCRIPT = re.compile(r'<script\b.*?</script>', re.S | re.I)
STYLE = re.compile(r'<style\b.*?</style>', re.S | re.I)

# ---------- страницы ----------
pages = []
with open(PAGES_CSV, encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter=";"):
        if r.get("published") != "да":
            continue
        alias = (r.get("alias") or "").strip()
        pid = int(r["pageid"])
        path = "/" if pid == 19013450 else ("/" + alias if alias else "/page%s.html" % pid)
        pages.append({"pageid": pid, "path": path})
have = {p["pageid"] for p in pages}
for pid, slug in PRICE_ORIGINALS.items():
    if pid not in have:
        pages.append({"pageid": pid, "path": "/" + slug})


def fetch(p):
    out = os.path.join(OUT_DIR, "%s.html" % p["pageid"])
    r = subprocess.run(["curl", "-s", "-L", "--max-time", "45", "-A", "Mozilla/5.0 (kv-audit)",
                        "-o", out, "-w", "%{http_code}", BASE + p["path"] + "?cb=1"],
                       capture_output=True, text=True)
    try: code = int(r.stdout.strip())
    except ValueError: code = 0
    return p, code, out


print("страниц:", len(pages), file=sys.stderr)
html_by = {}
codes = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for p, code, out in ex.map(fetch, pages):
        html_by[p["pageid"]] = out
        codes[p["pageid"]] = code


def norm(href):
    href = html.unescape(href or "").strip()
    if not href or href.startswith("#"):
        return None
    low = href.lower()
    if low.startswith(("tel:", "mailto:", "sms:", "javascript:", "whatsapp:", "telegram:",
                       "viber:", "tg:", "skype:")):
        return None
    if href.startswith("//"):
        return None
    u = urlparse(href)
    if u.scheme in ("http", "https"):
        if u.netloc not in DOMAINS:
            return None
        path = u.path or "/"
    elif u.scheme == "":
        path = u.path
    else:
        return None
    path = path.split("?")[0].split("#")[0]
    if not path:
        return None
    if not path.startswith("/"):
        path = "/" + path
    if path.endswith("index.html"):
        path = path[:-10] or "/"
    # мусор из шаблонов: плейсхолдеры CMS, JS-склейки, чистые числа
    if "{{" in path or "}}" in path or "[" in path or "]" in path or any(ch in path for ch in "'\"+ ") or re.fullmatch(r"/\d+", path):
        return None
    if re.search(r"\.(jpe?g|png|gif|svg|webp|avif|pdf|zip|rar|mp4|mov|css|js|ico|woff2?|xml|txt)$",
                 path, re.I):
        return None
    return path


def clean(x):
    return re.sub(r"\s+", " ", TAG.sub(" ", html.unescape(x or ""))).strip()[:60]


def blocks_of(txt):
    ms = list(REC_RE.finditer(txt))
    out = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(txt)
        tm = ATTR_TPL.search(m.group(0))
        out.append({"rec": m.group(1), "tplid": tm.group(1) if tm else "",
                    "seg": txt[m.end():end]})
    return out


def links_in(seg):
    seg = STYLE.sub(" ", SCRIPT.sub(" ", seg))
    res = []
    for m in A_RE.finditer(seg):
        to = norm(m.group(2))
        if to:
            res.append((to, clean(m.group(3))))
    return res


def catalog_links(txt):
    """JSON каталога ME500A: t_init("6226999501", [ ... ]) — рекурсивно по submenu."""
    i = txt.find('("%s",' % CATALOG_BLOCK)
    if i < 0:
        return []
    j = txt.find("[", i)
    if j < 0:
        return []
    depth = 0; k = j
    while k < len(txt):
        c = txt[k]
        if c == "[": depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0: break
        k += 1
    try:
        data = json.loads(txt[j:k + 1])
    except Exception:
        return []
    out = []

    def walk(items):
        for it in items:
            if not isinstance(it, dict):
                continue
            to = norm(it.get("link") or "")
            if to:
                out.append((to, clean(it.get("title") or "")))
            sub = it.get("submenu")
            if isinstance(sub, list):
                walk(sub)
    walk(data)
    return out


edges = set()    # (from, to, zone, blockid, tplid, anchor)

# ---------- шапка / подвал / мобильные: ОДИН раз ----------
shared_txt = open(html_by[SHARED_PAGE], encoding="utf-8", errors="ignore").read()
for b in blocks_of(shared_txt):
    rid = b["rec"]
    if rid in HEADER_IDS or rid == "6271695701":
        frm = "HEADER"
        zone = "mobile" if rid in MOBILE_IDS else "header"
    elif rid in FOOTER_IDS or rid == "6271153401":
        frm = "FOOTER"
        zone = "mobile" if rid in MOBILE_IDS else "footer"
    else:
        continue
    for to, anchor in links_in(b["seg"]):
        edges.add((frm, to, zone, rid, b["tplid"], anchor))
    if rid == CATALOG_BLOCK:
        for to, anchor in catalog_links(shared_txt):
            edges.add((frm, to, zone, rid, b["tplid"], anchor))

# ---------- body по каждой странице ----------
for p in pages:
    if codes.get(p["pageid"]) != 200:
        continue
    txt = open(html_by[p["pageid"]], encoding="utf-8", errors="ignore").read()
    for b in blocks_of(txt):
        if b["rec"] in HEADER_IDS or b["rec"] in MOBILE_IDS or b["rec"] in FOOTER_IDS:
            continue
        for to, anchor in links_in(b["seg"]):
            edges.add((p["path"], to, "body", b["rec"], b["tplid"], anchor))

edges = sorted(edges)
os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["from_url", "to_url", "zone", "blockid", "tplid", "anchor"])
    w.writerows(edges)

# ---------- сводка ----------
from collections import Counter
zone_counts = Counter(e[2] for e in edges)
body_from_home = sorted({(e[1], e[5]) for e in edges if e[0] == "/" and e[2] == "body"})

# ---------- битые ссылки ----------
all_pages = []
with open(PAGES_CSV, encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter=";"):
        a = (r.get("alias") or "").strip()
        pid = int(r["pageid"])
        path = "/" if pid == 19013450 else ("/" + a if a else "/page%s.html" % pid)
        all_pages.append({"path": path, "published": r.get("published") == "да", "title": r.get("title", "")})
path_meta = {p["path"]: p for p in all_pages}
for pid, slug in PRICE_ORIGINALS.items():
    path_meta["/" + slug] = {"path": "/" + slug, "published": True, "title": "SHARED · цены (оригинал)"}

targets = sorted({e[1] for e in edges})


def status(path):
    r = subprocess.run(["curl", "-s", "-o", "/dev/null", "--max-time", "30",
                        "-A", "Mozilla/5.0 (kv-audit)", "-w", "%{http_code}",
                        BASE + path], capture_output=True, text=True)
    code = r.stdout.strip()
    final = code
    if code.startswith("3"):
        r2 = subprocess.run(["curl", "-s", "-L", "-o", "/dev/null", "--max-time", "30",
                             "-A", "Mozilla/5.0 (kv-audit)", "-w", "%{http_code}",
                             BASE + path], capture_output=True, text=True)
        final = r2.stdout.strip()
    return code, final


status_by = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for path, sc in zip(targets, ex.map(status, targets)):
        status_by[path] = sc

broken = []
unpublished_targets = []
for t in targets:
    meta = path_meta.get(t)
    raw, final = status_by.get(t, ("?", "?"))
    if meta and not meta["published"]:
        unpublished_targets.append({"to_url": t, "title": meta["title"], "http": raw})
    if final != "200":
        broken.append({"to_url": t, "raw": raw, "final": final,
                       "known": (meta["title"] if meta else None)})

report = {
    "pages": len(pages),
    "edges": len(edges),
    "zone_counts": dict(zone_counts),
    "home_body": body_from_home,
    "targets": len(targets),
    "broken": broken,
    "unpublished_targets": unpublished_targets,
}
json.dump(report, open("/tmp/links_report.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: report[k] for k in ("pages", "edges", "zone_counts", "targets")},
                 ensure_ascii=False))
print("home_body:", len(body_from_home))
print("broken:", len(broken), "unpublished_targets:", len(unpublished_targets))
print("★ готово:", OUT_CSV)
