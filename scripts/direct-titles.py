#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Промо-строка в карусели организаций = первый заголовок объявления. Шеф 24.12: «Да, давай попробуем».
  1. объявление 17389538726: заголовок → TITLE_A;
  2. второе объявление в той же группе: копия первого (второй заголовок, текст, ссылка, организация) с заголовком TITLE_B.
Директ показывает оба; через 2 недели сравниваем конверсии (журнал изменений, запись от 24.12).

    python3 scripts/direct-titles.py            # проверка, ничего не пишет
    python3 scripts/direct-titles.py --apply    # записать

Если Директ откажет добавить второе объявление через API (кампания единая, объявления «комбинаторные»),
скрипт скажет об этом — тогда второе объявление добавляется в интерфейсе кнопкой «Добавить объявление».
"""
import json, os, subprocess, sys, tempfile, time

AD_ID, GROUP_ID = 17389538726, 5674673702
TITLE_A = "Экспертиза после ДТП для суда. Оплата в два этапа"
TITLE_B = "Экспертиза после ДТП. Выезд эксперта по Москве и области"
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
        return None, "API %s %s %s" % (e.get("error_code"), e.get("error_string"), e.get("error_detail"))
    return d["result"], None

def errors_of(res, key):
    out = []
    for x in res.get(key, []):
        for w in x.get("Warnings", []):
            print("  предупреждение:", w.get("Message"), w.get("Details", ""))
        out += [e.get("Message", "") + " " + e.get("Details", "") for e in x.get("Errors", [])]
    return out

res, err = call("ads", "get", {"SelectionCriteria": {"AdGroupIds": [GROUP_ID]}, "FieldNames": ["Id", "State", "Status"],
                "TextAdFieldNames": ["Title", "Title2", "Text", "Href", "DisplayUrlPath", "BusinessId",
                                     "PreferVCardOverBusiness"]})
if err:
    sys.exit("ОШИБКА " + err)
ads = res.get("Ads", [])
ad = next(a for a in ads if a["Id"] == AD_ID)
t = ad["TextAd"]
print("Объявлений в группе:", len(ads))
for a in ads:
    print("  %s %s/%s: %s | %s" % (a["Id"], a["State"], a["Status"], a["TextAd"]["Title"], a["TextAd"].get("Title2")))
plan = []
if t["Title"] != TITLE_A:
    plan.append("A")
    print("1. заголовок %s: «%s» → «%s» (%d знаков)" % (AD_ID, t["Title"], TITLE_A, len(TITLE_A)))
else:
    print("1. заголовок уже новый — пропуск")
if any(a["TextAd"]["Title"] == TITLE_B for a in ads):
    print("2. объявление с заголовком B уже есть — пропуск")
else:
    plan.append("B")
    print("2. новое объявление: «%s» (%d знаков) | %s | %s | %s" % (TITLE_B, len(TITLE_B), t.get("Title2"), t["Text"], t["Href"]))

if not APPLY:
    print("\nПроверка. Чтобы записать: python3 scripts/direct-titles.py --apply")
    sys.exit(0)

log = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "before": t, "done": []}
if "A" in plan:
    res, err = call("ads", "update", {"Ads": [{"Id": AD_ID, "TextAd": {"Title": TITLE_A}}]})
    errs = [err] if err else errors_of(res, "UpdateResults")
    if errs:
        sys.exit("ОШИБКА заголовка A: " + "; ".join(errs))
    log["done"].append("title A")
    print("OK заголовок A — объявление на модерации")
if "B" in plan:
    new = {"Title": TITLE_B, "Text": t["Text"], "Href": t["Href"]}
    for k in ("Title2", "DisplayUrlPath", "BusinessId", "PreferVCardOverBusiness"):
        if t.get(k) not in (None, ""):
            new[k] = t[k]
    res, err = call("ads", "add", {"Ads": [{"AdGroupId": GROUP_ID, "TextAd": new}]})
    errs = [err] if err else errors_of(res, "AddResults")
    if errs:
        print("НЕ ВЫШЛО добавить объявление B через API:", "; ".join(errs))
        print("Добавьте его в интерфейсе: группа «Новая группа» → «Добавить объявление», заголовок:", TITLE_B)
    else:
        new_id = res["AddResults"][0]["Id"]
        log["done"].append("ad B %s" % new_id)
        r2, e2 = call("ads", "moderate", {"SelectionCriteria": {"Ids": [new_id]}})
        print("OK объявление B %s добавлено%s" % (new_id, " и отправлено на модерацию" if not e2 else " — отправьте на модерацию в интерфейсе (" + e2 + ")"))
os.makedirs(OUT, exist_ok=True)
fn = os.path.join(OUT, "titles_%s.json" % time.strftime("%Y%m%d_%H%M"))
json.dump(log, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Лог:", fn)
