#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Поисковые фразы Метрики по страницам входа — без агента (21.12). Только чтение.

    python3 scripts/metrika-phrases.py --url /avtoyuristy --url /strahovye-spory
    python3 scripts/metrika-phrases.py --url /avtoyuristy --days 365

Токен и счётчик — как в metrika-export.py (~/mcp/yandex-ads-mcp/.env, затем .env.local, затем окружение;
METRIKA_TOKEN / YD_METRIKA_TOKEN / YD_OAUTH_TOKEN; счётчик METRIKA_COUNTER или 69311524).

Результат: site_v2/sonnet/data/metrika/phrases_<страница>.csv — фраза; визиты; отказы; глубина; время.
"""
import csv, datetime, json, os, subprocess, sys, urllib.parse

OUT = "site_v2/sonnet/data/metrika"
M = "ym:s:visits,ym:s:bounceRate,ym:s:pageDepth,ym:s:avgVisitDurationSeconds"
args = sys.argv[1:]
def arg(name, default=None):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default
urls = [args[i + 1] for i, a in enumerate(args) if a == "--url" and i + 1 < len(args)]
if not urls:
    sys.exit("Укажите страницы: --url /avtoyuristy [--url ...]")
days = int(arg("--days", "365"))

env = {}
for fn in (arg("--env", "~/mcp/yandex-ads-mcp/.env"), ".env.local"):
    fn = os.path.expanduser(fn)
    if os.path.exists(fn):
        for line in open(fn, encoding="utf-8"):
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.strip().split("=", 1); v = v.split(" #")[0].strip().strip('"').strip("'")
                if v and k.strip() not in env: env[k.strip()] = v
def pick(*names):
    for n in names:
        v = env.get(n) or os.environ.get(n)
        if v: return v
TOKEN = pick("METRIKA_TOKEN", "YD_METRIKA_TOKEN", "YD_OAUTH_TOKEN")
COUNTER = arg("--counter") or pick("METRIKA_COUNTER") or "69311524"
if not TOKEN:
    sys.exit("ОШИБКА: токен не найден (METRIKA_TOKEN / YD_METRIKA_TOKEN / YD_OAUTH_TOKEN)")

def get(url, params):
    url += "?" + urllib.parse.urlencode(params)
    cfg = 'header = "Authorization: OAuth %s"\nurl = "%s"\n' % (TOKEN, url)
    r = subprocess.run(["curl", "-s", "-K", "-", "-w", "\n%{http_code}", "--max-time", "90"],
                       input=cfg, capture_output=True, text=True)
    body, _, code = r.stdout.rpartition("\n")
    if r.returncode != 0: return "ERROR сеть: curl %s" % r.returncode
    if code != "200": return "ERROR %s %s" % (code, body[:300])
    return body.lstrip("\ufeff")

d2 = datetime.date.today() - datetime.timedelta(days=1)
d1 = d2 - datetime.timedelta(days=days)
os.makedirs(OUT, exist_ok=True)
for u in urls:
    params = dict(ids=COUNTER, date1=d1.isoformat(), date2=d2.isoformat(), accuracy="full",
                  dimensions="ym:s:lastSearchPhrase", metrics=M, limit=500, sort="-ym:s:visits",
                  filters="ym:s:startURLPath=='%s'" % u)
    txt = get("https://api-metrika.yandex.net/stat/v1/data", params)
    name = "phrases_%s.csv" % (u.strip("/").replace("/", "_") or "home")
    if txt.startswith("ERROR"):
        print(name + ":", txt[:200]); continue
    d = json.loads(txt)
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["фраза", "визиты", "отказы", "глубина", "время_с"])
        for row in d.get("data", []):
            w.writerow([row["dimensions"][0].get("name") or ""]
                       + [round(v, 2) if isinstance(v, float) else v for v in row["metrics"]])
    print(name + ":", len(d.get("data", [])), "строк", d1, "—", d2, "(выборка)" if d.get("sampled") else "")
