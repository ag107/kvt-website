#!/usr/bin/env python3
# KV-2026-12-09-02 п.2: внутренние ссылки на опубликованных страницах role=site.
import csv, re, subprocess, sys, json, html
from urllib.parse import urlparse, urljoin

BASE = "https://kv-techno.ru"
CSV_PAGES = "site_v2/sonnet/tilda_pages.csv"
CSV_LIST = "site_v2/sonnet/page_list_v5.csv"

def curl(url):
    r = subprocess.run(["curl", "-s", "-L", "--max-time", "30",
                        "-A", "Mozilla/5.0 (link-check)",
                        "-w", "\n===HTTP_CODE===%{http_code}", url],
                       capture_output=True, text=True)
    out = r.stdout
    m = out.rsplit("===HTTP_CODE===", 1)
    code = int(m[1]) if len(m) == 2 and m[1].strip().isdigit() else 0
    return m[0], code

# 1) страницы site + published из tilda_pages.csv
pages = []
with open(CSV_PAGES, encoding="utf-8") as f:
    for row in csv.DictReader(f, delimiter=";"):
        if row["role"] == "site" and row["published"] == "да":
            alias = row["alias"].strip()
            path = "/" + alias if alias else "/page%s.html" % row["pageid"]
            pages.append({"pageid": row["pageid"], "title": row["title"], "path": path})
print("site+published страниц в CSV:", len(pages), file=sys.stderr)

# 2) адреса из page_list_v5.csv с decision
addr = {}
with open(CSV_LIST, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        u = (row.get("url") or "").strip()
        if u:
            addr[u] = {"decision": (row.get("decision") or "").strip(),
                       "now": (row.get("now") or "").strip()}
print("адресов в page_list_v5.csv:", len(addr), file=sys.stderr)

A_RE = re.compile(r"<a\b[^>]*href\s*=\s*[\"']([^\"'#]+)[\"'][^>]*>(.*?)</a>", re.S | re.I)
TAG = re.compile(r"<[^>]+>")

links = {}  # href -> list of {page, text}
for p in pages:
    url = BASE + p["path"]
    body, code = curl(url)
    if code != 200:
        print("СТРАНИЦА НЕ 200: %s -> %s (%s)" % (p["path"], code, url), file=sys.stderr)
    for m in A_RE.finditer(body):
        href = html.unescape(m.group(1)).strip()
        text = TAG.sub("", m.group(2))
        text = html.unescape(text).strip()
        text = re.sub(r"\s+", " ", text)[:80]
        if not href or href.startswith(("javascript:", "mailto:", "tel:", "data:")):
            continue
        u = urlparse(href)
        internal = (u.netloc in ("", "kv-techno.ru", "www.kv-techno.ru",
                                 "kv-techno.tilda.ws"))
        if u.scheme and u.scheme not in ("http", "https"):
            continue
        if not internal:
            continue
        path = u.path or "/"
        if u.query:
            path += "?" + u.query
        links.setdefault(path, []).append(
            {"page": p["path"], "text": text, "raw": href})

print("уникальных внутренних адресов:", len(links), file=sys.stderr)

results = []
for path in sorted(links):
    # ключ ссылки — путь (домен своей/sites нормализован к kv-techno.ru)
    full = BASE + path if path.startswith("/") else urljoin(BASE, path)
    _, code = curl(full)
    known = addr.get(path)
    results.append({"href": path, "code": code,
                    "in_list": bool(known),
                    "decision": known["decision"] if known else "",
                    "count": len(links[path]),
                    "samples": links[path][:3]})
    print("%s %s (x%d)%s" % (code, path, len(links[path]),
          " | " + known["decision"] if known else " | нет в списке"), file=sys.stderr)

with open("/tmp/linkcheck.json", "w", encoding="utf-8") as f:
    json.dump({"pages": pages, "results": results}, f, ensure_ascii=False, indent=1)
bad = [r for r in results if r["code"] != 200]
print("\nВСЕГО адресов:", len(results), "| не-200:", len(bad), file=sys.stderr)