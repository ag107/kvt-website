#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Правки кампании 704620019 (задача KV-2026-12-23-04). Решения Шефа 23.12.
Запуск из корня проекта:

    python3 scripts/direct-apply.py            # проверка: что будет изменено, ничего не пишет
    python3 scripts/direct-apply.py --apply    # записать

Что меняется:
  1. цель стратегии «Чат: заявка отправлена» (714781435) — 200 ₽; остальные цели и недельный бюджет 5 000 ₽ не трогаются;
  2. объявление 17389538726: второй заголовок и новый текст с ценой (уйдёт на модерацию); ссылка «/» не меняется;
  3. разметка ссылок для Метрики (yclid) — включить. Результат: site_v2/sonnet/data/direct/apply_<время>.json
"""
import json, os, subprocess, sys, tempfile, time

CID, AD_ID = 704620019, 17389538726
GOAL_CHAT, GOAL_VALUE_RUB = 714781435, 200  # Шеф 23.12: «можно и меньше, 150-250 ₽, это не звонок»
NEW_TITLE2 = "Заключение от 12 000 ₽"
NEW_TEXT = "18 лет опыта. Заключение для претензии и суда. Платите в два этапа по 6 000 ₽."
APPLY = "--apply" in sys.argv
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
TOKEN = env.get("YD_DIRECT_TOKEN") or env.get("YD_OAUTH_TOKEN") or os.environ.get("YD_DIRECT_TOKEN") or os.environ.get("YD_OAUTH_TOKEN")
LOGIN = env.get("YD_CLIENT_LOGIN") or os.environ.get("YD_CLIENT_LOGIN")
if not TOKEN:
    sys.exit("ОШИБКА: токен не найден")

def call(service, method, params):
    hdr = ["Authorization: Bearer %s" % TOKEN, "Accept-Language: ru", "Content-Type: application/json; charset=utf-8"]
    if LOGIN:
        hdr.append("Client-Login: %s" % LOGIN)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump({"method": method, "params": params}, f, ensure_ascii=False)
        body = f.name
    cfg = "".join('header = "%s"\n' % h for h in hdr) + 'url = "https://api.direct.yandex.com/json/v5/%s"\n' % service
    try:
        r = subprocess.run(["curl", "-s", "-K", "-", "--data-binary", "@" + body, "--max-time", "90"],
                           input=cfg, capture_output=True, text=True)
    finally:
        os.unlink(body)
    if r.returncode != 0:
        sys.exit("ОШИБКА сети: curl %s" % r.returncode)
    d = json.loads(r.stdout)
    if "error" in d:
        e = d["error"]
        sys.exit("ОШИБКА API %s %s %s" % (e.get("error_code"), e.get("error_string"), e.get("error_detail")))
    return d["result"]

def check_results(res, key):
    errs = [x for x in res.get(key, []) if x.get("Errors")]
    warns = [w for x in res.get(key, []) for w in x.get("Warnings", [])]
    for w in warns:
        print("  предупреждение:", w.get("Message"), w.get("Details", ""))
    if errs:
        sys.exit("ОШИБКА: " + json.dumps(errs, ensure_ascii=False)[:600])

# Текущее состояние
camp = call("campaigns", "get", {"SelectionCriteria": {"Ids": [CID]}, "FieldNames": ["Id", "Name"],
            "TextCampaignFieldNames": ["PriorityGoals", "BiddingStrategy", "CounterIds", "Settings"]})["Campaigns"][0]
tc = camp["TextCampaign"]
goals = {g["GoalId"]: g["Value"] / 1e6 for g in (tc.get("PriorityGoals") or {}).get("Items", [])}
weekly = tc["BiddingStrategy"]["Search"].get("PayForConversionMultipleGoals", {}).get("WeeklySpendLimit")
ad = call("ads", "get", {"SelectionCriteria": {"Ids": [AD_ID]}, "FieldNames": ["Id", "Status"],
          "TextAdFieldNames": ["Title", "Title2", "Text"]})["Ads"][0]
text = ad["TextAd"]["Text"]

print("Кампания:", camp["Name"])
print("  недельный бюджет: %s ₽ (не меняется)" % (weekly / 1e6 if weekly else "—"))
print("  цели сейчас:", ", ".join("%s=%g ₽" % (k, v) for k, v in goals.items()))
plan = []
if goals.get(GOAL_CHAT) == GOAL_VALUE_RUB:
    print("  цель %s уже стоит %d ₽ — пропуск" % (GOAL_CHAT, GOAL_VALUE_RUB))
else:
    plan.append("goal")
    print("  + цель %s «Чат: заявка отправлена» = %d ₽" % (GOAL_CHAT, GOAL_VALUE_RUB))
print("Объявление:", ad["TextAd"]["Title"], "|", ad["TextAd"].get("Title2"), "|", text)
if text == NEW_TEXT and ad["TextAd"].get("Title2") == NEW_TITLE2:
    print("  текст уже новый — пропуск")
else:
    plan.append("text")
    print("  станет:   ", ad["TextAd"]["Title"], "|", NEW_TITLE2, "|", NEW_TEXT)
metrica_tag = {o["Option"]: o["Value"] for o in tc.get("Settings", [])}.get("ADD_METRICA_TAG")
print("Разметка для Метрики (yclid):", metrica_tag)
if metrica_tag != "YES":
    plan.append("tag")
    print("  станет: YES")

if not APPLY:
    print("\nПроверка. Чтобы записать: python3 scripts/direct-apply.py --apply")
    sys.exit(0)

log = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "before": {"goals": goals, "text": text}, "done": []}
if "goal" in plan:
    # Шлём все текущие цели с их ценой + новую: при любом толковании API остальные цели не пропадут
    items = [{"GoalId": k, "Value": int(round(v * 1000000)), "Operation": "SET"} for k, v in goals.items() if k != GOAL_CHAT]
    items.append({"GoalId": GOAL_CHAT, "Value": GOAL_VALUE_RUB * 1000000, "Operation": "SET"})
    res = call("campaigns", "update", {"Campaigns": [{"Id": CID, "TextCampaign": {"PriorityGoals": {"Items": items}}}]})
    check_results(res, "UpdateResults")
    log["done"].append("goal %s = %d" % (GOAL_CHAT, GOAL_VALUE_RUB))
    print("OK цель добавлена")
if "text" in plan:
    res = call("ads", "update", {"Ads": [{"Id": AD_ID, "TextAd": {"Title2": NEW_TITLE2, "Text": NEW_TEXT}}]})
    check_results(res, "UpdateResults")
    log["done"].append("title2 + text")
    print("OK текст обновлён — объявление на модерации")
if "tag" in plan:
    res = call("campaigns", "update", {"Campaigns": [{"Id": CID, "TextCampaign": {"Settings": [
        {"Option": "ADD_METRICA_TAG", "Value": "YES"}]}}]})
    check_results(res, "UpdateResults")
    log["done"].append("ADD_METRICA_TAG YES")
    print("OK разметка для Метрики включена")
after = call("campaigns", "get", {"SelectionCriteria": {"Ids": [CID]}, "FieldNames": ["Id"],
             "TextCampaignFieldNames": ["PriorityGoals"]})["Campaigns"][0]
log["after_goals"] = {g["GoalId"]: g["Value"] / 1e6 for g in after["TextCampaign"]["PriorityGoals"]["Items"]}
print("Цели после:", ", ".join("%s=%g ₽" % (k, v) for k, v in log["after_goals"].items()))
os.makedirs(OUT, exist_ok=True)
fn = os.path.join(OUT, "apply_%s.json" % time.strftime("%Y%m%d_%H%M"))
json.dump(log, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Лог:", fn)
