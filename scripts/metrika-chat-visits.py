#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Визиты с чатом из Logs API Метрики: цепочка целей чата по каждому визиту (16.12).
Показывает, на каком шаге человек ушёл и сколько секунд там провёл; по дате и времени визит находится в Вебвизоре. Запуск из корня проекта:

    python3 scripts/metrika-export.py

По умолчанию: файл переменных ~/mcp/yandex-ads-mcp/.env (сервер Yandex MCP), счётчик 69311524 (kv-techno.ru).
Другие: --env <файл>, --counter <номер>.

Токен ищется по порядку: METRIKA_TOKEN, YD_METRIKA_TOKEN, YD_OAUTH_TOKEN — в файле --env,
затем в .env.local проекта, затем в переменных окружения. Пустые значения пропускаются.
Номер счётчика: METRIKA_COUNTER там же или `--counter <номер>`; нет — скрипт покажет список.

Результат: site_v2/sonnet/data/metrika/chat_visits.csv. В консоль — по строке на файл.
Ничего в Метрике не меняет (только чтение).
"""
import csv, io, json, os, sys, urllib.parse, urllib.request

OUT = "site_v2/sonnet/data/metrika"
D1, D2 = "2026-11-30", "2026-12-15"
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


import subprocess, time, datetime
API = "https://api-metrika.yandex.net/management/v1/counter/%s" % COUNTER

def call(path, params=None, method="GET"):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    cfg = 'header = "Authorization: OAuth %s"\nurl = "%s"\n' % (TOKEN, url)
    r = subprocess.run(["curl", "-s", "-K", "-", "-X", method, "-w", "\n%{http_code}", "--max-time", "120"],
                       input=cfg, capture_output=True, text=True)
    body, _, code = r.stdout.rpartition("\n")
    if r.returncode != 0 or code != "200":
        sys.exit("ОШИБКА %s %s: %s" % (code, path, (body or r.stderr)[:300]))
    return body

goals = {str(g["id"]): g["name"] for g in json.loads(call("/goals"))["goals"]}
chat = {i: n for i, n in goals.items() if n.startswith("Чат:")}
if not chat:
    sys.exit("ОШИБКА: нет целей «Чат: …»")

F = "ym:s:visitID,ym:s:dateTime,ym:s:deviceCategory,ym:s:startURL,ym:s:visitDuration,ym:s:pageViews,ym:s:goalsID,ym:s:goalsDateTime"
p = {"date1": D1, "date2": D2, "fields": F, "source": "visits"}
ev = json.loads(call("/logrequests/evaluate", p))["log_request_evaluation"]
if not ev.get("possible"):
    sys.exit("ОШИБКА: Logs API не может выгрузить период: %s" % ev)
req = json.loads(call("/logrequests", p, "POST"))["log_request"]
rid = req["request_id"]
print("Запрос", rid, "— жду подготовки…")
for _ in range(60):
    st = json.loads(call("/logrequest/%s" % rid))["log_request"]
    if st["status"] == "processed":
        break
    if st["status"] not in ("created", "awaiting_retry"):
        sys.exit("ОШИБКА: статус " + st["status"])
    time.sleep(10)
else:
    sys.exit("ОШИБКА: не дождался, запрос %s — запустите позже" % rid)

rows = []
for part in st["parts"]:
    tsv = call("/logrequest/%s/part/%s/download" % (rid, part["part_number"]))
    rows += list(csv.DictReader(io.StringIO(tsv), delimiter="\t"))
call("/logrequest/%s/clean" % rid, method="POST")

def arr(s):
    s = s.strip("[]")
    return [x.strip().replace("\\", "").strip("'\"") for x in s.split(",")] if s else []

out = []
for r in rows:
    ids, ts = arr(r["ym:s:goalsID"]), arr(r["ym:s:goalsDateTime"])
    ev = [(chat[i], t) for i, t in zip(ids, ts) if i in chat]
    if not ev:
        continue
    t0 = datetime.datetime.fromisoformat(ev[0][1])
    start = datetime.datetime.fromisoformat(r["ym:s:dateTime"])
    end = start + datetime.timedelta(seconds=int(r["ym:s:visitDuration"] or 0))
    chain, prev = [], None
    for n, t in ev:
        n = n.replace("Чат: ", "")
        sec = int((datetime.datetime.fromisoformat(t) - t0).total_seconds())
        if chain and n == prev:
            chain[-1] = (n, chain[-1][1], chain[-1][2] + 1, sec)
        else:
            chain.append((n, sec, 1, sec))
        prev = n
    last_t = datetime.datetime.fromisoformat(ev[-1][1])
    txt = " → ".join("%s%s (%dс)" % (n, " ×%d" % k if k > 1 else "", s) for n, s, k, _ in chain)
    out.append({
        "дата и время визита": r["ym:s:dateTime"],
        "устройство": r["ym:s:deviceCategory"],
        "страница входа": urllib.parse.urlparse(r["ym:s:startURL"]).path,
        "длительность визита, с": r["ym:s:visitDuration"],
        "шагов чата": sum(1 for n, _ in ev if n == "Чат: шаг"),
        "последняя цель": chain[-1][0],
        "секунд после последней цели": max(0, int((end - last_t).total_seconds())),
        "заявка отправлена": "да" if any(n == "Чат: заявка отправлена" for n, _ in ev) else "нет",
        "цепочка": txt,
    })

os.makedirs(OUT, exist_ok=True)
fn = os.path.join(OUT, "chat_visits.csv")
with open(fn, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()) if out else ["пусто"], delimiter=";")
    w.writeheader(); w.writerows(out)
sent = sum(o["заявка отправлена"] == "да" for o in out)
print("OK: %s — визитов с чатом %d, с заявкой %d" % (fn, len(out), sent))
