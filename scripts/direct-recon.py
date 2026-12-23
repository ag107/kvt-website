#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Разведка Яндекс Директа (задача KV-2026-12-23-01). Только чтение: кампании, расход по месяцам, поисковые запросы.
Запуск из корня проекта:

    python3 scripts/direct-recon.py

Токен: YD_DIRECT_TOKEN или YD_OAUTH_TOKEN в ~/mcp/yandex-ads-mcp/.env (затем .env.local).
Если аккаунт агентский — логин клиента в YD_CLIENT_LOGIN.
Результат в site_v2/sonnet/data/direct/: campaigns.csv, months.csv, queries.csv.
"""
import csv, io, json, os, subprocess, sys, tempfile, time
from datetime import date, timedelta

OUT = "site_v2/sonnet/data/direct"
env = {}
for fn in ("~/mcp/yandex-ads-mcp/.env", ".env.local"):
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
TOKEN = pick("YD_DIRECT_TOKEN", "YD_OAUTH_TOKEN")
LOGIN = pick("YD_CLIENT_LOGIN")
if not TOKEN:
    sys.exit("ОШИБКА: токен не найден (YD_DIRECT_TOKEN / YD_OAUTH_TOKEN)")

def post(service, body, report=False):
    """curl; токен в конфиге через stdin, тело — во временном файле."""
    hdr = ["Authorization: Bearer %s" % TOKEN, "Accept-Language: ru", "Content-Type: application/json; charset=utf-8"]
    if LOGIN:
        hdr.append("Client-Login: %s" % LOGIN)
    if report:
        hdr += ["processingMode: auto", "returnMoneyInMicros: false", "skipReportHeader: true", "skipReportSummary: true"]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
        bodyfile = f.name
    cfg = "".join('header = "%s"\n' % h for h in hdr) + 'url = "https://api.direct.yandex.com/json/v5/%s"\n' % service
    try:
        for attempt in range(20):
            r = subprocess.run(["curl", "-s", "-K", "-", "--data-binary", "@" + bodyfile,
                                "-w", "\n%{http_code}", "--max-time", "120"],
                               input=cfg, capture_output=True, text=True)
            out, _, code = r.stdout.rpartition("\n")
            if r.returncode != 0:
                return None, "сеть: curl %s" % r.returncode
            if report and code in ("201", "202"):
                time.sleep(5)
                continue
            if code != "200":
                return None, "HTTP %s %s" % (code, out[:300])
            if not report:
                d = json.loads(out)
                if "error" in d:
                    e = d["error"]
                    return None, "API %s %s %s" % (e.get("error_code"), e.get("error_string"), e.get("error_detail"))
                return d["result"], None
            return out, None
        return None, "отчёт не готов за 100 секунд — запустите ещё раз"
    finally:
        os.unlink(bodyfile)

os.makedirs(OUT, exist_ok=True)
def write(name, header, rows):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(header)
        w.writerows(rows)
    print("%s: %d строк" % (name, len(rows)))

# 1. Кампании
res, err = post("campaigns", {"method": "get", "params": {
    "SelectionCriteria": {},
    "FieldNames": ["Id", "Name", "Type", "State", "Status", "StartDate", "DailyBudget", "Funds", "Statistics"]}})
if err:
    print("campaigns.csv: ОШИБКА", err)
else:
    rows = []
    for c in res.get("Campaigns", []):
        funds = c.get("Funds") or {}
        bal = (funds.get("SharedAccountFunds") or {}).get("Spend") if funds.get("Mode") == "SHARED_ACCOUNT_FUNDS" \
            else (funds.get("CampaignFunds") or {}).get("Balance")
        db = c.get("DailyBudget") or {}
        st = c.get("Statistics") or {}
        rows.append([c["Id"], c["Name"], c["Type"], c["State"], c["Status"], c.get("StartDate", ""),
                     (db.get("Amount") or 0) / 1e6 if db else "", funds.get("Mode", ""),
                     (bal or 0) / 1e6 if bal else "", st.get("Clicks", ""), st.get("Impressions", "")])
    write("campaigns.csv", ["id", "name", "type", "state", "status", "start", "daily_budget", "funds_mode",
                            "balance_or_spend", "clicks_total", "impressions_total"], rows)

# 2. Отчёты
today = date.today()
def report(name, rtype, fields, days):
    body = {"params": {
        "SelectionCriteria": {"DateFrom": str(today - timedelta(days=days)), "DateTo": str(today - timedelta(days=1))},
        "FieldNames": fields, "ReportName": "%s_%d" % (name, int(time.time())),
        "ReportType": rtype, "DateRangeType": "CUSTOM_DATE", "Format": "TSV",
        "IncludeVAT": "YES", "IncludeDiscount": "NO"}}
    txt, err = post("reports", body, report=True)
    if err:
        print(name + ": ОШИБКА", err)
        return
    rows = list(csv.reader(io.StringIO(txt), delimiter="\t"))
    write(name, rows[0] if rows else fields, rows[1:])

report("months.csv", "CAMPAIGN_PERFORMANCE_REPORT",
       ["Month", "CampaignName", "Impressions", "Clicks", "Cost", "AvgCpc"], 365)
report("queries.csv", "SEARCH_QUERY_PERFORMANCE_REPORT",
       ["Query", "CampaignName", "Impressions", "Clicks", "Cost"], 180)
