#!/usr/bin/env python3
"""Ищет блоки, у которых шрифт задан вручную или не задан (без styleid). Только чтение.

  python3 scripts/tilda-typo-scan.py            # все опубликованные страницы сайта
  python3 scripts/tilda-typo-scan.py 14999744   # одна страница

Результат: site_v2/sonnet/data/tilda/typo_scan.csv (страница; блок; тип; поле; значение).
"""
import csv, importlib.util, json, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("tm", os.path.join(ROOT, "scripts", "tilda-mcp.py"))
tm = importlib.util.module_from_spec(spec); spec.loader.exec_module(tm)

P = 3181437
SKIP_TPL = {"121", "215", "131", "396", "1261", "1272", "2083", "985", "3281"}
SKIP_FOLDER = ("XXXX", "8 ·", "9 ·")


def text(res):
    return json.loads(" ".join(c.get("text", "") for c in res.get("content", [])))


def records(obj):
    if isinstance(obj, list):
        return obj
    for k in ("records", "blocks", "items"):
        if isinstance(obj.get(k), list):
            return obj[k]
    for v in obj.values():
        if isinstance(v, dict):
            r = records(v)
            if r:
                return r
    return []


pages = []
if len(sys.argv) > 1:
    pages = [(int(sys.argv[1]), sys.argv[1])]
else:
    for r in csv.DictReader(open(os.path.join(ROOT, "site_v2/sonnet/tilda_pages.csv"), encoding="utf-8"), delimiter=";"):
        if r["published"] == "да" and r["alias"] and not r["folder"].startswith(SKIP_FOLDER):
            pages.append((int(r["pageid"]), "/" + r["alias"]))

c = tm.Client().start()
out, n = [], 0
for pid, url in pages:
    try:
        recs = records(text(c.call("get_page_records", {"pageid": pid, "projectid": P})))
    except Exception as e:
        print(url, "ОШИБКА", e); continue
    for rec in recs:
        rid = str(rec.get("recordid") or rec.get("id") or "")
        tpl = str(rec.get("tplid") or "")
        if not rid or tpl in SKIP_TPL or rec.get("aliasrecord") or str(rec.get("off", "")) == "y":
            continue
        time.sleep(0.3)
        try:
            d = text(c.call("edit_record", {"pageid": pid, "recordid": int(rid), "projectid": P, "tab": "settings"}))
        except Exception as e:
            print(url, rid, "ОШИБКА", e); continue
        n += 1
        known = d.get("fields", {})
        vals = d.get("record", {})
        for f in known:
            if not f.endswith("_typo"):
                continue
            v = vals.get(f) or ""
            try:
                j = json.loads(v) if v else {}
            except ValueError:
                j = {}
            if not j.get("styleid"):
                out.append({"страница": url, "pageid": pid, "блок": rid, "тип": tpl, "поле": f, "значение": v or "пусто"})
    print(url, "ok")

fn = os.path.join(ROOT, "site_v2/sonnet/data/tilda/typo_scan.csv")
os.makedirs(os.path.dirname(fn), exist_ok=True)
with open(fn, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["страница", "pageid", "блок", "тип", "поле", "значение"], delimiter=";")
    w.writeheader(); w.writerows(out)
print(f"OK: {fn} — проверено блоков {n}, полей без стиля {len(out)}")
