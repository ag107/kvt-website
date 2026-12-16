#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Выгрузка поисковых запросов из Яндекс Вебмастера — без агента (16.12). Только чтение.

    python3 scripts/webmaster-export.py                  # запросы страницы /prices + все страницы сайта
    python3 scripts/webmaster-export.py --url /services/ekspertiza-zaliva-kvartiry

Токен (по порядку): WEBMASTER_TOKEN, YD_WEBMASTER_TOKEN, YD_OAUTH_TOKEN — в ~/mcp/yandex-ads-mcp/.env,
затем в .env.local, затем в окружении. Нужен доступ «Яндекс Вебмастер: получение информации о сайте».
Другой файл — --env <путь>.

API «Мониторинг запросов» отдаёт последние 2 недели по дням; скрипт суммирует показы и клики
и считает среднюю позицию (взвешенную по показам).

Результат: site_v2/sonnet/data/webmaster/
  queries_<страница>.csv — запрос; показы; клики; CTR; средняя позиция; спрос
  pages.csv             — страница; показы; клики; CTR; средняя позиция; главный запрос
"""
import csv, json, os, subprocess, sys, tempfile, urllib.parse

OUT = "site_v2/sonnet/data/webmaster"
API = "https://api.webmaster.yandex.net/v4"
args = sys.argv[1:]
def arg(name, default=None):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default

env = {}
for fn in (arg("--env", "~/mcp/yandex-ads-mcp/.env"), ".env.local"):
    fn = os.path.expanduser(fn)
    if os.path.exists(fn):
        for line in open(fn, encoding="utf-8"):
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.strip().split("=", 1); v = v.split(" #")[0].strip().strip('"').strip("'")
                if v and k.strip() not in env: env[k.strip()] = v
TOKEN = next((env.get(n) or os.environ.get(n) for n in ("WEBMASTER_TOKEN", "YD_WEBMASTER_TOKEN", "YD_OAUTH_TOKEN")
              if env.get(n) or os.environ.get(n)), None)
if not TOKEN:
    sys.exit("ОШИБКА: токен не найден (WEBMASTER_TOKEN / YD_WEBMASTER_TOKEN / YD_OAUTH_TOKEN)")

def call(path, body=None):
    """curl: системные сертификаты; токен и тело — через временный конфиг, не в списке процессов."""
    cfg = ['header = "Authorization: OAuth %s"' % TOKEN, 'url = "%s"' % (API + path)]
    tmp = None
    if body is not None:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(body, tmp, ensure_ascii=False); tmp.close()
        cfg += ['header = "Content-Type: application/json; charset=UTF-8"', 'data-binary = "@%s"' % tmp.name]
    r = subprocess.run(["curl", "-s", "-K", "-", "-w", "\n%{http_code}", "--max-time", "90"],
                       input="\n".join(cfg) + "\n", capture_output=True, text=True)
    if tmp: os.unlink(tmp.name)
    out, _, code = r.stdout.rpartition("\n")
    if r.returncode != 0:
        sys.exit("ОШИБКА сеть: curl %s %s" % (r.returncode, r.stderr.strip()[:200]))
    if code != "200":
        hint = " — у токена нет доступа к Вебмастеру (нужно право «получение информации о сайте»)" if code in ("401", "403") else ""
        sys.exit("ОШИБКА %s %s%s" % (code, out[:300], hint))
    return json.loads(out)

uid = call("/user")["user_id"]
hosts = call("/user/%s/hosts" % uid).get("hosts", [])
host = next((h["host_id"] for h in hosts if "kv-techno.ru" in h.get("ascii_host_url", "") + h.get("host_id", "")), None)
if not host:
    sys.exit("ОШИБКА: сайт kv-techno.ru не найден в Вебмастере этого аккаунта. Есть: " +
             ", ".join(h.get("ascii_host_url", "") for h in hosts))
hq = urllib.parse.quote(host, safe="")
os.makedirs(OUT, exist_ok=True)

def collect(body_base):
    items, offset = [], 0
    while True:
        body = dict(body_base, offset=offset, limit=500)
        d = call("/user/%s/hosts/%s/query-analytics/list" % (uid, hq), body)
        part = d.get("text_indicator_to_statistics", [])
        items += part; offset += len(part)
        if not part or offset >= d.get("count", 0) or offset >= 5000: break
    rows = []
    for it in items:
        s = {"IMPRESSIONS": 0.0, "CLICKS": 0.0, "DEMAND": 0.0}; pos_w = 0.0
        days = {}
        for st in it.get("statistics", []):
            days.setdefault(st["date"], {})[st["field"]] = st["value"]
        for dd in days.values():
            imp = dd.get("IMPRESSIONS", 0) or 0
            s["IMPRESSIONS"] += imp; s["CLICKS"] += dd.get("CLICKS", 0) or 0; s["DEMAND"] += dd.get("DEMAND", 0) or 0
            if dd.get("POSITION"): pos_w += dd["POSITION"] * imp
        imp = s["IMPRESSIONS"]
        rows.append([it["text_indicator"]["value"], int(imp), int(s["CLICKS"]),
                     round(100 * s["CLICKS"] / imp, 2) if imp else 0,
                     round(pos_w / imp, 1) if imp and pos_w else "",
                     int(s["DEMAND"]) if s["DEMAND"] else "",
                     (it.get("popular_complementary_indicator") or {}).get("value", "")])
    rows.sort(key=lambda r: -r[1])
    return rows

page = arg("--url", "/prices")
q = collect({"device_type_indicator": "ALL", "text_indicator": "QUERY",
             "filters": {"text_filters": [{"text_indicator": "URL", "operation": "TEXT_CONTAINS", "value": page}]}})
name = "queries_" + (page.strip("/").replace("/", "_") or "home") + ".csv"
with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";"); w.writerow(["запрос", "показы", "клики", "CTR %", "позиция", "спрос", "страница"])
    w.writerows(q)
print(name + ":", len(q), "запросов, показов", sum(r[1] for r in q), "кликов", sum(r[2] for r in q))

if "--url" not in args:
    p = collect({"device_type_indicator": "ALL", "text_indicator": "URL"})
    with open(os.path.join(OUT, "pages.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["страница", "показы", "клики", "CTR %", "позиция", "спрос", "главный запрос"])
        w.writerows(p)
    print("pages.csv:", len(p), "страниц, показов", sum(r[1] for r in p), "кликов", sum(r[2] for r in p))
print("период: последние 2 недели (так отдаёт API)")
