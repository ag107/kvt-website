#!/usr/bin/env python3
"""Портрет для сайта из исходника: кадр по голове, свет, баланс — за один проход, без резкости.
Инструкция: memory/photo-editing.md

  python3 scripts/arch/photo_portrait.py kanushin ИСХОДНИК.jpg media/НОВОЕ_ИМЯ.jpg [ширина высота]

Нужны: numpy, opencv-python-headless, Pillow. Настройки людей — в PRESETS.
"""
import io, sys
import cv2, numpy as np
from PIL import Image, ImageCms, ImageOps

L = np.float32([.2126, .7152, .0722])

# base — ширина снимка, по которому сняты точки (точки пересчитываются под ширину исходника: подходит и RAW);
# cx — центр лица по x, top — макушка, chin — подбородок (пиксели ИСХОДНИКА);
# base — ширина исходника, по которой сняты точки: файл другого размера пересчитается сам
# head — доля головы в высоте кадра, gap — отступ над макушкой (доля высоты);
# ev — экспозиция в ступенях, wb — доля поправки баланса (0…1), wall — участок серой стены x0,y0,x1,y1
PRESETS = {
    "kanushin": dict(base=1600, cx=831, top=95, chin=392, head=.338, gap=.060, ev=.62, wb=.35, wall=(300, 100, 600, 300)),
    "ozerov":   dict(base=1600, cx=790, top=193, chin=496, head=.338, gap=.060, ev=.95, wb=.45, wall=(200, 150, 520, 340)),
    # media/IMG_9651.jpg: лицо в тени и красное — ещё calm_red и fill_face
    "gorobets": dict(cx=638*1.99, top=322*1.99, chin=664*1.99, head=.332, gap=.068, ev=.80, wb=.5,
                     wall=(200, 300, 800, 900), calm=.36, fill=True),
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
    a = rolloff(a*(1+((w@L)/w-1)*wb)*2**ev, .38)
    s = np.clip(srgb(a), 0, 1).astype(np.float32)
    h = (chin-top)/head; k = H/h; x0 = cx-h*W/H/2; y0 = top-gap*h
    print(f"вырезка из исходника {h*W/H:.0f}×{h:.0f} px, масштаб ×{k:.2f}" +
          (" — УВЕЛИЧЕНИЕ: новых деталей не будет" + ("; больше ×1,5 — ищи исходник крупнее" if k > 1.5 else "") if k > 1 else " — уменьшение, хорошо"))
    if x0 < 0 or y0 < 0 or x0+h*W/H > s.shape[1] or y0+h > s.shape[0]:
        print("ВНИМАНИЕ: кадр выходит за край исходника, край размажется — уменьши gap или увеличь head")
    if k < 1:
        s = cv2.GaussianBlur(s, (0, 0), .35/k)          # от ряби при уменьшении
    return np.clip(cv2.warpAffine(s, np.float32([[k, 0, -x0*k], [0, k, -y0*k]]), (W, H),
                                  flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1)


def calm_red(s, k):
    """Убавить красноту только на лице."""
    H, W = s.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    b = cv2.cvtColor(s, cv2.COLOR_RGB2LAB); A = b[..., 1]          # не копия: так снят принятый вариант
    f = np.exp(-np.maximum(((xx-W*.5)/(W*.235))**2+((yy-H*.31)/(H*.215))**2-.75, 0)*3)
    w = cv2.GaussianBlur(np.clip((A-9)/8, 0, 1)*f, (0, 0), 3)
    b[..., 1] = A-w*(A-9)*k; b[..., 2] += w*(A-9)*k*.22
    return np.clip(cv2.cvtColor(b, cv2.COLOR_LAB2RGB), 0, 1)


def fill_face(s, fill=.52, eyes=.20, warm=2.6, wbw=.015, shirt=.10):
    """Свет от «отражателя» на лицо: сильнее в тенях, края плавные. Глаза на 23 % высоты, лицо по центру."""
    H, W = s.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = lin(s)*np.float32([1+wbw, 1, 1-wbw*1.3])
    r = np.sqrt(((xx-W*.505)/(W*.215))**2+((yy-H*.265)/(H*.215))**2)
    g = np.exp(-np.maximum(r-.55, 0)**2/.16)[..., None]
    y = (a@L)[..., None]
    a = a*(1+g*fill*(.45+.75*np.clip(1-y/.42, 0, 1)))
    a = a*(1+eyes*sum(np.exp(-(((xx-x)/(W*.045))**2+((yy-H*.232)/(H*.022))**2)) for x in (W*.428, W*.578))[..., None])
    y = (a@L)[..., None]
    a = a*(1+shirt*np.clip((.5-y)/.12, 0, 1)*(1-g)*np.clip((yy-H*.40)/(H*.06), 0, 1)[..., None])
    b = cv2.cvtColor(np.clip(srgb(rolloff(a, .36)), 0, 1).astype(np.float32), cv2.COLOR_RGB2LAB)
    A, B = b[..., 1].copy(), b[..., 2].copy()
    sk = cv2.GaussianBlur(np.clip((A-4)/6, 0, 1)*np.clip((B-2)/5, 0, 1)*g[..., 0], (0, 0), 2)
    b[..., 1] = A-np.maximum(A-15, 0)*.34*sk; b[..., 2] = B+warm*sk
    return np.clip(cv2.cvtColor(b, cv2.COLOR_LAB2RGB), 0, 1)


def main():
    if len(sys.argv) < 4 or sys.argv[1] not in PRESETS:
        sys.exit(__doc__)
    p = dict(PRESETS[sys.argv[1]]); calm = p.pop("calm", 0); fill = p.pop("fill", False)
    W, H = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (920, 1227)
    im = load(sys.argv[2]); q = im.width/p.pop("base", im.width)
    for n in ("cx", "top", "chin"): p[n] *= q
    p["wall"] = tuple(round(v*q) for v in p["wall"])
    s = frame(im, W, H, **p)
    if calm: s = calm_red(s, calm)
    if fill: s = fill_face(s)
    # один раз и без прореживания цвета (4:4:4): иначе мылятся губы, глаза, край рубашки
    Image.fromarray((s*255).round().astype(np.uint8)).save(sys.argv[3], quality=93, subsampling=0)
    print("готово:", sys.argv[3], f"{W}×{H}")


if __name__ == "__main__":
    main()
