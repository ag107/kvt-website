#!/usr/bin/env python3
"""Карта блоков по снимку сайта (архитектор, 15.12). Вход: site_v2/sonnet/data/snapshot/*.json.
Выход: memory/blocks_map.csv. Ячейка: N — новый (id), С — старый (id), N+С — оба видны, пусто — нет."""
import csv, glob, json, re, collections
R = [json.loads(l) for f in sorted(glob.glob('site_v2/sonnet/data/snapshot/part-*.json')) for l in open(f, encoding='utf-8')]
PL = {r['url']: r for r in csv.DictReader(open('site_v2/sonnet/page_list_v5.csv', encoding='utf-8'))}
GROUPS = {}
for line in open('site_v2/sonnet/build/SHARED_groups.md', encoding='utf-8'):
    m = re.match(r'\|\s*([ЭОЮ]\d?)\s*·[^|]*\|(.*)\|', line)
    if m:
        for u in re.findall(r'`(/[^`]+)`', m.group(2)): GROUPS[u] = m.group(1)
HUBS = set(re.findall(r'^## (/\S+)', open('site_v2/sonnet/build/HUBS_cards.md', encoding='utf-8').read(), re.M))
# оригиналы из каталога: recordid -> роль
ORIG = {}
cat = open('site_v2/sonnet/00_КАТАЛОГ.md', encoding='utf-8').read()
cat = cat[cat.index('## Оригиналы для Alias'):]
for line in cat.splitlines():
    if not line.startswith('| `'): continue
    name = line.split('|')[1].lower()
    role = ('global' if ('sys ·' in name) else 'trust' if 'преимуществ' in name else 'steps' if 'цифра и шаги' in name
            else 'sample' if 'пример заключения' in name else 'docs' if 'документы' in name
            else 'expert' if ('эксперт' in name or 'оценщик' in name) else 'reviews' if 'отзывы' in name
            else 'prices' if 'цены' in name else 'contacts' if 'контакты' in name else None)
    if role:
        for rid in re.findall(r'\b6\d{9}\b', line.split('|')[3] if len(line.split('|')) > 3 else ''): ORIG[rid] = role
cnt = collections.Counter(b['rec'] for r in R for b in r.get('blocks', []))
GLOBAL = {k for k, v in cnt.items() if v > 60} | {k for k, v in ORIG.items() if v == 'global'}
KW = [('faq', r'частые вопрос|вопросы и ответ|^вопрос'), ('law', r'что говорит закон'), ('cases', r'примеры работ|кейс|судебн\w* практик'),
      ('reviews', r'отзыв'), ('docs', r'диплом|сертификат|разрешительн|документы по (экспертиз|оценк)'), ('steps', r'этап|как мы работаем|как проходит|как получить|шаг'),
      ('prices', r'цен[аыы]|стоимост|сколько стоит'), ('expert', r'эксперт\w* [А-ЯЁ]|оценщик [А-ЯЁ]|канушин|горобец'),
      ('related', r'смежные услуги|статьи по теме'), ('trust', r'почему мы|преимуществ|нам доверяют')]
ROLES = ['hero', 'trust', 'steps', 'prices', 'expert', 'sample', 'docs', 'cases', 'faq', 'law', 'reviews', 'hub_cards', 'related', 'seo_text']
def role_of(b, page, first):
    if b['rec'] in ORIG: return ORIG[b['rec']]
    h = ' '.join(b['h']).lower(); t = (h + ' ' + b['text'][:300]).lower()
    if first: return 'hero'
    if page in HUBS and b['tpl'] in ('650', '649') and b['h']: return 'hub_cards'
    if b['tpl'] == '43':
        if re.search(r'вопрос', h): return 'faq'
        if len(b['text']) > 250: return 'seo_text'
    for role, rx in KW:
        if re.search(rx, h or t[:120]): return role
    if b['rub'] >= 3: return 'prices'
    if b['tpl'] == '43' and len(b['text']) > 600: return 'seo_text'
    return None
SHEETS = ' '.join(open(f, encoding='utf-8').read() for f in glob.glob('site_v2/sonnet/build/*.md'))
SHEETS = re.sub(r'\s+', ' ', SHEETS)
def from_sheet(b):
    t = b['text']
    return any(len(t) > 60 and t[i:i+40] in SHEETS for i in (0, 20, 40))
rows = []
for r in R:
    u = r['url']; folder = r.get('folder', '')
    kind = 'v2' if u in PL else ('старая' if folder.startswith('5') else None)
    if not kind or not r.get('blocks'): continue
    cells = collections.defaultdict(list); first = True; unknown = 0
    for b in r['blocks']:
        if b['rec'] in GLOBAL: continue
        if not b['h'] and len(b['text']) < 5: continue
        ro = role_of(b, u, first); first = False
        if ro is None: unknown += 1; continue
        if ro in ('global', 'contacts'): continue
        cells[ro].append(('N' if (len(b['rec']) == 10 or from_sheet(b)) else 'С') + b['rec'])
    row = {'url': u, 'kind': kind, 'group': GROUPS.get(u, 'раздел' if u in HUBS else ''), 'shows': PL.get(u, {}).get('shows_13w', ''), 'unknown': unknown}
    for ro in ROLES:
        v = cells.get(ro, [])
        n = [x[1:] for x in v if x[0] == 'N']; o = [x[1:] for x in v if x[0] == 'С']
        row[ro] = ('N' if n else '') + ('+С' if n and o else 'С' if o else '')
    rows.append(row)
with open('memory/blocks_map.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['url', 'kind', 'group', 'shows'] + ROLES + ['unknown'], delimiter=';'); w.writeheader(); w.writerows(rows)
c = collections.Counter(r['kind'] for r in rows); print('строк', len(rows), dict(c))
for ro in ROLES:
    k = collections.Counter(r[ro] for r in rows); print(ro.ljust(10), dict(k))
