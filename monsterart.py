"""Өөрийн зохиосон монстр амьтад (pixel art, хөдөлгөөнт). Pillow л хэрэгтэй.
Дүр бүр 400x400 дээр гөлгөр зурагдаж, 50x50 pixel art болж, x20 NEAREST = 1000x1000.
render(key, frame, frames=6) -> RGBA 1000x1000;  gif(key) -> bytes"""
import functools
import io
import math
from PIL import Image, ImageChops, ImageDraw, ImageFilter

N, LOG, SC = 400, 50, 20


def hx(c):
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


class Scene:
    """Давхарга бүр маск + өнгө. Эзэлхүүнийг гэрэл/сүүдэрээр 3 өнгө болгоно."""
    def __init__(self):
        self.layers = []

    def add(self, color, fn, flat=False):
        m = Image.new("L", (N, N), 0)
        fn(ImageDraw.Draw(m))
        self.layers.append((m, hx(color) if isinstance(color, str) else color, flat))

    def ell(self, color, cx, cy, rx, ry, flat=False):
        self.add(color, lambda d: d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255), flat)

    def poly(self, color, pts, flat=False, it=0):
        for _ in range(it):
            out = []
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                out += [(.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]), (.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1])]
            pts = out
        self.add(color, lambda d: d.polygon(pts, fill=255), flat)

    def line(self, color, pts, w, flat=False):
        def f(d):
            d.line(pts, fill=255, width=w, joint="curve")
            for x, y in (pts[0], pts[-1]):
                d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
        self.add(color, f, flat)

    def eye(self, cx, cy, r, blink=False, color="#201830", glow=None):
        if blink:
            self.line("#201830", [(cx - r, cy), (cx + r, cy + 2)], 5, True)
            return
        self.ell(glow or "#ffffff", cx, cy, r * 1.25, r * 1.4, True)
        self.ell(color, cx + r * .1, cy + r * .1, r * .85, r * 1.05, True)
        self.ell("#ffffff", cx - r * .25, cy - r * .35, r * .32, r * .32, True)

    def mouth(self, cx, cy, w, kind="smile"):
        if kind == "smile":
            self.line("#201830", [(cx - w, cy), (cx - w / 2, cy + 6), (cx + w / 2, cy + 6), (cx + w, cy)], 4, True)
        elif kind == "open":
            self.ell("#7a2438", cx, cy + 4, w * .7, 8, True)
        else:
            self.line("#201830", [(cx - w, cy + 2), (cx + w, cy + 2)], 4, True)

    def compose(self):
        img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        for m, c, flat in self.layers:
            if flat:
                img.paste(Image.new("RGBA", (N, N), c + (255,)), (0, 0), m)
                continue
            hi, sh, dp = mix(c, (255, 255, 255), .32), mix(c, (20, 10, 50), .28), mix(c, (20, 10, 50), .45)
            img.paste(Image.new("RGBA", (N, N), c + (255,)), (0, 0), m)
            shadow = ImageChops.subtract(m, ImageChops.offset(m, -14, -14))
            deep = ImageChops.multiply(ImageChops.subtract(m, ImageChops.offset(m, -28, -28)), shadow)
            light = ImageChops.subtract(m, ImageChops.offset(m, 12, 12))
            img.paste(Image.new("RGBA", (N, N), hi + (255,)), (0, 0), light)
            img.paste(Image.new("RGBA", (N, N), sh + (255,)), (0, 0), shadow)
            img.paste(Image.new("RGBA", (N, N), dp + (255,)), (0, 0), deep)
        return img


