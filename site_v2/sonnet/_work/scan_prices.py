#!/usr/bin/env python3
import subprocess,re,html
P=[("38446750","ekspertiza-avtomobiley"),("38446758","ekspertiza-tehniki"),("38146035","ocenka-ushcherba"),("38446728","avtotehnicheskaya-ekspertiza"),("38446732","nezavisimaya-ekspertiza"),("38446756","ekspertiza-oborudovaniya"),("38465811","ekspertiza-spectehniki"),("15092144","services/ocenka-ushcherba-avtomobilya"),("67221911","services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta"),("38121450","strahovye-spory"),("38117774","avtoyuristy"),("38117786","spory-s-avtoservisom"),("38146036","nezavisimaya-ocenka"),("38146051","ocenka-transporta"),("71714203","ocenka-gruzovyh-avtomobiley"),("38146045","ocenka-oborudovaniya"),("38146041","ocenka-dlya-suda"),("38145200","ocenka-dlya-nasledstva")]
def text(x):
    x=re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',x,flags=re.S|re.I)
    x=re.sub(r'<[^>]+>',' ',x)
    x=html.unescape(x)
    return re.sub(r'\s+',' ',x).strip()
for pid,alias in P:
    h=subprocess.run(["curl","-s","--max-time","30","https://kv-techno.ru/"+alias+"?v=12"],capture_output=True).stdout.decode("utf-8","replace")
    chunks=re.split(r'(?=<div class="record")',h)
    print("==",pid,alias)
    for ch in chunks:
        m=re.search(r'class="record"[^>]*recordid="(\d+)"[^>]*data-record-type="(\d+)"',ch)
        if not m: continue
        rid,typ=m.group(1),m.group(2)
        if 'off="n"' not in ch[:200]: continue
        t=text(ch)
        if ('₽' in t) or re.search(r'\bруб',t):
            # find price-ish fragment
            frag=''
            mm=re.search(r'.{0,70}₽.{0,20}',t)
            if mm: frag=mm.group(0)
            print(f"  rec {rid} tpl {typ}: {frag[:160]}")
