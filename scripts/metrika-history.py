#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
История заявок и CRM-целей в Метрике (задача KV-2026-12-23-01). Только чтение.
Запуск из корня проекта:

    python3 scripts/metrika-history.py

Токен и счётчик — как у metrika-tracking.py. Результат в site_v2/sonnet/data/metrika/:
  history_months.csv  — цели заявок, звонков и CRM по месяцам за 13 месяцев;
  history_weeks.csv   — те же цели по неделям за 16 недель (видно, что стало после снятия форм и квиза);
  history_offline.csv — загрузки офлайн-данных: когда, сколько, тип, статус.
"""
import csv, json, os, subprocess, sys, urllib.parse

OUT = "site_v2/sonnet/data/metrika"
args = sys.argv[1:]
def arg(name, default=None):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default

env = {}
for fn in (arg("--env") or "~/mcp/yandex-ads-mcp/.env", ".env.local"):
    fn = os.path.expanduser(fn)
    if os.path.exists(fn):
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
    sys.exit("ОШИБКА: токен не найден")

def get(url, params=None):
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

# Цели: заявки, звонки, CRM (id из tracking_goals.csv, 23.12)
GOALS = [
    ("263235419", "CRM: заказ создан"), ("263235420", "CRM: заказ оплачен"),
    ("154004791", "Звонок"), ("202226662", "Целевой звонок"),
    ("149371933", "Клик по телефону"), ("222759406", "Телефон на мобильном"),
    ("153767758", "Отправка любой формы Tilda"), ("222754069", "Автоцель: отправка формы"),
    ("377066432", "Автоцель: отправил контакты"), ("310596445", "Переход в мессенджер"),
    ("714778094", "Чат: начал"), ("714781289", "Чат: показана цена"),
    ("714781394", "Чат: открыл форму"), ("714781435", "Чат: заявка отправлена"),
]
METRICS = ",".join("ym:s:goal%sreaches" % g for g, _ in GOALS) + ",ym:s:visits"
if len(GOALS) + 1 > 20:
    sys.exit("лимит API — 20 метрик")

def table(name, dim, d1, d2):
    d, err = get("https://api-metrika.yandex.net/stat/v1/data", dict(
        ids=COUNTER, date1=d1, date2=d2, accuracy="full", dimensions=dim, metrics=METRICS,
        sort=dim, limit=100))
    if err:
        print(name + ": ОШИБКА", err)
        return
    rows = [[r["dimensions"][0].get("name") or r["dimensions"][0].get("id")]
            + [int(v) for v in r["metrics"]] for r in d.get("data", [])]
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["период"] + [n for _, n in GOALS] + ["визиты"])
        w.writerows(rows)
    print("%s: %d строк" % (name, len(rows)))

table("history_months.csv", "ym:s:startOfMonth", arg("--from", "2025-12-01"), arg("--to", "2026-12-22"))
table("history_weeks.csv", "ym:s:startOfWeek", arg("--weeks-from", "2026-09-01"), arg("--to", "2026-12-22"))

# Загрузки офлайн-данных
rows = []
for path, kind in (("offline_conversions/uploadings", "конверсии"),
                   ("offline_conversions/calls_uploadings", "звонки")):
    d, err = get("https://api-metrika.yandex.net/management/v1/counter/%s/%s" % (COUNTER, path))
    if err:
        print(kind + ": ОШИБКА", err)
        continue
    for u in (d or {}).get("uploadings", []):
        rows.append([kind, u.get("create_time", ""), u.get("line_quantity", ""), u.get("linked_quantity", ""),
                     u.get("client_id_type", ""), u.get("status", ""), u.get("source_quantity", "")])
rows.sort(key=lambda r: r[1])
with open(os.path.join(OUT, "history_offline.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["вид", "создана", "строк", "привязано", "идентификатор", "статус", "источник"])
    w.writerows(rows)
print("history_offline.csv: %d загрузок, первая %s, последняя %s" % (
    len(rows), rows[0][1] if rows else "—", rows[-1][1] if rows else "—"))
