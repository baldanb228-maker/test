"""Монстрын ертөнцийн газрын зураг (pixel art, 1000x500). 10 бүс: Lv 1 -> 99, имя шигүү замаар холбогдсон.
Фонтгүй: бүсийн дугаар, түвшний хязгаарыг pix.GLYPHS-аар зурна (нэрийг embed дээр бичнэ)."""
import functools
import io
import math
import random

from PIL import Image

import petdata
from pix import Canvas, shade

W, H = 200, 100
SC = 5

# бүсийн төв (логик pixel): хойноос урагш нь замаар Lv ахина (доод мөр зүүнээс баруун, дээд мөр баруунаас зүүн)
NODES = [(22, 76), (55, 82), (88, 72), (122, 80), (160, 72), (172, 38), (138, 30), (104, 40), (68, 28), (32, 32)]

PAL = {
    "meadow": ((92, 170, 80), (70, 140, 64), (120, 196, 96)),
    "lake": ((70, 140, 190), (48, 110, 168), (110, 180, 220)),
    "cliff": ((150, 144, 140), (112, 106, 106), (186, 180, 172)),
    "snow": ((226, 236, 246), (190, 206, 226), (250, 252, 255)),
    "forest": ((40, 96, 66), (28, 70, 50), (60, 120, 80)),
    "desert": ((222, 190, 110), (196, 160, 84), (240, 214, 140)),
    "volcano": ((110, 50, 40), (70, 30, 30), (230, 90, 40)),
    "abyss": ((30, 70, 130), (20, 46, 100), (60, 110, 170)),
    "grave": ((88, 70, 120), (60, 48, 90), (122, 100, 156)),
    "peak": ((176, 150, 230), (130, 100, 200), (255, 226, 130)),
}
SEA = ((36, 70, 120), (30, 60, 108), (60, 100, 150))


def _noise(seed):
    r = random.Random(seed)
    g = [[r.random() for _ in range(26)] for _ in range(14)]

    def f(x, y):
        fx, fy = x / 8, y / 8
        x0, y0 = int(fx), int(fy)
        tx, ty = fx - x0, fy - y0
        a = g[y0 % 14][x0 % 26]; b = g[y0 % 14][(x0 + 1) % 26]
        c = g[(y0 + 1) % 14][x0 % 26]; d = g[(y0 + 1) % 14][(x0 + 1) % 26]
        return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty
    return f


def _zone_of(x, y, nz):
    """Хамгийн ойр бүс + зайны хэмжээ."""
    wx = x + (nz(x, y) - 0.5) * 16
    wy = y + (nz(y + 40, x + 17) - 0.5) * 16
    best, bd = 0, 1e9
    for i, (nx, ny) in enumerate(NODES):
        d = math.hypot(wx - nx, (wy - ny) * 1.1)
        if d < bd:
            best, bd = i, d
    return best, bd


def _tree(cv, x, y, light, dark):
    cv.rect(x, y - 1, 1, 2, (90, 60, 40))
    cv.poly([(x - 3, y - 1), (x + 3, y - 1), (x, y - 8)], dark)
    cv.poly([(x - 2, y - 4), (x + 2, y - 4), (x, y - 9)], light)


def _deco(cv, kind, x, y, r):
    pal = PAL[kind]
    if kind == "meadow":
        if r.random() < .5:
            _tree(cv, x, y, (110, 190, 90), (50, 120, 60))
        else:
            cv.px(x, y, (255, 240, 120)); cv.px(x + 1, y, (255, 150, 170))
    elif kind == "lake":
        cv.rect(x - 2, y, 5, 1, (200, 230, 250)); cv.px(x - 3, y + 1, (200, 230, 250)); cv.px(x + 3, y + 1, (200, 230, 250))
    elif kind == "cliff":
        cv.poly([(x - 4, y), (x - 2, y - 6), (x + 1, y - 8), (x + 4, y), ], (118, 112, 112))
        cv.poly([(x - 2, y), (x - 1, y - 5), (x + 1, y - 7), (x + 1, y)], (180, 174, 168))
    elif kind == "snow":
        cv.poly([(x - 3, y), (x + 3, y), (x, y - 9)], (110, 150, 170))
        cv.poly([(x - 2, y - 3), (x + 2, y - 3), (x, y - 9)], (250, 252, 255))
    elif kind == "forest":
        _tree(cv, x, y, (60, 140, 90), (26, 80, 56))
    elif kind == "desert":
        if r.random() < .6:
            cv.rect(x, y - 6, 2, 7, (70, 140, 70)); cv.rect(x - 2, y - 4, 2, 1, (70, 140, 70)); cv.rect(x - 2, y - 5, 1, 2, (70, 140, 70))
            cv.rect(x + 2, y - 3, 2, 1, (70, 140, 70)); cv.rect(x + 3, y - 4, 1, 2, (70, 140, 70))
        else:
            cv.poly([(x - 5, y), (x, y - 4), (x + 5, y)], (240, 214, 140))
    elif kind == "volcano":
        cv.poly([(x - 5, y), (x - 1, y - 8), (x + 1, y - 8), (x + 5, y)], (60, 40, 40))
        cv.rect(x - 1, y - 9, 3, 1, (255, 130, 40)); cv.px(x, y - 10, (255, 220, 90))
        cv.px(x, y - 4, (255, 120, 40)); cv.px(x + 1, y - 2, (255, 120, 40))
    elif kind == "abyss":
        cv.rect(x - 3, y, 7, 1, (100, 160, 220)); cv.rect(x - 1, y + 1, 3, 1, (100, 160, 220))
    elif kind == "grave":
        cv.rect(x - 2, y - 5, 5, 6, (156, 150, 168)); cv.rect(x - 1, y - 6, 3, 1, (156, 150, 168)); cv.px(x, y - 4, (80, 70, 96))
    elif kind == "peak":
        cv.poly([(x - 6, y), (x, y - 12), (x + 6, y)], (120, 94, 190))
        cv.poly([(x - 2, y - 7), (x, y - 12), (x + 2, y - 7)], (255, 240, 200))
        cv.px(x + 7, y - 9, (255, 255, 160))


