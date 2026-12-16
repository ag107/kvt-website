#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Выгрузка Яндекс Метрики по /prices в CSV — без агента (16.12). Запуск из корня проекта:

    python3 scripts/metrika-export.py

По умолчанию: файл переменных ~/mcp/yandex-ads-mcp/.env (сервер Yandex MCP), счётчик 69311524 (kv-techno.ru).
Другие: --env <файл>, --counter <номер>.

Токен ищется по порядку: METRIKA_TOKEN, YD_METRIKA_TOKEN, YD_OAUTH_TOKEN — в файле --env,
затем в .env.local проекта, затем в переменных окружения. Пустые значения пропускаются.
Номер счётчика: METRIKA_COUNTER там же или `--counter <номер>`; нет — скрипт покажет список.

Результат: site_v2/sonnet/data/metrika/*.csv. В консоль — по строке на файл.
Ничего в Метрике не меняет (только чтение).
"""
import csv, io, json, os, sys, urllib.parse, urllib.request

OUT = "site_v2/sonnet/data/metrika"
D1, D2 = "2026-09-15", "2026-12-15"
F_PRICES = "ym:s:startURL=@'/prices'"
M = "ym:s:visits,ym:s:bounceRate,ym:s:pageDepth,ym:s:avgVisitDurationSeconds"

args = sys.argv[1:]
def arg(name):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else None
files = [f for f in (arg("--env") or "~/mcp/yandex-ads-mcp/.env", ".env.local") if f]
env = {}
for fn in files:
    fn = os.path.expanduser(fn)
    if not os.path.exists(fn):
        if fn != ".env.local": sys.exit("ОШИБКА: нет файла " + fn)
        continue
    for line in open(fn, encoding="utf-8"):
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.strip().split("=", 1); v = v.split(" #")[0].strip().strip('"').strip("'")
            if v and k.strip() not in env: env[k.strip()] = v
def pick(*names):
    for n in names:
        v = env.get(n) or os.environ.get(n)
        if v: return v
TOKEN = pick("METRIKA_TOKEN", "YD_METRIKA_TOKEN", "YD_OAUTH_TOKEN")
COUNTER = arg("--counter") or pick("METRIKA_COUNTER") or "69311524"  # kv-techno.ru
if not TOKEN:
    sys.exit("ОШИБКА: токен не найден (METRIKA_TOKEN / YD_METRIKA_TOKEN / YD_OAUTH_TOKEN)")

def get(url, params=None):
    """Запрос через curl: системные сертификаты macOS (у python.org-Python их может не быть).
    Токен передаётся curl через stdin (-K -), в списке процессов его не видно."""
    import subprocess
    if params: url += "?" + urllib.parse.urlencode(params)
    cfg = 'header = "Authorization: OAuth %s"\nurl = "%s"\n' % (TOKEN, url)
    r = subprocess.run(["curl", "-s", "-K", "-", "-w", "\n%{http_code}", "--max-time", "90"],
                       input=cfg, capture_output=True, text=True)
    body, _, code = r.stdout.rpartition("\n")
    if r.returncode != 0:
        return "ERROR сеть: curl %s %s" % (r.returncode, r.stderr.strip()[:200])
    if code != "200":
        return "ERROR %s %s" % (code, body[:300])
    return body.lstrip("\ufeff")

if not COUNTER:
    raw = get("https://api-metrika.yandex.net/management/v1/counters")
    if raw.startswith("ERROR"): sys.exit(raw)
    data = json.loads(raw)
    for c in data.get("counters", []):
        print(c["id"], c.get("site"), c.get("name"))
    sys.exit("Впишите номер нужного счётчика в .env.local: METRIKA_COUNTER=...")

os.makedirs(OUT, exist_ok=True)
goals_raw = get("https://api-metrika.yandex.net/management/v1/counter/%s/goals" % COUNTER)
if goals_raw.startswith("ERROR"):
    print("goals:", goals_raw[:200]); goals = []
else:
    goals = json.loads(goals_raw).get("goals", [])
with open(os.path.join(OUT, "goals.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";"); w.writerow(["id", "name", "type"])
    for g in goals: w.writerow([g["id"], g.get("name", ""), g.get("type", "")])
print("goals.csv:", len(goals), "целей")

REPORTS = {
    "prices_sources.csv": dict(dimensions="ym:s:lastTrafficSource", metrics=M, filters=F_PRICES),
    "prices_phrases.csv": dict(dimensions="ym:s:lastSearchPhrase", metrics=M, filters=F_PRICES, limit=300, sort="-ym:s:visits"),
    "prices_devices.csv": dict(dimensions="ym:s:deviceCategory", metrics=M, filters=F_PRICES),
    "prices_exit.csv": dict(dimensions="ym:s:endURL", metrics=M, filters=F_PRICES, limit=30, sort="-ym:s:visits"),
    "prices_weeks.csv": dict(dimensions="ym:s:startOfWeek", metrics=M, filters=F_PRICES, sort="ym:s:startOfWeek"),
    "site_weeks.csv": dict(dimensions="ym:s:startOfWeek", metrics=M + ",ym:s:pageviews", sort="ym:s:startOfWeek"),
    "site_devices_weeks.csv": dict(dimensions="ym:s:startOfWeek,ym:s:deviceCategory", metrics=M, sort="ym:s:startOfWeek", limit=100),
    "prices_start_urls.csv": dict(dimensions="ym:s:startURL", metrics=M, filters=F_PRICES, limit=50, sort="-ym:s:visits"),
    "compare_visits.csv": dict(dimensions="ym:s:startURLPath", metrics=M, limit=50,
        filters="ym:s:startURLPath=='/prices' OR ym:s:startURLPath=='/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp' OR ym:s:startURLPath=='/' OR ym:s:startURLPath=='/services/ekspertiza-zaliva-kvartiry'"),
}

for name, p in REPORTS.items():
    params = dict(ids=COUNTER, date1=D1, date2=D2, accuracy="full", **p)
    txt = get("https://api-metrika.yandex.net/stat/v1/data", params)
    if txt.startswith("ERROR"):
        print(name + ":", txt[:200]); continue
    d = json.loads(txt)
    dims = [x.split(":")[-1] for x in (p.get("dimensions") or "").split(",") if x]
    mets = [x.split(":")[-1] for x in p["metrics"].split(",")]
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(dims + mets)
        for row in d.get("data", []):
            w.writerow([(x.get("name") if x.get("name") is not None else x.get("id", "")) for x in row["dimensions"]]
                       + [round(v, 2) if isinstance(v, float) else v for v in row["metrics"]])
    print(name + ":", len(d.get("data", [])), "строк", "(выборка)" if d.get("sampled") else "")

# цели — пачками по 19 метрик (лимит API 20), столбцы — названия целей
def goals_table(name, extra):
    names = {str(g["id"]): g.get("name", "") for g in goals}
    ids = [str(g["id"]) for g in goals]
    rows, header_dims = {}, []
    for i in range(0, len(ids), 19):
        part = ids[i:i + 19]
        params = dict(ids=COUNTER, date1=D1, date2=D2, accuracy="full",
                      metrics=",".join("ym:s:goal%sreaches" % x for x in part))
        params.update(extra)
        txt = get("https://api-metrika.yandex.net/stat/v1/data", params)
        if txt.startswith("ERROR"):
            print(name + ":", txt[:200]); return
        for row in json.loads(txt).get("data", []):
            key = tuple((x.get("name") or x.get("id") or "") for x in row["dimensions"]) or ("всего",)
            rows.setdefault(key, {}).update({part[j]: v for j, v in enumerate(row["metrics"])})
    used = [x for x in ids if any(r.get(x) for r in rows.values())]
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["срез"] + [names[x] for x in used])
        for key, r in rows.items():
            w.writerow([" | ".join(key)] + [int(r.get(x, 0)) for x in used])
    print(name + ":", len(rows), "строк,", len(used), "целей с достижениями")

if goals:
    goals_table("prices_goals.csv", dict(filters=F_PRICES))
    goals_table("compare_goals.csv", dict(dimensions="ym:s:startURLPath", limit=50,
        filters="ym:s:startURLPath=='/prices' OR ym:s:startURLPath=='/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp' OR ym:s:startURLPath=='/' OR ym:s:startURLPath=='/services/ekspertiza-zaliva-kvartiry'"))


# воронка чата по неделям (весь сайт) и по страницам входа
if goals:
    chat = [g for g in goals if str(g.get("name", "")).startswith("Чат")]
    if chat:
        saved = goals
        goals = chat
        goals_table("chat_weeks.csv", dict(dimensions="ym:s:startOfWeek", sort="ym:s:startOfWeek", limit=100,
                                           date1="2026-10-01"))
        goals_table("chat_pages.csv", dict(dimensions="ym:s:startURLPath", limit=60))
        goals = saved
