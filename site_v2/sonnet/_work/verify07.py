#!/usr/bin/env python3
import re, subprocess, time
P=[("38446750","ekspertiza-avtomobiley","Э"),("38446758","ekspertiza-tehniki","Э"),("38146035","ocenka-ushcherba","Э"),("38446728","avtotehnicheskaya-ekspertiza","Э"),("38446732","nezavisimaya-ekspertiza","Э"),("38446756","ekspertiza-oborudovaniya","Э"),("38465811","ekspertiza-spectehniki","Э"),("15092144","services/ocenka-ushcherba-avtomobilya","Э"),("67221911","services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta","Э"),("38121450","strahovye-spory","Ю"),("38117774","avtoyuristy","Ю"),("38117786","spory-s-avtoservisom","Ю"),("38146036","nezavisimaya-ocenka","О"),("38146051","ocenka-transporta","О"),("71714203","ocenka-gruzovyh-avtomobiley","О"),("38146045","ocenka-oborudovaniya","О"),("38146041","ocenka-dlya-suda","О"),("38145200","ocenka-dlya-nasledstva","О")]
HIDE=["605579057","609510895","609001928","966042166","964980231","964980321","348536920","966116056","962997186","963007336","963044551"]
NEW=[("429078809","services/nezavisimaya-ekspertiza-avtomobilya-posle-dtp"),("441994409","services/ekspertiza-zaliva-kvartiry"),("441363809","services/ocenka-rynochnoj-stoimosti-avtomobilya"),("440771209","services/ocenka-avtomobilya-dlya-nasledstva")]
OLD=["605819694","608691296","608708741","608697440","615908204"]
def get(url):
    for i in range(3):
        r=subprocess.run(["curl","-s","--max-time","25",url],capture_output=True)
        if r.returncode==0 and r.stdout: return r.stdout.decode("utf-8","replace")
        time.sleep(2)
    return None
print("== 18 pages ==",flush=True)
for pid,alias,typ in P:
    h=get("https://kv-techno.ru/"+alias+"?v=9")
    if h is None:
        print(pid,typ,alias,"ERR",flush=True); continue
    ids=set(re.findall(r'id="rec(\d+)"',h))
    names=set(re.findall(r'<a name="([^"]+)"',h))
    hrefs=set(re.findall(r'href="#([^"]+)"',h))
    missing=sorted(a for a in hrefs if a and a not in names)
    vis=[t for t in HIDE if t in ids]
    print(f"{pid} {typ} {alias}: hidden_visible={vis or 'нет'} cases={'6476652301' in ids} anchor={'kv-cases' in names} missing={missing or 'нет'}",flush=True)
print("== new pages: old FAQ visible ==",flush=True)
for pid,alias in NEW:
    h=get("https://kv-techno.ru/"+alias+"?v=9")
    if h is None: print(pid,"ERR",flush=True); continue
    ids=set(re.findall(r'id="rec(\d+)"',h))
    print(pid,alias,"old_faq=",[t for t in OLD if t in ids],"types=",[t for t in ["267","664","1119"] if t in ids],"faq_anchor=",('<a name="kv-faq-open"' in h),flush=True)
