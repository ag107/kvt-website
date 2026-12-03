#!/usr/bin/env python3
"""Чат КВ-Техно, блок 2: вход «Показать фото эксперту» снаружи чата.

    python3 patch_photo_entry.py <код блока 2 из Tilda> <куда записать>

Добавляет в window.kvChat метод photo(): убирает кнопки, пишет от клиента
«Показать фото эксперту» и открывает ту же форму «Проверка по фото» (Битрикс №29),
что и кнопка внутри чата. Его вызывает надстройка (блок 3) по ссылке #chat-photo.

Код блока 2 сжат (terser), имена функций короткие — скрипт находит их по тексту:
  проверка по фото — функция с « · Сначала проверка по фото»;
  убрать кнопки    — функция с querySelectorAll(".kc-pills,.kc-hint");
  реплика клиента  — функция с "kc-row kc-me".
Если хоть одно место не найдено ровно один раз — останавливается и ничего не пишет.
Остальная логика чата не меняется. Версия 2026-12-03.
"""
import re, sys

def one(pattern, s, what):
    m = re.findall(pattern, s)
    if len(m) != 1:
        sys.exit("ОШИБКА: %s найдено %d раз" % (what, len(m)))
    return m[0]

def main(src, dst):
    s = open(src, encoding="utf-8").read()
    if "photo(){" in s:
        sys.exit("Уже пропатчено (есть photo() в window.kvChat) — ничего не делаю.")
    photo = one(r'function ([\w$]+)\(\)\{[\w$]+\.notes=[\w$]+\(\)\+" · Сначала проверка по фото"', s, "функция проверки по фото")
    clear = one(r'function ([\w$]+)\(\)\{[\w$]+\.querySelectorAll\("\.kc-pills,\.kc-hint"\)', s, "функция «убрать кнопки»")
    me = one(r'function ([\w$]+)\([\w$]+\)\{const [\w$]+=[\w$]+\("div","kc-row kc-me"\)', s, "функция «реплика клиента»")
    api = r'(window\.kvChat=\{get state\(\)\{return\{session_key:[\w$]+,slots:\{\.\.\.[\w$]+\}\}\})\}'
    one(api, s, "window.kvChat")
    s = re.sub(api, lambda m: m.group(1) + ',photo(){%s(),%s("Показать фото эксперту"),%s()}}' % (clear, me, photo), s, count=1)
    s = s.replace("<!-- КВ-Техно · чат расчёта стоимости · блок 2 из 2 (чат).",
                  "<!-- КВ-Техно · чат расчёта стоимости · блок 2 из 2 (чат). Вход «фото эксперту» 2026-12-03.", 1)
    open(dst, "w", encoding="utf-8").write(s)
    print("Готово: window.kvChat.photo() →", photo + "()", "| файл:", dst)

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
