#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Настройки и конверсии одной кампании Директа (задача KV-2026-12-23-02). Только чтение.
Запуск из корня проекта:

    python3 scripts/direct-campaign.py            # кампания 704620019
    python3 scripts/direct-campaign.py --id 123   # другая

Токен — как у direct-recon.py. Результат в site_v2/sonnet/data/direct/:
  campaign_<id>.json      — стратегия, цели, счётчики, настройки, группы, объявления (статус модерации), расширения;
  campaign_<id>_days.csv  — по дням за 180 дней: показы, клики, расход, конверсии по целям счётчика.
"""
import csv, io, json, os, subprocess, sys, tempfile, time
from datetime import date, timedelta

OUT = "site_v2/sonnet/data/direct"
args = sys.argv[1:]
CID = int(args[args.index("--id") + 1]) if "--id" in args else 704620019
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
    sys.exit("ОШИБКА: токен не найден")

def post(service, body, report=False, version="v5"):
    hdr = ["Authorization: Bearer %s" % TOKEN, "Accept-Language: ru", "Content-Type: application/json; charset=utf-8"]
    if LOGIN:
        hdr.append("Client-Login: %s" % LOGIN)
    if report:
        hdr += ["processingMode: auto", "returnMoneyInMicros: false", "skipReportHeader: true", "skipReportSummary: true"]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
        bodyfile = f.name
    cfg = "".join('header = "%s"\n' % h for h in hdr) + 'url = "https://api.direct.yandex.com/json/%s/%s"\n' % (version, service)
    try:
        for _ in range(20):
            r = subprocess.run(["curl", "-s", "-K", "-", "--data-binary", "@" + bodyfile, "-w", "\n%{http_code}",
                                "--max-time", "120"], input=cfg, capture_output=True, text=True)
            out, _, code = r.stdout.rpartition("\n")
            if r.returncode != 0:
                return None, "сеть: curl %s" % r.returncode
            if report and code in ("201", "202"):
                time.sleep(5)
                continue
            if code != "200":
                return None, "HTTP %s %s" % (code, out[:300])
            if report:
                return out, None
            d = json.loads(out)
            if "error" in d:
                e = d["error"]
                return None, "API %s %s %s" % (e.get("error_code"), e.get("error_string"), e.get("error_detail"))
            return d["result"], None
        return None, "отчёт не готов за 100 секунд — запустите ещё раз"
    finally:
        os.unlink(bodyfile)

os.makedirs(OUT, exist_ok=True)
info, errors = {}, {}
def grab(key, service, params):
    res, err = post(service, {"method": "get", "params": params})
    if err:
        errors[key] = err
    else:
        info[key] = res

SEL = {"Ids": [CID]}
grab("campaign", "campaigns", {
    "SelectionCriteria": SEL,
    "FieldNames": ["Id", "Name", "Type", "State", "Status", "StatusClarification", "StartDate", "EndDate",
                   "DailyBudget", "NegativeKeywords", "BlockedIps", "ExcludedSites", "TimeTargeting",
                   "TimeZone", "Statistics"],
    "TextCampaignFieldNames": ["BiddingStrategy", "Settings", "CounterIds", "RelevantKeywords",
                               "PriorityGoals", "AttributionModel", "TrackingParams"],
    "UnifiedCampaignFieldNames": ["BiddingStrategy", "Settings", "CounterIds", "PriorityGoals",
                                  "AttributionModel", "TrackingParams", "NegativeKeywordSharedSetIds"]})
if "campaign" in errors:  # аккаунт может не принять поля ЕПК — повтор без них
    errors.pop("campaign")
    grab("campaign", "campaigns", {
        "SelectionCriteria": SEL,
        "FieldNames": ["Id", "Name", "Type", "State", "Status", "StatusClarification", "DailyBudget",
                       "NegativeKeywords", "TimeTargeting", "Statistics"],
        "TextCampaignFieldNames": ["BiddingStrategy", "Settings", "CounterIds", "PriorityGoals", "AttributionModel"]})
grab("adgroups", "adgroups", {"SelectionCriteria": {"CampaignIds": [CID]},
     "FieldNames": ["Id", "Name", "Type", "Status", "ServingStatus", "RegionIds", "NegativeKeywords"]})
grab("ads", "ads", {"SelectionCriteria": {"CampaignIds": [CID]},
     "FieldNames": ["Id", "AdGroupId", "Type", "Subtype", "State", "Status", "StatusClarification"],
     "TextAdFieldNames": ["Title", "Title2", "Text", "Href", "DisplayUrlPath", "AdExtensions", "SitelinkSetId",
                          "VCardId", "BusinessId", "PreferVCardOverBusiness"]})
grab("keywords", "keywords", {"SelectionCriteria": {"CampaignIds": [CID]},
     "FieldNames": ["Id", "AdGroupId", "Keyword", "State", "Status", "ServingStatus"]})

goals = []
c = (info.get("campaign") or {}).get("Campaigns", [{}])[0]
for part in ("TextCampaign", "UnifiedCampaign"):
    pg = ((c.get(part) or {}).get("PriorityGoals") or {}).get("Items") or []
    goals += [g["GoalId"] for g in pg if g.get("GoalId")]
    bs = (c.get(part) or {}).get("BiddingStrategy") or {}
    for side in ("Search", "Network"):
        for v in (bs.get(side) or {}).values():
            if isinstance(v, dict) and v.get("GoalId"):
                goals.append(v["GoalId"])
goals = sorted(set(int(g) for g in goals if int(g) > 13))[:10]  # 13 и меньше — служебные значения
info["goals_used_in_report"] = goals
info["errors"] = errors
with open(os.path.join(OUT, "campaign_%d.json" % CID), "w", encoding="utf-8") as f:
    json.dump(info, f, ensure_ascii=False, indent=1)
print("campaign_%d.json: групп %d, объявлений %d, фраз %d, целей %s, ошибок %d" % (
    CID, len((info.get("adgroups") or {}).get("AdGroups", [])), len((info.get("ads") or {}).get("Ads", [])),
    len((info.get("keywords") or {}).get("Keywords", [])), goals or "нет", len(errors)))
for k, v in errors.items():
    print("  ОШИБКА", k, v[:200])

today = date.today()
fields = ["Date", "Impressions", "Clicks", "Cost"] + (["Conversions", "CostPerConversion"] if goals else [])
body = {"params": {
    "SelectionCriteria": {"DateFrom": str(today - timedelta(days=180)), "DateTo": str(today - timedelta(days=1)),
                          "Filter": [{"Field": "CampaignId", "Operator": "EQUALS", "Values": [str(CID)]}]},
    "FieldNames": fields, "ReportName": "c%d_%d" % (CID, int(time.time())),
    "ReportType": "CAMPAIGN_PERFORMANCE_REPORT", "DateRangeType": "CUSTOM_DATE", "Format": "TSV",
    "IncludeVAT": "YES", "IncludeDiscount": "NO"}}
if goals:
    body["params"]["Goals"] = [str(g) for g in goals]
    body["params"]["AttributionModels"] = ["AUTO"]
txt, err = post("reports", body, report=True)
if err:
    print("campaign_%d_days.csv: ОШИБКА %s" % (CID, err))
else:
    rows = list(csv.reader(io.StringIO(txt), delimiter="\t"))
    with open(os.path.join(OUT, "campaign_%d_days.csv" % CID), "w", encoding="utf-8", newline="") as f:
        csv.writer(f, delimiter=";").writerows(rows)
    print("campaign_%d_days.csv: %d дней" % (CID, max(len(rows) - 1, 0)))
