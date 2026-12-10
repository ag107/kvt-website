#!/usr/bin/env python3
# KV-2026-12-10-01 п.5/п.7: CSV по /tmp/audit.json
import csv, json, re, os
from collections import defaultdict

a = json.load(open('/tmp/audit.json'))
pages = a['pages']
pid_by_path = {p['path']: p['pageid'] for p in pages}
path_by_pid = {p['pageid']: p['path'] for p in pages}
title_by_pid = {p['pageid']: p['title'] for p in pages}

header = set(a['header_links'])
footer = set(a['footer_links'])
inbound = a['inbound']  # path -> [pageids]
nosearch = a['nosearch']

os.makedirs('site_v2/sonnet/data', exist_ok=True)

# ---------- links_inbound.csv ----------
rows = []
for p in pages:
    path = p['path']
    src = [s for s in inbound.get(path, []) if str(s) != str(p['pageid'])]
    froms = [path_by_pid.get(int(s), '/page%s.html' % s) for s in src]
    rows.append({
        'url': path,
        'pageid': p['pageid'],
        'in_header': 'да' if path in header else 'нет',
        'in_footer': 'да' if path in footer else 'нет',
        'inbound_count': len(src),
        'inbound_from': ' | '.join(froms[:5]),
        'nosearch': 'да' if nosearch.get(str(p['pageid'])) else 'нет',
        'folder': p['folder'],
    })
with open('site_v2/sonnet/data/links_inbound.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['url', 'pageid', 'in_header', 'in_footer',
                                      'inbound_count', 'inbound_from', 'nosearch', 'folder'],
                       delimiter=';')
    w.writeheader()
    w.writerows(rows)

# ---------- paddings.csv ----------
# 10.12: соседи считаются по порядку в DOM (как на странице), а не по recordid.
by = defaultdict(list)
for b in a['blocks']:
    by[str(b['pageid'])].append(b)


def fam(bg):
    """фон блока, сведённый к видимым группам (пусто = фон страницы, белый)"""
    bg = (bg or '').strip().lower()
    if bg in ('', 'transparent', '#ffffff', 'white'):
        return '#ffffff'
    if bg in ('#f4f5f7', '#f4f5f6'):
        return '#f4f5f7'
    if bg in ('#eef0f3', '#ecf2fa', '#f2f2f2', '#eeeeee', '#efefef'):
        return 'light'
    if bg in ('#1b1642', '#1c1642', '#111111'):
        return '#14213d'
    return bg


def anchor(pid, rec):
    s = open('/tmp/kvhtml/%s.html' % pid, encoding='utf-8', errors='ignore').read()
    i = s.find('id="rec%s"' % rec)
    head = s[max(0, i - 200):i]
    m = re.findall(r'<a\s+name="([^"]+)"', head)
    return m[-1] if m else ''


FIXED = {(441994409, '6517885901'), (440771209, '6503275201'), (441363809, '6510811001'),
         (15162056, '540933415'), (64298835, '879929401'),
         (67221911, '965465141'), (15092144, '966116121')}
rows = []
for p in pages:
    pid = str(p['pageid'])
    bl = by.get(pid, [])
    for i, b in enumerate(bl):
        if b['tplid'] == '121':
            continue  # Alias: отступы у оригинала
        t = b['top']
        bot = b['bottom']
        if not ((t is not None and t < 60) or (bot is not None and bot < 60)):
            continue
        prev = bl[i - 1] if i > 0 else None
        nxt = bl[i + 1] if i + 1 < len(bl) else None
        an = anchor(p['pageid'], b['rec'])
        svyazka = ''
        if b['tplid'] == '215':
            svyazka = 'служебный'
        elif re.match(r'kv-(faq|stages|prices|plate|section|cases|docs|advantages|expert)', an):
            svyazka = 'связка (CSS)'
        elif t is not None and t < 60 and prev and prev['bottom'] == 0 and fam(prev['bg']) == fam(b['bg']):
            svyazka = 'связка с %s' % prev['rec']
        elif bot is not None and bot < 60 and nxt and nxt['top'] == 0 and fam(nxt['bg']) == fam(b['bg']):
            svyazka = 'связка с %s' % nxt['rec']
        elif prev is None and t == 0:
            svyazka = 'первый блок страницы'
        else:
            svyazka = 'не в связке'
        bg = fam(b['bg'])
        nb = []
        if t is not None and t < 60 and prev:
            nb.append('верх: ' + ('тот же' if fam(prev['bg']) == bg else 'другой'))
        if bot is not None and bot < 60 and nxt:
            nb.append('низ: ' + ('тот же' if fam(nxt['bg']) == bg else 'другой'))
        fixed = ''
        if (int(p['pageid']), b['rec']) in FIXED:
            fixed = 'да: 60px / 40px'
        rows.append({'url': p['path'], 'blockid': b['rec'], 'tplid': b['tplid'],
                     'top': '' if t is None else int(t),
                     'bottom': '' if bot is None else int(bot),
                     'связка': svyazka, 'фон соседа': '; '.join(nb),
                     'исправлено': fixed})
with open('site_v2/sonnet/data/paddings.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['url', 'blockid', 'tplid', 'top', 'bottom',
                                      'связка', 'фон соседа', 'исправлено'], delimiter=';')
    w.writeheader()
    w.writerows(rows)

# ---------- статистика ----------
site = [p for p in pages if p['role'] == 'site']
no_hdr = [p for p in site if p['path'] not in header]
orph = [p for p in site if not [s for s in inbound.get(p['path'], []) if str(s) != str(p['pageid'])]]
no_hdr_orph = [p for p in no_hdr if p in orph]
stats = {
    'pages': len(pages), 'site': len(site),
    'nosearch_site': sum(1 for p in site if nosearch.get(str(p['pageid']))),
    'no_header_site': len(no_hdr),
    'no_header_orphan': len(no_hdr_orph),
    'orphan_site': len(orph),
    'orphan_list': [{'pageid': p['pageid'], 'url': p['path'], 'title': p['title'], 'folder': p['folder']} for p in orph],
    'no_header_list': [{'pageid': p['pageid'], 'url': p['path'], 'title': p['title'], 'folder': p['folder']} for p in no_hdr],
    'paddings_rows': len(rows),
    'paddings_fixed': len(FIXED),
    'header_links': len(header), 'footer_links': len(footer),
}
json.dump(stats, open('/tmp/stats.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in stats.items() if not k.endswith('_list')}, ensure_ascii=False, indent=1))
print('no_header sample:')
for p in no_hdr:
    print(' ', p['pageid'], p['path'], '|', p['title'][:55], '|', p['folder'][:30])
