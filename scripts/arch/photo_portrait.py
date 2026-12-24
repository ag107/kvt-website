#!/usr/bin/env python3
"""Портрет для сайта из исходника: кадр по голове, свет, баланс — за один проход, без резкости.
Инструкция: memory/photo-editing.md

Известный человек (точки в PRESETS):
  photo_portrait.py make media/НОВОЕ_ИМЯ.jpg ИСХОДНИК.jpg --preset ozerov
Новый человек (точки в пикселях исходника):
  photo_portrait.py grid ИСХОДНИК.jpg сетка.png                    — снимок с сеткой, чтобы снять точки
  photo_portrait.py make media/НОВОЕ_ИМЯ.jpg ИСХОДНИК.jpg --cx 831 --top 95 --chin 392 --wall 300,100,600,300 --ev 0.6
Проверка:
  photo_portrait.py row ряд.png фото1.jpg фото2.jpg …              — люди в ряд, как на сайте

Нужны: numpy, opencv-python-headless, Pillow.
"""
import argparse, io, os
import cv2, numpy as np
from PIL import Image, ImageCms, ImageDraw, ImageOps

L = np.float32([.2126, .7152, .0722])
# base — ширина исходника, по которой сняты точки: файл другого размера пересчитается сам
PRESETS = {
    "kanushin": dict(base=1600, cx=831, top=95, chin=392, head=.338, gap=.060, ev=.62, wb=.35, wall=(300, 100, 600, 300)),
    "ozerov":   dict(base=1600, cx=790, top=193, chin=496, head=.338, gap=.060, ev=.95, wb=.45, wall=(200, 150, 520, 340)),
    "gorobets": dict(base=2516, cx=638*1.99, top=322*1.99, chin=664*1.99, head=.332, gap=.068, ev=.80, wb=.5,
                     wall=(200, 300, 800, 900), calm=.36, fill=.52, eyes=.20),
}


def load(p):
    """Поворот по EXIF и перевод цветового профиля в sRGB — до любой обработки."""
    im = ImageOps.exif_transpose(Image.open(p))
    icc = im.info.get("icc_profile")
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                       ImageCms.createProfile("sRGB"), outputMode="RGB")
    return im.convert("RGB")


def lin(v): return np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4).astype(np.float32)
def srgb(v): v = np.clip(v, 0, None); return np.where(v <= .0031308, v*12.92, 1.055*v**(1/2.4)-.055).astype(np.float32)


def rolloff(a, k):
    """Света сжать плавно, по яркости: оттенок кожи не меняется, белого провала нет."""
    y = (a@L)[..., None]
    return a*np.where(y > .6, .6+k*np.tanh((y-.6)/k), y)/np.maximum(y, 1e-6)