@functools.lru_cache(maxsize=1)
def world_map() -> bytes:
    nz = _noise(5)
    cv = Canvas(W, H, SEA[0])
    kinds = [m[0] for m in petdata.MAPS]
    for y in range(H):
        for x in range(W):
            z, d = _zone_of(x, y, nz)
            if d > 25.5 + (nz(x * 1.7, y * 1.7) - 0.5) * 12:        # далай
                n = nz(x * 2, y * 2)
                cv.px(x, y, SEA[2] if n > 0.78 else SEA[1] if n > 0.4 else SEA[0])
                continue
            k = kinds[z]
            base, dark, light = PAL[k]
            n = nz(x * 2.2 + 11, y * 2.2)
            cv.px(x, y, light if n > 0.8 else dark if n < 0.22 else base)
            if d > 23:                                                # эргийн зурвас
                cv.px(x, y, (236, 226, 170))
    # бүсийн хил дээр бараан зураас
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            z, d = _zone_of(x, y, nz)
            if d > 25:
                continue
            for ox, oy in ((1, 0), (0, 1)):
                z2, d2 = _zone_of(x + ox, y + oy, nz)
                if z2 != z and d2 < 25:
                    cv.px(x, y, shade(PAL[kinds[z]][1], 0.55))
    # чимэглэл
    r = random.Random(7)
    for _ in range(900):
        x, y = r.randrange(6, W - 6), r.randrange(12, H - 4)
        z, d = _zone_of(x, y, nz)
        if d > 22 or math.hypot(x - NODES[z][0], y - NODES[z][1]) < 9:
            continue
        _deco(cv, kinds[z], x, y, r)
    # зам
    pts = []
    for i in range(len(NODES) - 1):
        (x0, y0), (x1, y1) = NODES[i], NODES[i + 1]
        for t in range(0, 26):
            f = t / 25
            pts.append((int(x0 + (x1 - x0) * f + math.sin(f * math.pi * 2 + i) * 2), int(y0 + (y1 - y0) * f + math.sin(f * math.pi) * (-6 if i % 2 else 6))))
    for i, (x, y) in enumerate(pts):
        if i % 3 != 2:
            cv.rect(x, y, 2, 2, (250, 236, 180))
            cv.px(x, y + 2, (120, 90, 60))
    # бүсийн тэмдэг: дугаар + Lv
    for i, (nx, ny) in enumerate(NODES):
        m = petdata.MAPS[i]
        dark = shade(PAL[m[0]][1], 0.4)
        cv.ell(nx - 6, ny - 6, 13, 13, (20, 16, 34))
        cv.ell(nx - 5, ny - 5, 11, 11, PAL[m[0]][2] if m[0] != "snow" else (120, 160, 210), None)
        lab = str(i + 1)
        cv.ctext(nx, ny - 2, lab, (255, 255, 255), 1, dark)
        txt = f"LV {m[3]}-{m[4]}"
        tw = cv.text_w(txt, 1)
        px0 = nx - tw // 2 - 2
        py0 = ny + 9
        cv.box(px0, py0, tw + 4, 9, (20, 16, 34), (250, 236, 180))
        cv.text(px0 + 2, py0 + 2, txt, (255, 255, 255), 1)
    cv.box(3, 3, 74, 11, (20, 16, 34), (250, 236, 180))
    cv.text(6, 6, "DOMOG WORLD", (255, 226, 130), 1)
    return cv.png(SC)


def png() -> bytes:
    return world_map()


if __name__ == "__main__":
    import sys
    open(sys.argv[1] if len(sys.argv) > 1 else "world_map.png", "wb").write(world_map())
