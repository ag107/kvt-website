#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Выгрузка Яндекс Метрики по /prices в CSV — без агента (16.12). Запуск из корня проекта:

    python3 scripts/metrika-export.py

Нужно в .env.local (рядом с GITHUB_TOKEN):
    METRIKA_TOKEN=<OAuth-токен с правом metrika:read>
    METRIKA_COUNTER=<номер счётчика>        # если нет — скрипт покажет список счётчиков

Результат: site_v2/sonnet/data/metrika/*.csv. В консоль — по строке на файл.
Ничего в Метрике не меняет (только чтение).
"""
import csv, io, json, os, sys, urllib.parse, urllib.request

OUT = "site_v2/sonnet/data/metrika"
D1, D2 = "2026-09-15", "2026-12-15"
F_PRICES = "ym:s:startURL=@'/prices'"
M = "ym:s:visits,ym:s:bounceRate,ym:s:pageDepth,ym:s:avgVisitDurationSeconds"

env = {}
if os.path.exists(".env.local"):
    for line in open(".env.local", encoding="utf-8"):
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.strip().split("=", 1); env[k.strip()] = v.strip().strip('"').strip("'")
TOKEN = os.environ.get("METRIKA_TOKEN") or env.get("METRIKA_TOKEN")
COUNTER = os.environ.get("METRIKA_COUNTER") or env.get("METRIKA_COUNTER")
if not TOKEN:
    sys.exit("ОШИБКА: нет METRIKA_TOKEN в .env.local")

def get(url, params=None):
    if params: url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "OAuth " + TOKEN})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read().decode("utf-8-sig")
    except urllib.error.HTTPError as e:
        return "ERROR %s %s" % (e.code, e.read().decode("utf-8", "replace")[:300])

if not COUNTER:
    data = json.loads(get("https://api-metrika.yandex.net/management/v1/counters"))
    for c in data.get("counters", []):
        print(c["id"], c.get("site"), c.get("name"))
    sys.exit("Впишите номер нужного счётчика в .env.local: METRIKA_COUNTER=...")

os.makedirs(OUT, exist_ok=True)
goals_raw = get("https://api-metrika.yandex.net/management/v1/counter/%s/goals" % COUNTER)
goals = [] if goals_raw.startswith("ERROR") else json.loads(goals_raw).get("goals", [])
with open(os.path.join(OUT, "goals.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";"); w.writerow(["id", "name", "type"])
    for g in goals: w.writerow([g["id"], g.get("name", ""), g.get("type", "")])
print("goals.csv:", len(goals), "целей")

gm = ",".join("ym:s:goal%dreaches" % g["id"] for g in goals[:18])  # API: до 20 метрик
REPORTS = {
    "prices_sources.csv": dict(dimensions="ym:s:lastTrafficSource", metrics=M, filters=F_PRICES),
    "prices_phrases.csv": dict(dimensions="ym:s:lastSearchPhrase", metrics=M, filters=F_PRICES, limit=300, sort="-ym:s:visits"),
    "prices_devices.csv": dict(dimensions="ym:s:deviceCategory", metrics=M, filters=F_PRICES),
    "prices_exit.csv": dict(dimensions="ym:s:endURL", metrics=M, filters=F_PRICES, limit=30, sort="-ym:s:visits"),
    "prices_weeks.csv": dict(dimensions="ym:s:startOfWeek", metrics=M, filters=F_PRICES, sort="ym:s:startOfWeek"),
    "prices_start_urls.csv": dict(dimensions="ym:s:startURL", metrics=M, filters=F_PRICES, limit=50, sort="-ym:s:visits"),
}
if gm:
    REPORTS["prices_goals.csv"] = dict(metrics="ym:s:visits," + gm, filters=F_PRICES)
    REPORTS["compare_goals.csv"] = dict(
        dimensions="ym:s:startURLPath", metrics="ym:s:visits," + gm, limit=40, sort="-ym:s:visits")

for name, p in REPORTS.items():
    params = dict(ids=COUNTER, date1=D1, date2=D2, accuracy="full", **p)
    txt = get("https://api-metrika.yandex.net/stat/v1/data.csv", params)
    if txt.startswith("ERROR"):
        print(name + ":", txt[:200]); continue
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(txt.replace(",", ";") if txt.count(";") == 0 else txt)
    print(name + ":", max(0, len(txt.strip().splitlines()) - 2), "строк")