def frame(im, W, H, cx, top, chin, head, gap, ev, wb, wall):
    a = lin(np.asarray(im).astype(np.float32)/255)
    w = np.median(a[wall[1]:wall[3], wall[0]:wall[2]].reshape(-1, 3), 0)
    s = np.clip(srgb(rolloff(a*(1+((w@L)/w-1)*wb)*2**ev, .38)), 0, 1).astype(np.float32)
    h = (chin-top)/head; k = H/h; x0 = cx-h*W/H/2; y0 = top-gap*h
    print(f"вырезка {h*W/H:.0f}×{h:.0f} px, масштаб ×{k:.2f}" + (" — увеличение: деталей больше, чем в исходнике, не станет" if k > 1 else " — уменьшение, хорошо"))
    if x0 < 0 or y0 < 0 or x0+h*W/H > s.shape[1]+1 or y0+h > s.shape[0]+1:
        print("ВНИМАНИЕ: кадр выходит за край исходника, край размажется — уменьши gap, увеличь head или сдвинь cx")
    if k < 1:
        s = cv2.GaussianBlur(s, (0, 0), .35/k)          # от ряби при уменьшении
    s = np.clip(cv2.warpAffine(s, np.float32([[k, 0, -x0*k], [0, k, -y0*k]]), (W, H),
                               flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1)
    return s, ((cx-x0)*k, gap*H, (chin-top)*k)           # центр лица, макушка, высота головы — уже в кадре


def grid_(s, f):
    """Координаты в «головах»: x от центра лица, y от макушки. Маски держатся за лицо, а не за рамку."""
    yy, xx = np.mgrid[0:s.shape[0], 0:s.shape[1]].astype(np.float32)
    return (xx-f[0])/f[2], (yy-f[1])/f[2]


def calm_red(s, f, k):
    """Убавить красноту только на лице. Яркость L не трогаем: в ней детали."""
    x, y = grid_(s, f); b = cv2.cvtColor(s, cv2.COLOR_RGB2LAB); A = b[..., 1]
    m = np.exp(-np.maximum((x/.518)**2+((y-.522)/.501)**2-.75, 0)*3)
    w = cv2.GaussianBlur(np.clip((A-9)/8, 0, 1)*m, (0, 0), 3*f[2]/417)
    b[..., 1] = A-w*(A-9)*k; b[..., 2] += w*(A-9)*k*.22
    return np.clip(cv2.cvtColor(b, cv2.COLOR_LAB2RGB), 0, 1)


def fill_face(s, f, fill, eyes, eye_x=(-.159, .172), eye_y=.341):
    """Свет от «отражателя» на лицо: сильнее в тенях, края плавные."""
    x, y = grid_(s, f)
    a = lin(s)*np.float32([1.015, 1, .9805])
    r = np.sqrt(((x-.011)/.474)**2+((y-.418)/.501)**2)
    g = np.exp(-np.maximum(r-.55, 0)**2/.16)[..., None]
    q = (a@L)[..., None]
    a = a*(1+g*fill*(.45+.75*np.clip(1-q/.42, 0, 1)))
    a = a*(1+eyes*sum(np.exp(-(((x-e)/.099)**2+((y-eye_y)/.051)**2)) for e in eye_x)[..., None])
    q = (a@L)[..., None]
    a = a*(1+.10*np.clip((.5-q)/.12, 0, 1)*(1-g)*np.clip((y-.732)/.14, 0, 1)[..., None])       # тёмная одежда
    b = cv2.cvtColor(np.clip(srgb(rolloff(a, .36)), 0, 1).astype(np.float32), cv2.COLOR_RGB2LAB)
    A, B = b[..., 1].copy(), b[..., 2].copy()
    sk = cv2.GaussianBlur(np.clip((A-4)/6, 0, 1)*np.clip((B-2)/5, 0, 1)*g[..., 0], (0, 0), 2*f[2]/417)
    b[..., 1] = A-np.maximum(A-15, 0)*.34*sk; b[..., 2] = B+2.6*sk
    return np.clip(cv2.cvtColor(b, cv2.COLOR_LAB2RGB), 0, 1)


def measure(s, f):
    """Медиана Lab по лицу (лоб–щёки) и по фону у верхних углов."""
    b = cv2.cvtColor(s.astype(np.float32), cv2.COLOR_RGB2LAB); x, y = grid_(s, f)
    c = b[(np.abs(x) < .28) & (y > .2) & (y < .75)]; H, W = s.shape[:2]
    c = np.median(c, 0); w = np.median(np.concatenate([b[:H//12, :W//6].reshape(-1, 3), b[:H//12, -W//6:].reshape(-1, 3)]), 0)
    print(f"лицо: яркость {c[0]:.0f}, краснота {c[1]:.0f}, желтизна {c[2]:.0f}; фон: яркость {w[0]:.0f}, оттенок {w[1]:+.0f}/{w[2]:+.0f}")


def make(o):
    p = dict(PRESETS[o.preset]) if o.preset else dict(head=.338, gap=.060, ev=.6, wb=.4)
    for n in ("cx", "top", "chin", "wall", "head", "gap", "ev", "wb", "calm", "fill", "eyes"):
        if getattr(o, n) is not None: p[n] = getattr(o, n)
    if any(n not in p for n in ("cx", "top", "chin", "wall")):
        raise SystemExit("нужны --cx --top --chin --wall (снять по команде grid) или --preset")
    if os.path.exists(o.out): raise SystemExit(f"{o.out} уже есть: для Tilda нужно новое имя")
    im = load(o.src); q = im.width/p.pop("base", im.width)
    for n in ("cx", "top", "chin"): p[n] *= q
    p["wall"] = tuple(round(v*q) for v in p["wall"])
    calm, fill, eyes = p.pop("calm", 0), p.pop("fill", 0), p.pop("eyes", 0)
    W, H = (int(v) for v in o.size.lower().split("x"))
    s, f = frame(im, W, H, **p)
    if calm: s = calm_red(s, f, calm)
    if fill or eyes: s = fill_face(s, f, fill, eyes)
    measure(s, f)
    # один раз и без прореживания цвета (4:4:4): иначе мылятся губы, глаза, край рубашки
    Image.fromarray((s*255).round().astype(np.uint8)).save(o.out, quality=93, subsampling=0, optimize=True,
        icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes())
    print("готово:", o.out, f"{W}×{H}, {os.path.getsize(o.out)//1024} КБ")


def grid(o):
    im = load(o.src); W, H = im.size; k = min(1, 1500/max(W, H)); v = im.resize((round(W*k), round(H*k)), Image.LANCZOS)
    d = ImageDraw.Draw(v); st = max(50, round(max(W, H)/20/50)*50)
    for x in range(0, W, st): d.line([(x*k, 0), (x*k, H*k)], fill="#ff3b30"); d.text((x*k+2, 2), str(x), fill="#ffe600", stroke_width=2, stroke_fill="black")
    for y in range(st, H, st): d.line([(0, y*k), (W*k, y*k)], fill="#ff3b30"); d.text((2, y*k+2), str(y), fill="#ffe600", stroke_width=2, stroke_fill="black")
    v.save(o.out); print(f"{o.out}: исходник {W}×{H}, числа на сетке — пиксели исходника")


def row(o):
    ims = [load(p) for p in o.photos]; h = 800; ims = [i.resize((round(i.width*h/i.height), h), Image.LANCZOS) for i in ims]
    S = Image.new("RGB", (sum(i.width+10 for i in ims)-10, h), "white"); x = 0
    for i in ims: S.paste(i, (x, 0)); x += i.width+10
    S.save(o.out); print(o.out)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    c = a.add_subparsers(dest="cmd", required=True)
    m = c.add_parser("make"); m.add_argument("out"); m.add_argument("src"); m.add_argument("--preset", choices=PRESETS); m.add_argument("--size", default="1200x1600")
    for n in ("cx", "top", "chin", "head", "gap", "ev", "wb", "calm", "fill", "eyes"): m.add_argument("--"+n, type=float)
    m.add_argument("--wall", type=lambda v: tuple(int(t) for t in v.split(",")))
    g = c.add_parser("grid"); g.add_argument("src"); g.add_argument("out")
    r = c.add_parser("row"); r.add_argument("out"); r.add_argument("photos", nargs="+")
    o = a.parse_args(); {"make": make, "grid": grid, "row": row}[o.cmd](o)


if __name__ == "__main__":
    main()