def pixelize(big, scale=SC):
    small = big.resize((LOG, LOG), Image.BOX)
    a = small.split()[3].point(lambda v: 255 if v > 110 else 0)
    rgb = Image.new("RGB", small.size, (0, 0, 0)); rgb.paste(small.convert("RGB"), mask=a)
    rgb = rgb.quantize(colors=28, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")
    px = rgb.convert("RGBA"); px.putalpha(a)
    ring = ImageChops.subtract(a.filter(ImageFilter.MaxFilter(3)), a)
    out = Image.new("RGBA", small.size, (26, 18, 36, 255)); out.putalpha(ring)
    out.alpha_composite(px)
    return out if scale == 1 else out.resize((LOG * scale, LOG * scale), Image.NEAREST)


# ---------- хөдөлгөөний параметр ----------
def anim(f, n=6):
    t = f / n * 2 * math.pi
    return dict(bob=round(math.sin(t) * 5), sway=math.sin(t) * 10, blink=f == n - 2, flick=math.sin(t * 2), t=t)


def feet(s, color, cx, y, gap=48):
    for sx in (-1, 1):
        s.ell(color, cx + sx * gap / 2, y, 26, 14)


# ---------- 12 монстр ----------
def sparkrat(s, a):  # Цахилаан — цахилгаан мэрэгч
    b = a["bob"]; blue, belly = "#5b6cf0", "#e6ecff"
    s.line("#4455d8", [(280, 300 + b), (340, 300 + b), (352, 240 + b + a["sway"]), (320, 200 + b)], 22)
    s.ell("#7ffbff", 318, 190 + b, 26 + a["flick"] * 3, 26 + a["flick"] * 3, True)
    s.ell("#ffffff", 318, 190 + b, 12, 12, True)
    s.ell(blue, 200, 262 + b, 82, 78); s.ell(belly, 200, 276 + b, 50, 52)
    feet(s, blue, 200, 338, 78)
    for sx in (-1, 1):
        s.ell("#4455d8", 200 + sx * 74, 98 + b, 32, 32); s.ell("#9aa8ff", 200 + sx * 74, 100 + b, 16, 16)
    s.ell(blue, 200, 168 + b, 88, 74)
    s.poly("#7ffbff", [(200, 96 + b), (190, 124 + b), (204, 122 + b), (196, 150 + b), (218, 114 + b), (204, 114 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 36, 168 + b, 11, a["blink"])
    s.ell("#201830", 200, 184 + b, 7, 5, True); s.mouth(200, 196 + b, 14)


def drakon(s, a):  # Лууд — гал луу
    b = a["bob"]; red, gold = "#b3283a", "#f4c24e"
    for sx in (-1, 1):
        s.poly("#7c1a36", [(200 + sx * 40, 200 + b), (200 + sx * 170, 90 + b - a["sway"]), (200 + sx * 150, 160 + b), (200 + sx * 175, 200 + b),
                          (200 + sx * 120, 215 + b), (200 + sx * 70, 270 + b)])
    s.line(red, [(270, 300 + b), (330, 320 + b), (370, 280 + b), (355, 230 + b - a["sway"])], 34)
    fl = a["flick"] * 10
    for k, dx in enumerate((-30, 0, 30)):
        s.poly("#8a8a9a", [(355 + dx * .6, 232 + b), (355 + dx, 200 + b), (360 + dx * .6, 236 + b)], True)
    s.ell(red, 200, 268 + b, 78, 88); s.ell(gold, 200, 285 + b, 46, 62)
    for i in range(4):
        s.line("#c89a30", [(168, 252 + i * 22 + b), (232, 252 + i * 22 + b)], 3, True)
    feet(s, red, 200, 352, 100)
    s.ell(red, 200, 148 + b, 70, 58); s.ell(red, 200, 178 + b, 40, 28)
    for sx in (-1, 1):
        s.poly(gold, [(200 + sx * 40, 108 + b), (200 + sx * 70, 40 + b), (200 + sx * 84, 54 + b), (200 + sx * 62, 118 + b)])
        s.eye(200 + sx * 34, 140 + b, 10, a["blink"], glow="#fff0a0")
        s.ell("#3a1020", 200 + sx * 14, 178 + b, 5, 4, True)
    s.mouth(200, 196 + b, 24, "smile")
    s.poly("#ff7a1a", [(170, 98 + b), (186, 40 + b - fl), (200, 80 + b), (214, 28 + b - fl), (230, 98 + b)], True)
    s.poly("#ffd24a", [(186, 96 + b), (200, 64 + b - fl * .5), (214, 96 + b)], True)


def bunny(s, a):  # Туулин — од тэмдэгтэй туулай
    b = a["bob"]; c = "#efe6ff"
    s.ell("#ffffff", 322, 296 + b, 28, 28)
    s.ell(c, 200, 270 + b, 82, 76); s.ell("#ffffff", 200, 286 + b, 48, 48)
    feet(s, c, 200, 340, 82)
    for sx in (-1, 1):
        x = 200 + sx * 44 + sx * a["sway"] * .4
        s.ell(c, x, 86 + b, 28, 62); s.ell("#ffb3d1", x, 94 + b, 14, 42)
    s.ell(c, 200, 168 + b, 86, 72)
    s.poly("#ffd24a", [(200, 100 + b), (208, 118 + b), (226, 120 + b), (212, 132 + b), (218, 150 + b), (200, 140 + b), (182, 150 + b), (188, 132 + b), (174, 120 + b), (192, 118 + b)], True)
    for sx in (-1, 1):
        s.ell("#ffb3d1", 200 + sx * 62, 196 + b, 16, 12, True)
        s.eye(200 + sx * 36, 170 + b, 12, a["blink"], color="#5a2a7a")
    s.ell("#ff7a9a", 200, 190 + b, 7, 5, True); s.mouth(200, 198 + b, 12)


def dusal(s, a):  # Дусал — усны амьтан
    b = a["bob"]; blue = "#3fa0ff"
    s.poly(blue, [(200, 40 + b), (270, 160 + b), (300, 250 + b), (260, 330 + b), (140, 330 + b), (100, 250 + b), (130, 160 + b)], it=3)
    s.ell("#bfe6ff", 200, 290 + b, 52, 40)
    for sx in (-1, 1):
        s.poly("#2a7fe0", [(200 + sx * 86, 240 + b), (200 + sx * (140 + a["sway"]), 250 + b), (200 + sx * 92, 290 + b)], it=2)
        s.eye(200 + sx * 40, 214 + b, 14, a["blink"])
    s.mouth(200, 250 + b, 18, "open")
    for i, (x, y) in enumerate(((120, 100), (300, 130), (330, 70))):
        s.ell("#d8f0ff", x, y - (a["t"] * 4 + i * 20) % 30, 10 - i * 2, 10 - i * 2)


def navel(s, a):  # Навч — ургамал
    b = a["bob"]; g = "#62c45a"
    s.ell(g, 200, 262 + b, 88, 84); s.ell("#dff5b0", 200, 280 + b, 52, 52)
    feet(s, "#4aa046", 200, 340, 88)
    for sx in (-1, 1):
        s.poly("#3f9a44", [(200 + sx * 20, 150 + b), (200 + sx * (110 + a["sway"]), 60 + b), (200 + sx * 140, 120 + b), (200 + sx * 60, 190 + b)], it=2)
        s.eye(200 + sx * 34, 232 + b, 12, a["blink"], color="#2a4a2a")
    for k in range(5):
        ang = -math.pi / 2 + (k - 2) * 1.0
        s.ell("#ff8fb0", 200 + math.cos(ang) * 30, 110 + b + math.sin(ang) * 26, 22, 22)
    s.ell("#ffd24a", 200, 110 + b, 16, 16, True); s.mouth(200, 256 + b, 14)


def frostfox(s, a):  # Мөсөн — мөсөн үнэг
    b = a["bob"]; c = "#a8dcff"
    s.poly("#e8f6ff", [(290, 300 + b), (380, 250 + b + a["sway"]), (390, 170 + b), (340, 210 + b), (300, 240 + b)], it=2)
    for x, y in ((372, 160), (398, 210)):
        s.poly("#7fd0ff", [(x, y + b), (x + 14, y + 22 + b), (x, y + 44 + b), (x - 14, y + 22 + b)], True)
    s.ell(c, 200, 272 + b, 74, 70); s.ell("#f0fbff", 200, 286 + b, 42, 46)
    feet(s, c, 200, 340, 72)
    for sx in (-1, 1):
        s.poly(c, [(200 + sx * 30, 118 + b), (200 + sx * 84, 36 + b), (200 + sx * 90, 124 + b)])
        s.poly("#e8f6ff", [(200 + sx * 50, 112 + b), (200 + sx * 80, 62 + b), (200 + sx * 80, 116 + b)])
    s.ell(c, 200, 170 + b, 80, 66); s.ell("#f0fbff", 200, 198 + b, 40, 28)
    for sx in (-1, 1):
        s.eye(200 + sx * 36, 164 + b, 11, a["blink"], color="#244a8a")
    s.ell("#244a8a", 200, 186 + b, 8, 6, True); s.mouth(200, 200 + b, 12)
    s.poly("#7fd0ff", [(200, 96 + b), (210, 118 + b), (200, 140 + b), (190, 118 + b)], True)


def golem(s, a):  # Чулуун — чулуун амьтан
    b = a["bob"]; c = "#8c7b6a"
    for sx in (-1, 1):
        s.ell(c, 200 + sx * 130, 270 + b, 36, 62)
        s.ell("#a08e7c", 200 + sx * 134, 330 + b, 34, 30)
    s.poly(c, [(110, 340), (96, 220 + b), (130, 130 + b), (270, 130 + b), (304, 220 + b), (290, 340)], it=1)
    s.poly("#6aa84f", [(120, 150 + b), (170, 140 + b), (190, 170 + b), (150, 190 + b)], it=2)
    s.poly("#6aa84f", [(240, 300), (290, 280), (292, 330), (250, 336)], it=2)
    s.poly("#7fd8ff", [(190, 130 + b), (200, 50 + b), (212, 128 + b)], True)
    s.poly("#bfeeff", [(180, 130 + b), (160, 78 + b), (190, 126 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 42, 200 + b, 12, a["blink"], color="#3a2a1a")
    s.mouth(200, 250 + b, 20, "flat")


def ghost(s, a):  # Сүнсэн — сүнс
    b = a["bob"]; c = "#8d6bd6"
    pts = [(110, 330 + b), (100, 200 + b), (130, 110 + b), (200, 80 + b), (270, 110 + b), (300, 200 + b), (290, 330 + b)]
    for i in range(5):
        x = 290 - i * 45; pts.append((x - 22, 350 + b + (8 if i % 2 else -8) + a["flick"] * 4))
    s.poly(c, pts, it=2)
    s.ell("#bba6f0", 200, 250 + b, 60, 60)
    for sx in (-1, 1):
        s.eye(200 + sx * 40, 190 + b, 14, a["blink"], color="#ffe060", glow="#2a1a4a")
        s.ell(c, 200 + sx * 112, 260 + b + a["sway"] * .6, 22, 28)
    s.mouth(200, 250 + b, 18, "open")
    s.poly("#7ee0ff", [(200, 40 + b), (222, 80 + b), (200, 96 + b), (178, 80 + b)], True)


def windbird(s, a):  # Салхи — шувуу
    b = a["bob"]; c = "#3cc4b4"
    for sx in (-1, 1):
        s.poly("#2a9a9a", [(200 + sx * 70, 230 + b), (200 + sx * 170, 160 + b - a["sway"] * 1.5), (200 + sx * 150, 250 + b), (200 + sx * 70, 290 + b)], it=2)
    s.ell(c, 200, 262 + b, 78, 84); s.ell("#d8fff4", 200, 280 + b, 46, 56)
    for sx in (-1, 1):
        s.line("#f0a030", [(200 + sx * 20, 340), (200 + sx * 24, 360)], 8, True)
    s.ell(c, 200, 160 + b, 74, 64)
    for k in range(3):
        s.poly("#ffd24a", [(200 + (k - 1) * 20, 100 + b), (200 + (k - 1) * 34 + a["sway"] * .6, 40 + b), (200 + (k - 1) * 20 + 14, 104 + b)], True)
    s.poly("#f0a030", [(176, 176 + b), (224, 176 + b), (200, 214 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 38, 152 + b, 12, a["blink"], color="#16405a")


def shroom(s, a):  # Мөөгөн — мөөг
    b = a["bob"]
    s.poly("#f4e8cc", [(140, 340), (150, 220 + b), (250, 220 + b), (260, 340)], it=2)
    feet(s, "#e8d8b0", 200, 342, 84)
    s.ell("#e0452e", 200, 170 + b, 150, 110)
    for x, y, r in ((130, 140, 24), (210, 100, 20), (270, 150, 26), (190, 168, 14)):
        s.ell("#fff4e0", x, y + b, r, r * .8, True)
    s.poly("#f4e8cc", [(80, 230 + b), (320, 230 + b), (290, 252 + b), (110, 252 + b)], it=1)
    for sx in (-1, 1):
        s.eye(200 + sx * 36, 290 + b, 12, a["blink"], color="#3a2a1a")
        s.ell("#ffb3b3", 200 + sx * 62, 312 + b, 14, 9, True)
    s.mouth(200, 308 + b, 12)


def flutter(s, a):  # Эрвээ — эрвээхэй
    b = a["bob"]; w = 1 + a["flick"] * .18
    for sx in (-1, 1):
        s.ell("#ff9ad0", 200 + sx * 86 * w, 150 + b, 80 * w, 70)
        s.ell("#ffd0ea", 200 + sx * 86 * w, 150 + b, 40 * w, 34, True)
        s.ell("#9ad0ff", 200 + sx * 70 * w, 250 + b, 56 * w, 50)
        s.line("#6a4a9a", [(200 + sx * 20, 118 + b), (200 + sx * (50 + a["sway"]), 40 + b)], 6, True)
        s.ell("#ffd24a", 200 + sx * (50 + a["sway"]), 40 + b, 11, 11, True)
    s.ell("#6a4a9a", 200, 250 + b, 36, 96); s.ell("#a98ad8", 200, 262 + b, 22, 70)
    s.ell("#f4e0c0", 200, 150 + b, 46, 44)
    for sx in (-1, 1):
        s.eye(200 + sx * 20, 148 + b, 9, a["blink"])
    s.mouth(200, 170 + b, 8)


def seasnake(s, a):  # Далайн — далайн могой
    b = a["bob"]; c = "#2fb5a8"
    pts = [(80, 340), (60, 290), (120, 250), (240, 270), (300, 230), (260, 170), (240, 120 + b)]
    s.line(c, [(x + math.sin(a["t"] + i) * 4, y) for i, (x, y) in enumerate(pts)], 64)
    s.line("#bff5ea", [(x + 4, y + 16) for x, y in pts[:6]], 18, True)
    for x, y in ((100, 262), (190, 262), (280, 240)):
        s.poly("#1f8a8a", [(x, y - 24), (x + 18, y - 70 + a["sway"]), (x + 34, y - 24)], True)
    s.ell(c, 232, 100 + b, 64, 52)
    for sx in (-1, 1):
        s.poly("#1f8a8a", [(232 + sx * 54, 80 + b), (232 + sx * (110 + a["sway"]), 60 + b), (232 + sx * 60, 118 + b)], it=1)
    s.eye(214, 92 + b, 11, a["blink"]); s.eye(256, 92 + b, 11, a["blink"])
    s.ell("#1f8a8a", 236, 116 + b, 6, 4, True); s.mouth(236, 126 + b, 14)


def darkcat(s, a):  # Харанхуй муур
    b = a["bob"]; c = "#4c3c78"
    s.line("#3a2c60", [(280, 300 + b), (350, 290 + b), (362, 230 + b + a["sway"]), (330, 190 + b)], 22)
    s.ell("#ffd24a", 328, 186 + b, 16, 16, True)
    s.ell(c, 200, 266 + b, 80, 76); s.ell("#9a8ac8", 200, 282 + b, 46, 48)
    feet(s, c, 200, 340, 76)
    for sx in (-1, 1):
        s.poly(c, [(200 + sx * 30, 120 + b), (200 + sx * 84, 36 + b), (200 + sx * 92, 128 + b)])
        s.poly("#d890d8", [(200 + sx * 50, 114 + b), (200 + sx * 80, 62 + b), (200 + sx * 82, 118 + b)])
    s.ell(c, 200, 170 + b, 88, 70)
    s.poly("#ffd24a", [(214, 100 + b), (230, 120 + b), (214, 142 + b), (222, 120 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 38, 166 + b, 13, a["blink"], color="#201830", glow="#ffe060")
    s.ell("#ff8fb0", 200, 186 + b, 7, 5, True); s.mouth(200, 196 + b, 14)
    s.poly("#ffffff", [(184, 202 + b), (190, 202 + b), (187, 212 + b)], True)


def mole(s, a):  # Шороо — хөрсний амьтан
    b = a["bob"]; c = "#b08050"
    s.ell("#6a4a30", 200, 350, 130, 22)
    s.ell(c, 200, 262 + b, 92, 84); s.ell("#e8c898", 200, 282 + b, 54, 54)
    for sx in (-1, 1):
        s.ell(c, 200 + sx * 98, 290 + b, 30, 40)
        for k in range(3):
            s.poly("#f6ead0", [(200 + sx * (84 + k * 14), 318 + b), (200 + sx * (88 + k * 14), 352 + b + a["flick"] * 3), (200 + sx * (96 + k * 14), 318 + b)], True)
    s.ell(c, 200, 170 + b, 86, 70)
    s.ell("#ff9ab8", 200, 186 + b, 22, 18, True)
    for k in range(8):
        ang = k / 8 * 2 * math.pi
        s.line("#ff9ab8", [(200 + math.cos(ang) * 18, 186 + b + math.sin(ang) * 14), (200 + math.cos(ang) * 30, 186 + b + math.sin(ang) * 24)], 5, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 44, 150 + b, 8, a["blink"])


def psyorb(s, a):  # Зөн — сэтгэлийн бөмбөлөг
    b = a["bob"] - 12; c = "#d86ad8"
    for k in range(3):
        s.line("#a84aa8", [(200 + (k - 1) * 40, 290 + b), (200 + (k - 1) * 50 + a["sway"], 340 + b)], 14)
    s.ell("#8a4ab0", 200, 232 + b, 140, 20, True)
    s.ell(c, 200, 220 + b, 96, 96); s.ell("#f4b8f4", 200, 236 + b, 60, 52)
    for sx in (-1, 1):
        s.ell(c, 200 + sx * 124, 240 + b + a["sway"] * .5, 24, 24)
    s.ell("#ffffff", 200, 206 + b, 52, 44, True)
    s.ell("#4a2a8a", 200, 208 + b, 30, 30, True); s.ell("#9a6aea", 200, 208 + b, 16, 16, True)
    s.ell("#ffffff", 190, 196 + b, 8, 8, True)
    if a["blink"]:
        s.ell(c, 200, 190 + b, 54, 28, True); s.line("#201830", [(150, 206 + b), (250, 206 + b)], 5, True)
    s.mouth(200, 266 + b, 14)
    s.poly("#ffd24a", [(200, 100 + b), (210, 122 + b), (200, 134 + b), (190, 122 + b)], True)


MONSTERS = {"sparkrat": sparkrat, "drakon": drakon, "bunny": bunny, "dusal": dusal, "navel": navel, "frostfox": frostfox,
            "golem": golem, "ghost": ghost, "windbird": windbird, "shroom": shroom, "flutter": flutter, "seasnake": seasnake,
            "darkcat": darkcat, "mole": mole, "psyorb": psyorb}
NAMES = {"sparkrat": "Цахилаан", "drakon": "Лууд", "bunny": "Туулин", "dusal": "Дусал", "navel": "Навч", "frostfox": "Мөсөн",
         "golem": "Чулуун", "ghost": "Сүнсэн", "windbird": "Салхи", "shroom": "Мөөгөн", "flutter": "Эрвээ", "seasnake": "Далайн", "darkcat": "Шөнө", "mole": "Шороо", "psyorb": "Зөн"}


EVO = {}          # форм key -> зурах функц (evo_a..evo_f модулиудаас: бамбаруш, дунд шат, шинэ язгуурууд)
_EVO_LOADED = False
STAGE_SCALE = (0.66, 0.84, 1.0)
FINAL_SCALE = 0.9      # 2-3 шаттай язгуурын эцсийн хэлбэр (аура + титэмтэй)
ELEM_COL = {"fire": "#ff8a2a", "water": "#46b0ff", "grass": "#6bd36b", "electric": "#ffe14a", "ice": "#9fe4ff", "rock": "#b59a7a",
            "ghost": "#a88cf0", "wind": "#6af0d8", "poison": "#d070e0", "bug": "#b8e050", "dark": "#7a6ab0", "ground": "#d0a060",
            "psychic": "#ff7ae0", "fairy": "#ffb0d8", "alien": "#7dffb0", "galaxy": "#b890ff"}
FORMS = {}  # форм key -> (суурь дүр, хүчний шат 0..2, төрөл, шатны тоо)


def _sparkle(d, x, y, r, c):
    d.polygon([(x, y - r), (x + r * .3, y - r * .3), (x + r, y), (x + r * .3, y + r * .3), (x, y + r), (x - r * .3, y + r * .3),
               (x - r, y), (x - r * .3, y - r * .3)], fill=c)


def _crest(img, stage, col, ref=None):
    """Толгойн орой дээр хөгжлийн тэмдэг: 2-р шат — эрдэнийн чулуу, 3-р шат — алтан титэм."""
    a = ref if ref is not None else img.getchannel("A")
    bb = a.getbbox()
    if not bb:
        return img
    top = bb[1]
    xs = [x for x in range(N) if a.getpixel((x, min(N - 1, top + 5))) > 100]
    cx = (min(xs) + max(xs)) // 2 if xs else (bb[0] + bb[2]) // 2
    ov = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    gem = col + (255,)
    if stage == 1:
        d.polygon([(cx, top - 24), (cx + 12, top - 8), (cx, top + 6), (cx - 12, top - 8)], fill=gem)
    else:
        gold = (246, 196, 62, 255)
        d.polygon([(cx - 34, top + 8), (cx - 34, top - 26), (cx - 17, top - 8), (cx, top - 34), (cx + 17, top - 8), (cx + 34, top - 26), (cx + 34, top + 8)], fill=gold)
        d.polygon([(cx, top - 22), (cx + 9, top - 8), (cx, top + 2), (cx - 9, top - 8)], fill=gem)
    return Image.alpha_composite(img, ov)


def load_evo():
    """evo_a..evo_f модулиудаас бамбаруш, дунд шат, шинэ язгуурын өөрийн дүрсийг нэг удаа ачаална."""
    global _EVO_LOADED
    if _EVO_LOADED:
        return
    _EVO_LOADED = True
    import importlib
    for name in ("evo_a", "evo_b", "evo_c", "evo_d", "evo_e", "evo_f", "evo_g", "evo_h"):
        try:
            EVO.update(importlib.import_module(name).DRAW)
        except ImportError:
            pass
        except Exception as e:      # нэг модуль эвдэрсэн ч бусад нь ажиллана
            import logging
            logging.getLogger(__name__).warning("%s ачаалахад алдаа: %r", name, e)


def render_small(key, frame=0, frames=6):
    """50x50 pixel art (томруулаагүй). key нь суурь дүр эсвэл хөгжлийн форм (FORMS) байж болно.
    Бамбаруш, дунд шат, шинэ язгуур өөрийн дүртэй (EVO); хөгжлийн эцсийн шат нь аура, од, алтан титэмтэй."""
    load_evo()
    base, stage, elem, n = FORMS.get(key, (key, 2, None, 3))
    s = Scene()
    a = anim(frame % frames, frames)
    own = EVO.get(key)
    (own or MONSTERS.get(base) or EVO[base])(s, a)
    big = s.compose()
    sc = STAGE_SCALE[stage] if n > 1 else 1.0
    if sc < 1:
        w = int(N * sc)
        small = big.resize((w, w), Image.LANCZOS)
        big = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        big.alpha_composite(small, (int(200 - 200 * sc), int(355 - 355 * sc)))
    if elem and stage == 2 and n >= 2:          # эцсийн хөгжлийн шат: аура, од, алтан титэм
        w = int(N * FINAL_SCALE)                 # титэм багтахаар бага зэрэг жижигрүүлнэ
        small = big.resize((w, w), Image.LANCZOS)
        big = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        big.alpha_composite(small, (int(200 - 200 * FINAL_SCALE), int(355 - 355 * FINAL_SCALE)))
        col = hx(ELEM_COL[elem])
        body_alpha = big.getchannel("A")         # титмийн байрлалыг зөвхөн амьтны дүрээс тооцно (аураас биш)
        ov = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        glow = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([10, 40, 390, 380], fill=col + (70,))
        ImageDraw.Draw(glow).ellipse([50, 80, 350, 360], fill=col + (60,))
        big = Image.alpha_composite(glow, big)
        wob = a["flick"] * 4
        for i, (x, y) in enumerate(((70, 80), (330, 100), (60, 250), (340, 280))):
            _sparkle(d, x, y + wob * (1 if i % 2 else -1), 16, col + (255,))
        big = Image.alpha_composite(big, ov)
        big = _crest(big, 2, col, body_alpha)
    return pixelize(big, scale=1)


def register_forms(forms):
    """forms: {form_key: (base, stage_eff, element, nstages)}"""
    FORMS.update(forms)


def render(key, frame=0, frames=6):
    return render_small(key, frame, frames).resize((LOG * SC, LOG * SC), Image.NEAREST)


def gif(key, frames=6, ms=130, bg=(36, 40, 68)):
    return _gif_cached(key, frames, ms, bg)


@functools.lru_cache(maxsize=64)
def _gif_cached(key, frames, ms, bg):
    ims = []
    for f in range(frames):
        im = Image.new("RGBA", (LOG * SC, LOG * SC), bg + (255,))
        im.alpha_composite(render(key, f, frames))
        ims.append(im.convert("RGB"))
    pal = ims[0].quantize(colors=64, method=Image.MEDIANCUT, dither=Image.NONE)
    fr = [i.quantize(palette=pal, dither=Image.NONE) for i in ims]
    buf = io.BytesIO()
    fr[0].save(buf, "GIF", save_all=True, append_images=fr[1:], duration=ms, loop=0, disposal=1)
    return buf.getvalue()


try:  # хөгжлийн формуудыг бүртгэнэ
    import petdata
    register_forms({k: (f["base"], f["stage_eff"], f["element"], f["n"]) for k, f in petdata.FORMS.items()})
except ImportError:  # дангаар ажиллуулахад
    pass

if __name__ == "__main__":
    sheet = Image.new("RGB", (1000, 750), (36, 40, 68))
    for i, k in enumerate(MONSTERS):
        im = render(k, 0).resize((250, 250), Image.NEAREST)
        sheet.paste(im, ((i % 4) * 250, (i // 4) * 250), im)
    sheet.save("monsters_sheet.png")
    for k in ("sparkrat", "drakon", "bunny"):
        open(f"{k}.gif", "wb").write(gif(k))
    print("ok")
