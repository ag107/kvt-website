"""Обрезка 8 картинок транспорта для полосы «Работаем с любым транспортом» на главной.

Исходники — квадраты 720×720 с маленькой машиной по центру и фиолетовым логотипом в углу.
Скрипт: убирает логотип, обрезает белые поля вокруг машины (оставляет 3 % воздуха),
сохраняет JPEG в папку kinds_out/. Запуск: python3 crop_kinds.py
Нужен Pillow: python3 -m pip install --user pillow
"""
import io
import os
import urllib.request

from PIL import Image

SRC = {
    "moto": "https://static.tildacdn.com/tild3236-6437-4666-b062-326333353038/ocenka-ushcherba-mot.jpg",
    "legkovye": "https://static.tildacdn.com/tild6136-6233-4639-b534-646561653230/ekspertiza-legkovogo.jpg",
    "premium": "https://static.tildacdn.com/tild6165-3937-4235-b234-303932356332/ekspertiza-premium-a.jpg",
    "electro": "https://static.tildacdn.com/tild3334-6162-4664-b336-306133353134/ekspertiza-elektromo.jpg",
    "furgon": "https://static.tildacdn.com/tild3639-6663-4333-b635-636665333663/ekspertiza-legkih-gr.jpg",
    "avtobus": "https://static.tildacdn.com/tild3635-3633-4334-b432-346266643166/ekspertiza-avtobusa.jpg",
    "gruzovye": "https://static.tildacdn.com/tild3338-3439-4833-b663-383764626638/ekspertiza-gruzovogo.jpg",
    "spectech": "https://static.tildacdn.com/tild3330-6165-4862-b130-316130616132/ekspertiza-spectehni.jpg",
}

OUT = "kinds_out"
os.makedirs(OUT, exist_ok=True)


def is_logo(r, g, b):
    # фиолетовый логотип: синий заметно больше зелёного, не белый и не серый
    return b > g + 40 and r > g + 10 and not (r > 230 and g > 230 and b > 230)


for name, url in SRC.items():
    data = urllib.request.urlopen(url).read()
    im = Image.open(io.BytesIO(data)).convert("RGB")
    w, h = im.size
    px = im.load()
    # 1) логотип — только в верхней левой четверти
    for y in range(h // 4):
        for x in range(w // 2):
            if is_logo(*px[x, y]):
                px[x, y] = (255, 255, 255)
    # 2) рамка машины: всё, что заметно темнее белого
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if min(r, g, b) < 225:
                xs.append(x)
                ys.append(y)
    if not xs:
        print(name, "— машина не найдена, проверь вручную")
        continue
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    pad = int(0.03 * max(x1 - x0, y1 - y0))
    box = (max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad))
    crop = im.crop(box)
    path = os.path.join(OUT, f"kv-kind-{name}.jpg")
    crop.save(path, quality=90)
    print(name, "->", path, crop.size)
