#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Снимок сайта для архитектора (15.12). Только чтение: curl по опубликованным страницам.
Ничего в Tilda не меняет. Запуск из корня проекта:

    python3 scripts/site-snapshot.py

Результат: site_v2/sonnet/data/snapshot/part-NN.json (JSON Lines) (по ~800 КБ), одна строка = одна страница:
  url, pageid, code, html_bytes, title, description, h1, words,
  scripts_inline_bytes, styles_inline_bytes, ext_scripts[], ext_css[],
  blocks[]: rec, tpl, cls (классы обёртки), pad (padding-top/bottom из style),
            h (заголовки h1–h3 блока), text (первые 400 знаков), rub (число «₽»),
            links (внутренние адреса), anchors (#якоря)
Скрытые в Tilda блоки в опубликованном HTML отсутствуют — их в снимке нет.

В консоль печатает только итог (5 строк).
"""
import csv, html, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

BASE = "https://kv-techno.ru"
PAGES_CSV = "site_v2/sonnet/tilda_pages.csv"
OUT = "site_v2/sonnet/data/snapshot"
TMP = "/tmp/kvsnap"
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

REC = re.compile(r'<div\s+id="rec(\d+)"([^>]*)>', re.S)
ATTR = lambda name: re.compile(name + r'="([^"]*)"')
TPL, CLS, STY = ATTR('data-record-type'), ATTR('class'), ATTR('style')
TAG = re.compile(r'<[^>]+>')
HN = re.compile(r'<h([1-3])[^>]*>(.*?)</h\1>', re.S | re.I)
HREF = re.compile(r'href="([^"]+)"')
JSLINK = re.compile(r'"link"\s*:\s*"([^"]+)"')
SCRIPT = re.compile(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', re.S | re.I)
STYLE = re.compile(r'<style[^>]*>(.*?)</style>', re.S | re.I)
EXTJS = re.compile(r'<script[^>]+src="([^"]+)"', re.I)
EXTCSS = re.compile(r'<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"|<link[^>]+href="([^"]+\.css[^"]*)"', re.I)
TITLE = re.compile(r'<title>(.*?)</title>', re.S | re.I)
IMG = re.compile(r'(?:data-original|src|data-img-zoom-url|data-content-cover-bg)="(https://[^"]+\.(?:jpe?g|png|webp|svg|gif))"', re.I)
DESC = re.compile(r'<meta\s+name="description"\s+content="([^"]*)"', re.I)

BR = re.compile(r'<br\s*/?>|</(p|div|li|h[1-6]|tr|td)>', re.I)
def clean_lines(x):
    x = BR.sub('\n', x or '')
    x = html.unescape(TAG.sub(' ', x))
    lines = [re.sub(r'[ \t]+', ' ', l).strip() for l in x.split('\n')]
    return '\n'.join(l for l in lines if l)

def clean(x):
    return re.sub(r'\s+', ' ', TAG.sub(' ', html.unescape(x or ''))).strip()

def internal(u):
    u = html.unescape(u).strip()
    for d in ("https://kv-techno.ru", "http://kv-techno.ru", "https://kv-techno.tilda.ws"):
        if u.startswith(d): u = u[len(d):] or "/"
    if u.startswith("/") and not u.startswith("//"):
        return u.split("?")[0]
    return None

def parse(txt):
    body = txt
    ms = list(REC.finditer(body))
    blocks = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(body)
        seg = body[m.end():end]
        a = m.group(2)
        tpl = (TPL.search(a) or [None, ""])[1] if TPL.search(a) else ""
        cls = CLS.search(a).group(1) if CLS.search(a) else ""
        sty = STY.search(a).group(1) if STY.search(a) else ""
        pad = re.findall(r'padding-(top|bottom):\s*(\d+)px', sty)
        noscript = SCRIPT.sub(' ', STYLE.sub(' ', seg))
        text = clean(noscript)
        links, anchors = set(), set()
        for u in HREF.findall(seg) + JSLINK.findall(seg):
            if u.startswith('#'): anchors.add(u.split('?')[0]); continue
            iu = internal(u)
            if iu:
                if '#' in iu: anchors.add('#' + iu.split('#', 1)[1]); iu = iu.split('#')[0] or '/'
                links.add(iu)
        blocks.append({
            "rec": m.group(1), "tpl": tpl, "cls": cls[:120],
            "pad": {k: int(v) for k, v in pad},
            "h": [clean(h)[:120] for _, h in HN.findall(seg)][:6],
            "text": text if FULL else text[:400], "rub": text.count('₽'),
            **({"lines": clean_lines(noscript), "imgs": sorted(set(IMG.findall(seg)))[:40]} if FULL else {}),
            "links": sorted(links)[:40], "anchors": sorted(anchors)[:20],
        })
    head_title = TITLE.search(txt); d = DESC.search(txt)
    h1 = [clean(h) for n, h in HN.findall(txt) if n == '1']
    full = clean(SCRIPT.sub(' ', STYLE.sub(' ', txt)))
    return {
        "html_bytes": len(txt.encode('utf-8')),
        "title": clean(head_title.group(1)) if head_title else "",
        "description": html.unescape(d.group(1)) if d else "",
        "h1": h1[:3], "words": len(full.split()),
        "scripts_inline_bytes": sum(len(s.encode('utf-8')) for s in SCRIPT.findall(txt)),
        "styles_inline_bytes": sum(len(s.encode('utf-8')) for s in STYLE.findall(txt)),
        "ext_scripts": sorted(set(EXTJS.findall(txt)))[:60],
        "ext_css": sorted({a or b for a, b in EXTCSS.findall(txt)})[:30],
        "blocks": blocks,
    }

ARGS = sys.argv[1:]
FULL = "--full" in ARGS
ONLY = ARGS[ARGS.index("--page") + 1].split(",") if "--page" in ARGS else None
pages = []
with open(PAGES_CSV, encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        if r.get('published') != 'да':
            continue
        pid = int(r['pageid']); alias = (r.get('alias') or '').strip()
        path = '/' if pid == 19013450 else ('/' + alias if alias else '/page%s.html' % pid)
        if ONLY and path not in ONLY: continue
        pages.append({"pageid": pid, "url": path, "folder": r.get('folder', '')})

def fetch(p):
    out = os.path.join(TMP, "%s.html" % p['pageid'])
    r = subprocess.run(["curl", "-s", "-L", "--max-time", "45", "-A", "Mozilla/5.0 (kv-snapshot)",
                        "-o", out, "-w", "%{http_code}", BASE + p['url']],
                       capture_output=True, text=True)
    try: code = int(r.stdout.strip())
    except ValueError: code = 0
    rec = dict(p, code=code)
    if code == 200 and os.path.exists(out):
        with open(out, encoding='utf-8', errors='replace') as fh:
            rec.update(parse(fh.read()))
    if code == 200 and not rec.get('blocks') and p.get('_try', 0) < 3:  # защита от ботов отдала заглушку
        import time; time.sleep(5)
        return fetch(dict(p, _try=p.get('_try', 0) + 1))
    rec.pop('_try', None)
    return rec

with ThreadPoolExecutor(max_workers=1 if ONLY else 8) as ex:
    recs = list(ex.map(fetch, pages))

if ONLY:
    for rec in recs:
        name = "page_" + (rec['url'].strip("/").replace("/", "_") or "home") + ".json"
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
            json.dump([rec], fh, ensure_ascii=False, indent=1)
        print(name + ":", len(rec.get('blocks', [])), "блоков")
    sys.exit(0)
for fn in os.listdir(OUT):
    if fn.startswith('part-'): os.remove(os.path.join(OUT, fn))
part, size, n = 1, 0, 0
fh = open(os.path.join(OUT, "part-%02d.json" % part), "w", encoding="utf-8")
for rec in recs:
    line = json.dumps(rec, ensure_ascii=False) + "\n"
    b = len(line.encode('utf-8'))
    if size + b > 800_000 and size:
        fh.close(); part += 1; size = 0
        fh = open(os.path.join(OUT, "part-%02d.json" % part), "w", encoding="utf-8")
    fh.write(line); size += b; n += 1
fh.close()

ok = sum(1 for r in recs if r['code'] == 200)
print("страниц:", len(recs), "· 200:", ok, "· не 200:", len(recs) - ok)
print("файлов:", part, "→", OUT)
print("блоков:", sum(len(r.get('blocks', [])) for r in recs))
print("не 200:", ", ".join("%s %s" % (r['url'], r['code']) for r in recs if r['code'] != 200)[:400] or "—")
