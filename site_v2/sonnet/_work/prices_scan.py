#!/usr/bin/env python3
"""Собрать все упоминания цен (₽ / руб) на опубликованных страницах из page_list_v5.csv.

Пишет site_v2/sonnet/data/prices_on_site.csv
Колонки: url;pageid;blockid;tplid;visible;fragment
Чат и подвал не считаем.
"""
import csv, os, re, sys, html, urllib.request, time, ssl

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
LIST = os.path.join(ROOT, 'site_v2/sonnet/page_list_v5.csv')
PAGES = os.path.join(ROOT, 'site_v2/sonnet/tilda_pages.csv')
OUT = os.path.join(ROOT, 'site_v2/sonnet/data/prices_on_site.csv')
BASE = 'https://kv-techno.tilda.ws'

# блоки чата и подвала — не считаем
EXCLUDE = {
    # чат
    6265520301, 6265530101, 6446719901,
    # подвал (оригиналы и Alias)
    6271139601, 6271145201, 6271153401,
    6185157701, 6185167501,
    6185170201, 6185171801, 6185172001,
}

REC = re.compile(r'<div id="rec(\d+)"([^>]*)>')
PRICE = re.compile(r'(₽|руб(?:\.|лей|ля|ль|ля)?)', re.IGNORECASE)
TAG = re.compile(r'<[^>]+>')
SCRIPT = re.compile(r'<(script|style)\b.*?</\1>', re.IGNORECASE | re.DOTALL)
WS = re.compile(r'\s+')


def page_map():
    m = {}
    with open(PAGES, newline='') as f:
        for r in csv.DictReader(f, delimiter=';'):
            m[r['alias'].strip('/')] = (r['pageid'], r['title'])
    return m


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (kv-prices-scan)'})
    ctx = ssl._create_unverified_context()
    with urllib.request.urlopen(req, timeout=60, context=ctx) as resp:
        return resp.status, resp.read().decode('utf-8', 'replace')


def text_of(fragment):
    s = SCRIPT.sub(' ', fragment)
    s = TAG.sub(' ', s)
    s = html.unescape(s)
    return WS.sub(' ', s).strip()


def main():
    pm = page_map()
    rows_out = []
    urls = []
    with open(LIST, newline='') as f:
        for r in csv.DictReader(f):
            u = r['url'].strip()
            if u:
                urls.append(u)

    for u in urls:
        url = BASE + u
        try:
            code, body = fetch(url + ('&' if '?' in url else '?') + 'nocache=' + str(int(time.time())))
        except Exception as e:
            print('ERR', u, e, file=sys.stderr)
            continue
        if code != 200:
            print('HTTP', code, u, file=sys.stderr)
            continue
        matches = list(REC.finditer(body))
        pageid = pm.get(u.strip('/'), ('', ''))[0]
        for i, m in enumerate(matches):
            bid = int(m.group(1))
            attrs = m.group(2)
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
            frag = body[start:end]
            tpl = re.search(r'data-record-type="(\d+)"', attrs)
            tplid = tpl.group(1) if tpl else ''
            visible = 'display:none' not in attrs.replace(' ', '') and 'hidden' not in attrs
            if bid in EXCLUDE:
                continue
            txt = text_of(frag)
            for pmatch in PRICE.finditer(txt):
                a = max(0, pmatch.start() - 40)
                b = min(len(txt), pmatch.end() + 40)
                frag80 = txt[a:b]
                rows_out.append([u, pageid, bid, tplid, 'да' if visible else 'нет', frag80])

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['url', 'pageid', 'blockid', 'tplid', 'visible', 'fragment'])
        w.writerows(rows_out)
    print('pages', len(urls), 'mentions', len(rows_out), '->', OUT)


if __name__ == '__main__':
    main()
