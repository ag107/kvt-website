#!/usr/bin/env python3
import ssl, urllib.request, re, subprocess
BASE='https://kv-techno.tilda.ws'
checks=[
('/services/ocenka-utraty-tovarnoy-stoimosti',['Цены на экспертизу после ДТП']),
('/strahovye-spory',['Цены на экспертизу после ДТП','Цены на услуги юриста']),
('/services/ocenka-ushcherba-avtomobilya',['Цены на оценку ущерба автомобиля']),
('/services/nezavisimaya-ekspertiza-avtomobilya-posle-remonta',['Цены на экспертизу качества ремонта']),
('/services/ekspertiza-lkp-avtomobilya',['Цены на экспертизу качества ремонта']),
('/services/ekspertiza-dvigatelya',['Цены на экспертизу качества ремонта']),
('/services/ekspertiza-akpp',['Цены на экспертизу качества ремонта']),
('/services/ekspertiza-rulevoy-reyki',['Цены на экспертизу качества ремонта']),
('/spory-s-avtoservisom',['Цены на экспертизу качества ремонта','Цены на услуги юриста']),
('/ekspertiza-dlya-suda',['Цены на экспертизу для суда']),
('/services/ekspertiza-avtomobilya-dlya-suda',['Цены на экспертизу для суда']),
('/services/trasologicheskaya-ekspertiza',['Цены на экспертизу для суда']),
('/services/recenzii-na-ekspertizy',['Цены на экспертизу для суда']),
('/ekspertiza-spectehniki',['Цены на экспертизу ущерба техники']),
('/services/ekspertiza-traktora',['Цены на экспертизу ущерба техники']),
('/services/ekspertiza-selskohozyaystvennoy-tehniki',['Цены на экспертизу ущерба техники']),
('/ocenka-dlya-nasledstva',['Цены на оценку для нотариуса']),
('/services/ocenka-avtomobilya-dlya-nasledstva',['Цены на оценку для нотариуса']),
('/ocenka-dlya-suda',['Цены на оценку для суда']),
('/services/ocenka-avtomobilya-dlya-suda',['Цены на оценку для суда']),
('/services/ocenka-nedvizhimosti-dlya-suda',['Цены на оценку для суда']),
('/services/ocenka-imushchestva-pri-bankrotstve',['Цены на оценку для бизнеса']),
('/services/ocenka-stroitelnoy-tehniki',['Цены на оценку для бизнеса']),
('/dlya-biznesa',['Цены на оценку для бизнеса']),
('/services/ocenka-rynochnoj-stoimosti-avtomobilya',['Цены на оценку рыночной стоимости']),
('/services/ocenka-motocikla',['Цены на оценку рыночной стоимости']),
('/ocenka-gruzovyh-avtomobiley',['Цены на оценку рыночной стоимости']),
('/avtoyuristy',['Цены на услуги юриста']),
('/services/ekspertiza-kvadrocikla',['Цены на экспертизу квадроцикла']),
('/ekspertiza-oborudovaniya',['Сколько стоит']),
('/services/otsenka-stankov',['Сколько стоит']),
('/ocenka-oborudovaniya',['Сколько стоит']),
('/services/ocenka-akciy-i-doley-dlya-nasledstva',['Цены на оценку акций и долей для нотариуса']),
('/prices',['Цены на экспертизу после ДТП','Цены на оценку ущерба автомобиля','Цены на услуги юриста','Цены на экспертизу качества ремонта','Цены на экспертизу для суда','Цены на экспертизу ущерба техники','Цены на оценку рыночной стоимости','Цены на оценку для бизнеса','Цены на оценку для суда','Цены на оценку для нотариуса','Что оцениваем','Доплаты и скидки','Судебная экспертиза по назначению суда']),
('/services/ocenka-nedvizhimosti-dlya-nasledstva',[]),
('/services/ocenka-oruzhiya-dlya-nasledstva',[]),
('/services/recenziya-na-ocenku',[]),
]
ctx=ssl._create_unverified_context()
bad=[]
for url,expect in checks:
    req=urllib.request.Request(BASE+url+'?nocache=555',headers={'User-Agent':'Mozilla/5.0'})
    try:
        out=subprocess.run(['curl','-s','-w','\n%{http_code}',BASE+url+'?nocache=555'],capture_output=True,text=True,timeout=90)
        body,code=out.stdout.rsplit('\n',1)
        code=int(code.strip()); b=body
    except Exception as e:
        print('ERR',url,e); bad.append(url); continue
    counts={e:b.count(e) for e in expect}
    new=b.count('uc-kv-prices')
    ok = code==200 and all(counts[e]>=1 for e in expect)
    if expect==[]:
        ok = code==200 and 'uc-kv-prices' not in b
    extra=''
    if '/prices'==url:
        extra='zaliv=%d'%b.count('Одна комната — 16')
    print(('OK ' if ok else 'BAD'),code,url,{k:v for k,v in counts.items()},'new',new,extra)
    if not ok: bad.append(url)
print('BAD',bad)
