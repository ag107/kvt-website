#!/usr/bin/env python3
# Готовит новый HTML-код блока цен: ширина 10 колонок со сдвигом 1.
import re, sys

IDS = [458093109, 458095009, 458095409, 458095909, 458096209, 458096409,
       458096709, 458096909, 458097409, 458098109, 458099009, 458099109,
       458099709, 458100009, 458100209]  # залив 458100609 не трогаем

MEDIA = ("@media(min-width:960px) and (max-width:1199px){"
         ".uc-kv-prices{max-width:calc(940px*5/6);"
         "margin-left:auto;margin-right:auto}}\n")


def get_code(pid):
    s = open('/tmp/kvhtml/%s.html' % pid, encoding='utf-8', errors='ignore').read()
    starts = [m.end() for m in re.finditer(r'<!-- nominify begin -->', s)]
    # второй nominify — код блока; ищем тот, за которым идёт <style>.uc-kv-prices
    i = s.find('<style>.uc-kv-prices')
    if i < 0:
        raise SystemExit('no block css %s' % pid)
    j = s.find('<!-- nominify end -->', i)
    return s[i:j].strip()


def new_code(pid):
    code = get_code(pid)
    code = code.replace('max-width:1160px;margin:0 auto', 'max-width:960px;margin:0 auto', 1)
    code = code.replace('}\n.uc-kv-prices .kv-prices__title', '}\n' + MEDIA + '.uc-kv-prices .kv-prices__title', 1)
    code = code.replace('@media(max-width:960px){.uc-kv-prices{max-width:940px}',
                        '@media(max-width:960px){.uc-kv-prices{max-width:100%}', 1)
    return code


if __name__ == '__main__':
    pid = int(sys.argv[1])
    c = new_code(pid)
    assert 'max-width:960px;margin:0 auto' in c
    assert MEDIA.strip() in c
    assert 'max-width:100%}' in c
    sys.stdout.write(c)
