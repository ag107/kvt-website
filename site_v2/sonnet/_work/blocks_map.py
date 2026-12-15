#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KV-2026-12-15-01: карта блоков по опубликованному HTML (166 страниц).
Только чтение Tilda (curl), ничего не публикует.
Результат: site_v2/sonnet/state/blocks_map.csv (;)

Столбцы: url;group;hero;trust;steps;expert;docs;reviews;prices;faq;cases;hub_cards;seo_text;chat

Ячейка:
  * id оригинала — если блок на странице это Alias на общий оригинал (каталог «Оригиналы для Alias»);
  * recordid своего блока — если виден собственный (новый v2) блок;
  * старый — если виден видимый блок v1 того же назначения;
  * нет — ни того, ни другого;
  * ? — не уверен (не угадываем).

Определение Alias: в HTML блоки, стоящие на общий оригинал, имеют recordid,
равный recordid оригинала (та же цифра, что на странице-оригинале). Свои блоки —
уникальные recordid (6503xxxx/6623xxxx/6710xxxx — новые v2/Alias-сборки).
"""
import csv, os, re, sys, html, subprocess
from concurrent.futures import ThreadPoolExecutor

BASE = "https://kv-techno.ru"
ROOT = "site_v2/sonnet"
PAGES_CSV = ROOT + "/tilda_pages.csv"
OUT_CSV = ROOT + "/state/blocks_map.csv"
OUT_DIR = "/tmp/kvblocks"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)

REC_RE = re.compile(r'<div\s+id="rec(\d+)"([^>]*)>', re.S)
TPL_RE = re.compile(r'data-record-type="(\d+)"')
TAG = re.compile(r'<[^>]+>')

def clean(x):
    return re.sub(r'\s+', ' ', TAG.sub(' ', html.unescape(x or ''))).strip()

def blocks_of(txt):
    ms = list(REC_RE.finditer(txt))
    out = []
    for i, m in enumerate(ms):
        end = ms[i+1].start() if i+1 < len(ms) else len(txt)
        seg = txt[m.end():end]
        tm = TPL_RE.search(m.group(2))
        out.append({"rec": m.group(1), "tpl": tm.group(1) if tm else "",
                    "text": clean(seg)[:600]})
    return out

# ---------- страницы ----------
pages = []
with open(PAGES_CSV, encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        if r.get('published') != 'да':
            continue
        pid = int(r['pageid'])
        alias = (r.get('alias') or '').strip()
        path = '/' if pid == 19013450 else ('/' + alias if alias else '/page%s.html' % pid)
        pages.append({'pageid': pid, 'path': path})
PRICE_ORIGINALS = {
    458093109: "shared-prices-e1", 458095009: "shared-prices-e2", 458095409: "shared-prices-e3",
    458095909: "shared-prices-e4", 458096209: "shared-prices-e5", 458096409: "shared-prices-o1",
    458096709: "shared-prices-o2", 458096909: "shared-prices-o3", 458097409: "shared-prices-o4",
    458098109: "shared-prices-yu", 458099009: "shared-prices-kvadro", 458099109: "shared-prices-oborud",
    458099709: "shared-prices-akcii", 458100009: "shared-prices-doplaty",
    458100209: "shared-prices-sudebnaya", 458100609: "shared-prices-zaliv",
}
have = {p['pageid'] for p in pages}
for pid, slug in PRICE_ORIGINALS.items():
    if pid not in have:
        pages.append({'pageid': pid, 'path': '/' + slug})

def fetch(p):
    out = os.path.join(OUT_DIR, "%s.html" % p['pageid'])
    r = subprocess.run(["curl", "-s", "-L", "--max-time", "45", "-A", "Mozilla/5.0 (kv-audit)",
                        "-o", out, "-w", "%{http_code}", BASE + p['path'] + "?cb=1"],
                       capture_output=True, text=True)
    try: code = int(r.stdout.strip())
    except ValueError: code = 0
    return p, code, out

print("страниц:", len(pages), file=sys.stderr)
pages_by_id = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for p, code, out in ex.map(fetch, pages):
        pages_by_id[p['pageid']] = out

# ---------- группы (build/SHARED_groups.md) ----------
GROUPS = {
    "/services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp": "Э1",
    "/services/ocenka-utraty-tovarnoy-stoimosti": "Э1",
    "/strahovye-spory": "Э1",
    "/avtoyuristy": "Э1",
    "/services/ocenka-ushcherba-avtomobilya": "Э2",
    "/services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta": "Э3",
    "/services/ekspertiza-lkp-avtomobilya": "Э3",
    "/services/ekspertiza-dvigatelya": "Э3",
    "/services/ekspertiza-akpp": "Э3",
    "/services/ekspertiza-rulevoy-reyki": "Э3",
    "/spory-s-avtoservisom": "Э3",
    "/ekspertiza-dlya-suda": "Э4",
    "/services/ekspertiza-avtomobilya-dlya-suda": "Э4",
    "/services/trasologicheskaya-ekspertiza": "Э4",
    "/services/recenzii-na-ekspertizy": "Э4",
    "/ekspertiza-spectehniki": "Э5",
    "/services/ekspertiza-traktora": "Э5",
    "/services/ekspertiza-selskohozyaystvennoy-tehniki": "Э5",
    "/services/ekspertiza-kvadrocikla": "Э5",
    "/ekspertiza-oborudovaniya": "Э5",
    "/ocenka-dlya-nasledstva": "О1",
    "/services/ocenka-avtomobilya-dlya-nasledstva": "О1",
    "/services/ocenka-nedvizhimosti-dlya-nasledstva": "О1",
    "/services/ocenka-akciy-i-doley-dlya-nasledstva": "О1",
    "/services/ocenka-oruzhiya-dlya-nasledstva": "О1",
    "/ocenka-dlya-suda": "О2",
    "/services/ocenka-avtomobilya-dlya-suda": "О2",
    "/services/ocenka-nedvizhimosti-dlya-suda": "О2",
    "/services/recenziya-na-ocenku": "О2",
    "/services/ocenka-imushchestva-pri-bankrotstve": "О3",
    "/services/otsenka-stankov": "О3",
    "/services/ocenka-stroitelnoy-tehniki": "О3",
    "/ocenka-oborudovaniya": "О3",
    "/dlya-biznesa": "О3",
    "/services/ocenka-rynochnoj-stoimosti-avtomobilya": "О4",
    "/services/ocenka-motocikla": "О4",
    "/ocenka-gruzovyh-avtomobiley": "О4",
}
HUB = {"/nezavisimaya-ekspertiza", "/ekspertiza-avtomobiley", "/ocenka-ushcherba",
       "/ekspertiza-tehniki", "/avtotehnicheskaya-ekspertiza", "/nezavisimaya-ocenka",
       "/ocenka-transporta"}

def group_of(path):
    if path in GROUPS: return GROUPS[path]
    if path in HUB: return "раздел"
    return "другое"

# ---------- роли (порядок = порядок столбцов CSV) ----------
# Каждая роль: предикат по (tpl, text, rec). Первый подходящий блок = представитель.
# Старые v1 — по шаблонам 215/390/241 и старым recid; для них 'старый'.
OLD_TPL = {"215", "390", "241", "33", "396"}
OLD_RECS = {"608708741", "608697440", "605819694", "615908204"}

def is_old(b):
    return b["tpl"] in OLD_TPL or b["rec"] in OLD_RECS

def pick(blist, pred):
    # 1) новый/алиас-блок (не v1)
    for b in blist:
        if pred(b) and not is_old(b):
            return b["rec"]
    # 2) только v1 того же назначения
    for b in blist:
        if pred(b) and is_old(b):
            return "старый"
    return "нет"

# trust — преимущества/что получаете (844) и общий набор (6295551001/66239xxxx/6503172901)
def pred_trust(b):
    return (b["tpl"] == "844" or b["rec"] in ("6295551001", "6503172901")
            or b["rec"].startswith("66239") and b["tpl"] == "121"
            or "Что получаете" in b["text"] or "Преимущества" in b["text"])

def pred_hero(b):
    return b["tpl"] == "3532" or (b["tpl"] == "33" and ("Независимая" in b["text"] or "Экспертиза" in b["text"] or "Оценка" in b["text"])) \
        or (b["tpl"] in ("649", "650") and ("Экспертиза" in b["text"][:200] or "Оценка" in b["text"][:200]) and "Услуги раздела" not in b["text"] and "Все услуги" not in b["text"])

def pred_expert(b):
    return b["tpl"] == "121" and ("Канушин" in b["text"] or "Горобец" in b["text"])

def pred_docs(b):
    return b["tpl"] == "121" and ("Дипломы" in b["text"] or "Все документы" in b["text"] or "Документы по" in b["text"]) \
        or (b["tpl"] in ("215", "106") and ("Документы" in b["text"] or "Дипломы" in b["text"]))

def pred_reviews(b):
    return b["tpl"] == "121" and "Отзывы на Яндекс" in b["text"]

def pred_prices(b):
    return (b["tpl"] in ("513", "580") or ".uc-kv-prices" in b["text"]
            or b["rec"].startswith("67100") and b["tpl"] == "121"
            or (b["tpl"] == "131" and "Цены" in b["text"] and "Меню" not in b["text"])
            or (b["tpl"] == "106" and re.search(r"\d\s*₽", b["text"]))
            or (b["tpl"] in ("215", "396") and re.search(r"\d\s*₽", b["text"])))

def pred_faq(b):
    return (b["tpl"] == "43" and "Частые вопросы" in b["text"]) or b["tpl"] == "267" \
        or (b["tpl"] in ("215", "106") and ("Ответы на вопросы" in b["text"] or "Частые вопросы" in b["text"]))

def pred_cases(b):
    return b["tpl"] == "3281" or (b["tpl"] == "121" and "Примеры работ" in b["text"]) \
        or (b["tpl"] in ("215", "33") and "Примеры" in b["text"])

def pred_hub(b):
    # «Все услуги раздела»/хаб: 650 (TE600) с заголовком раздела либо 649
    return (b["tpl"] == "650" and (
        "Услуги раздела" in b["text"] or "Все услуги" in b["text"]
        or "Варианты заключения" in b["text"] or "Что говорит закон" in b["text"]
        or re.search(r"^(Оценка|Экспертиза|Сколько|Цены|Как)", b["text"]))
        or (b["tpl"] == "649" and (
            "Услуги раздела" in b["text"] or "Все услуги" in b["text"])))

def pred_steps(b):
    return (b["rec"] in ("6296376201", "6296414501")
            or (b["tpl"] == "513" and ("Как проходит" in b["text"] or "Как получить" in b["text"]))
            or (b["tpl"] == "650" and ("Как получить" in b["text"] or "Как проходит" in b["text"] or "Этапы" in b["text"]))
            or (b["tpl"] == "121" and ("Цена в чате" in b["text"] or "75 %" in b["text"] or "Отвечаете" in b["text"])))

def pred_seo(b):
    return (b["tpl"] == "43" and ("Независимая экспертиза" in b["text"]
            or "Независимая оценка" in b["text"] or "Оценка автомобиля" in b["text"]
            or "SEO" in b["text"]))

def pred_chat(b):
    # чат: T123 (131) с KVDATA/kvchat; не путать с блоком цен 67100xxxx (тоже 131)
    return b["tpl"] == "131" and ("KVDATA" in b["text"] or "kvchat" in b["text"].lower() or "#kvchat" in b["text"])

ROLES = [
    ("hero", pred_hero),
    ("trust", pred_trust),
    ("steps", pred_steps),
    ("expert", pred_expert),
    ("docs", pred_docs),
    ("reviews", pred_reviews),
    ("prices", pred_prices),
    ("faq", pred_faq),
    ("cases", pred_cases),
    ("hub_cards", pred_hub),
    ("seo_text", pred_seo),
    ("chat", pred_chat),
]

def has_hub_candidate(blist):
    # есть 650/649, но не разобран как hub_cards — значит, возможно, хаб
    return any(b["tpl"] in ("650", "649") for b in blist)

def classify(blist):
    res = [pick(blist, pred) for _, pred in ROLES]
    # hub_cards: нет уверенного блока, но есть 650/649 — не уверен
    hi = [i for i, (r, _) in enumerate(ROLES) if r == "hub_cards"][0]
    if res[hi] == "нет" and has_hub_candidate(blist):
        res[hi] = "?"
    return res

def main():
    rows = []
    stats = {r: {"новый": 0, "старый": 0, "нет": 0, "?": 0} for r, _ in ROLES}
    for p in pages:
        out = pages_by_id.get(p['pageid'])
        if not out or not os.path.exists(out):
            rows.append([p['path'], group_of(p['path'])] + ["нет"] * len(ROLES))
            continue
        txt = open(out, encoding='utf-8', errors='ignore').read()
        cls = classify(blocks_of(txt))
        rows.append([p['path'], group_of(p['path'])] + cls)
        for (r, _), v in zip(ROLES, cls):
            if v == "старый":
                stats[r]["старый"] += 1
            elif v == "нет":
                stats[r]["нет"] += 1
            elif v == "?":
                stats[r]["?"] += 1
            else:
                stats[r]["новый"] += 1
    with open(OUT_CSV, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(["url","group"] + [r for r, _ in ROLES])
        w.writerows(rows)
    print("строк:", len(rows), "->", OUT_CSV, file=sys.stderr)
    for r, _ in ROLES:
        print(f"{r:11}", stats[r], file=sys.stderr)

if __name__ == "__main__":
    main()
