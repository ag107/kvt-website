#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Проверка посадочных страниц для Директа (задача KV-2026-12-23-04). Только чтение: качает опубликованные страницы.
Запуск из корня проекта:

    python3 scripts/landing-check.py                 # страницы по умолчанию
    python3 scripts/landing-check.py /prices /avtoyuristy

Для каждой страницы: код ответа и куда редиректит, Title, H1, есть ли чат, ссылка tel:, счётчик 69311524,
вебвизор в коде счётчика, вес HTML. Результат: site_v2/sonnet/data/direct/landings.csv (+ строка в консоль на страницу).
"""
import csv, os, re, subprocess, sys

DOMAIN = "https://kv-techno.ru"
PAGES = sys.argv[1:] or ["/", "/prices", "/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp",
                         "/avtoyuristy", "/dlya-biznesa"]
OUT = "site_v2/sonnet/data/direct"
os.makedirs(OUT, exist_ok=True)

def fetch(url):
    r = subprocess.run(["curl", "-sL", "--max-time", "40", "-A", "Mozilla/5.0 (kv-landing-check)",
                        "-w", "\n%{http_code} %{url_effective}", url], capture_output=True, text=True, errors="replace")
    body, _, tail = r.stdout.rpartition("\n")
    code, _, final = tail.partition(" ")
    return code, final, body

def text(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).replace("&nbsp;", " ").strip()

rows = []
for p in PAGES:
    code, final, html = fetch(DOMAIN + p)
    title = text((re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I) or [None, ""])[1])[:120]
    h1s = [text(x)[:120] for x in re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.S | re.I)]
    row = {
        "page": p, "code": code, "final_url": final if final != DOMAIN + p else "",
        "title": title, "h1_count": len(h1s), "h1": " | ".join(h1s),
        "chat": "да" if ("kvchat" in html or "web-chat-slots" in html) else "нет",
        "tel_links": len(set(re.findall(r'href="tel:([^"]+)"', html))),
        "metrika_69311524": "да" if "69311524" in html else "нет",
        "webvisor_in_code": "да" if re.search(r"webvisor\s*:\s*true", html) else ("нет" if "69311524" in html else "—"),
        "html_kb": round(len(html.encode("utf-8")) / 1024),
    }
    rows.append(row)
    print("%s %s · H1 %d · чат %s · tel %d · счётчик %s · вебвизор %s · %d КБ" % (
        p, code, row["h1_count"], row["chat"], row["tel_links"], row["metrika_69311524"],
        row["webvisor_in_code"], row["html_kb"]))

with open(os.path.join(OUT, "landings.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
    w.writeheader()
    w.writerows(rows)
print("landings.csv: %d страниц" % len(rows))
