#!/usr/bin/env python3
import ssl, re, urllib.request
SSLCTX=ssl._create_unverified_context()
P={
"38446750":"Э1? /ekspertiza-avtomobiley",
"38446758":"Э /ekspertiza-tehniki",
"38146035":"Э /ocenka-ushcherba",
"38446728":"Э /avtotehnicheskaya-ekspertiza",
"38446732":"Э /nezavisimaya-ekspertiza",
"38446756":"Э5 /ekspertiza-oborudovaniya",
"38465811":"Э5 /ekspertiza-spectehniki",
"15092144":"Э2 /services/ocenka-ushcherba-avtomobilya",
"67221911":"Э3 /services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta",
"38121450":"Ю /strahovye-spory",
"38117774":"Ю /avtoyuristy",
"38117786":"Ю /spory-s-avtoservisom",
"38146036":"О4 /nezavisimaya-ocenka",
"38146051":"О4 /ocenka-transporta",
"71714203":"О4 /ocenka-gruzovyh-avtomobiley",
"38146045":"О3 /ocenka-oborudovaniya",
"38146041":"О2 /ocenka-dlya-suda",
"38145200":"О1 /ocenka-dlya-nasledstva",
}
ALIAS={"38446750":"ekspertiza-avtomobiley","38446758":"ekspertiza-tehniki","38146035":"ocenka-ushcherba","38446728":"avtotehnicheskaya-ekspertiza","38446732":"nezavisimaya-ekspertiza","38446756":"ekspertiza-oborudovaniya","38465811":"ekspertiza-spectehniki","15092144":"services/ocenka-ushcherba-avtomobilya","67221911":"services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta","38121450":"strahovye-spory","38117774":"avtoyuristy","38117786":"spory-s-avtoservisom","38146036":"nezavisimaya-ocenka","38146051":"ocenka-transporta","71714203":"ocenka-gruzovyh-avtomobiley","38146045":"ocenka-oborudovaniya","38146041":"ocenka-dlya-suda","38145200":"ocenka-dlya-nasledstva"}
for pid,label in P.items():
    url="https://kv-techno.ru/"+ALIAS[pid]
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
        h=urllib.request.urlopen(req,timeout=30,context=SSLCTX).read().decode("utf-8","replace")
    except Exception as e:
        print(pid,label,"ERR",e); continue
    ids=sorted(set(re.findall(r'id="rec(\d+)"',h)))
    faq=bool(re.search(r'name="kv-faq-open"',h))
    print("==",pid,label,"faq_open",faq)
    print("  ", " ".join(ids))
