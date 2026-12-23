#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Разведка замеров для сквозной аналитики (задача KV-2026-12-21-01). Только чтение — в Метрике ничего не меняет.
Запуск из корня проекта:

    python3 scripts/metrika-tracking.py

Токен и счётчик — как у metrika-export.py: ~/mcp/yandex-ads-mcp/.env, затем .env.local
(METRIKA_TOKEN / YD_METRIKA_TOKEN / YD_OAUTH_TOKEN; METRIKA_COUNTER, по умолчанию 69311524).
Период: --from 2026-09-22 --to 2026-12-20 (по умолчанию последние 90 дней до 20.12).

Результат: site_v2/sonnet/data/metrika/tracking_*.csv и tracking_counter.json. В консоль — по строке на файл.
"""
import csv, json, os, subprocess, sys, urllib.parse

OUT = "site_v2/sonnet/data/metrika"
args = sys.argv[1:]
def arg(name, default=None):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default
D1, D2 = arg("--from", "2026-09-22"), arg("--to", "2026-12-20")
PREFIX = arg("--prefix", "tracking")  # другой счётчик — другой префикс файлов, чтобы не затереть основные

env = {}
for fn in (arg("--env") or "~/mcp/yandex-ads-mcp/.env", ".env.local"):
    fn = os.path.expanduser(fn)
    if not os.path.exists(fn):
        continue
    for line in open(fn, encoding="utf-8"):
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.strip().split("=", 1)
            v = v.split(" #")[0].strip().strip('"').strip("'")
            if v and k.strip() not in env:
                env[k.strip()] = v
def pick(*names):
    for n in names:
        v = env.get(n) or os.environ.get(n)
        if v:
            return v
TOKEN = pick("METRIKA_TOKEN", "YD_METRIKA_TOKEN", "YD_OAUTH_TOKEN")
COUNTER = arg("--counter") or pick("METRIKA_COUNTER") or "69311524"
if not TOKEN:
    sys.exit("ОШИБКА: токен не найден (METRIKA_TOKEN / YD_METRIKA_TOKEN / YD_OAUTH_TOKEN)")

def get(url, params=None):
    """curl, токен через stdin — в списке процессов и в выводе его нет."""
    if params:
        url += "?" + urllib.parse.urlencode(params)
    cfg = 'header = "Authorization: OAuth %s"\nurl = "%s"\n' % (TOKEN, url)
    r = subprocess.run(["curl", "-s", "-K", "-", "-w", "\n%{http_code}", "--max-time", "90"],
                       input=cfg, capture_output=True, text=True)
    body, _, code = r.stdout.rpartition("\n")
    if r.returncode != 0:
        return None, "сеть: curl %s" % r.returncode
    if code != "200":
        return None, "HTTP %s %s" % (code, body[:200])
    return json.loads(body.lstrip("\ufeff")), None

os.makedirs(OUT, exist_ok=True)
MGMT = "https://api-metrika.yandex.net/management/v1/counter/%s" % COUNTER

def write(name, header, rows):
    name = name.replace("tracking", PREFIX, 1)
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(header)
        w.writerows(rows)
    print("%s: %d строк" % (name, len(rows)))

# 1. Цели с условиями
goals, err = get(MGMT + "/goals")
goals = (goals or {}).get("goals", [])
if err:
    print("tracking_goals.csv: ОШИБКА", err)
rows = []
for g in goals:
    cond = "; ".join("%s=%s" % (c.get("type", ""), c.get("url", "")) for c in g.get("conditions", []) or [])
    if g.get("steps"):
        cond = "шаги: " + " > ".join(s.get("name", "") for s in g["steps"])
    rows.append([g["id"], g.get("name", ""), g.get("type", ""), cond, g.get("is_retargeting", ""),
                 g.get("default_price", "")])
write("tracking_goals.csv", ["id", "name", "type", "conditions", "retargeting", "price"], rows)

# 2. Достижения целей по источникам (пачками по 19 метрик — лимит API 20)
def goal_reaches(dimension):
    ids = [str(g["id"]) for g in goals]
    table = {}
    for i in range(0, len(ids), 19):
        part = ids[i:i + 19]
        d, err = get("https://api-metrika.yandex.net/stat/v1/data", dict(
            ids=COUNTER, date1=D1, date2=D2, accuracy="full", dimensions=dimension, limit=100,
            metrics=",".join("ym:s:goal%sreaches" % x for x in part)))
        if err:
            return None, err
        for row in d.get("data", []):
            key = row["dimensions"][0].get("name") or row["dimensions"][0].get("id") or "не определено"
            table.setdefault(key, {}).update({part[j]: v for j, v in enumerate(row["metrics"])})
    return table, None

names = {str(g["id"]): g.get("name", "") for g in goals}
t, err = goal_reaches("ym:s:lastTrafficSource") if goals else ({}, None)
if err:
    print("tracking_goals_sources.csv: ОШИБКА", err)
else:
    srcs = sorted(t)
    rows = []
    for gid in names:
        vals = [int(t[s].get(gid, 0)) for s in srcs]
        if sum(vals):
            rows.append([gid, names[gid], sum(vals)] + vals)
    rows.sort(key=lambda r: -r[2])
    write("tracking_goals_sources.csv", ["id", "name", "всего"] + srcs, rows)

# 3. Визиты: источники, рекламные системы, UTM
M = "ym:s:visits,ym:s:users,ym:s:bounceRate"
def report(name, dims, limit=100):
    d, err = get("https://api-metrika.yandex.net/stat/v1/data", dict(
        ids=COUNTER, date1=D1, date2=D2, accuracy="full", dimensions=dims, metrics=M,
        limit=limit, sort="-ym:s:visits"))
    if err:
        print(name + ": ОШИБКА", err)
        return
    hdr = [x.split(":")[-1] for x in dims.split(",")] + ["visits", "users", "bounceRate"]
    rows = [[(x.get("name") if x.get("name") is not None else x.get("id", "")) for x in r["dimensions"]]
            + [round(v, 1) if isinstance(v, float) else v for v in r["metrics"]] for r in d.get("data", [])]
    write(name, hdr, rows)
report("tracking_sources.csv", "ym:s:lastTrafficSource")
report("tracking_adv.csv", "ym:s:lastAdvEngine,ym:s:lastDirectClickOrder")
report("tracking_utm.csv", "ym:s:UTMSource,ym:s:UTMMedium,ym:s:UTMCampaign")

# 4. Настройки счётчика и загрузки офлайн-конверсий
c, err = get(MGMT, dict(field="goals"))
info = {"error": err} if err else {k: (c or {}).get("counter", {}).get(k) for k in
        ("id", "site", "status", "offline_options", "code_options", "webvisor", "time_zone_name")}
up, err = get(MGMT + "/offline_conversions/uploadings")
info["offline_uploadings"] = {"error": err} if err else len((up or {}).get("uploadings", []))
with open(os.path.join(OUT, PREFIX + "_counter.json"), "w", encoding="utf-8") as f:
    json.dump(info, f, ensure_ascii=False, indent=1)
print(PREFIX + "_counter.json: офлайн-загрузок —", info["offline_uploadings"])
