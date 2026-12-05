"""Бамбаруш (1-р шат) ба дунд шат (2-р шат): spark, flame, fairy, water, leaf шугамууд."""
import math

from monsterart import Scene, feet, hx, mix


# ---------- spark: Цахил -> Цахилаан -> (sparkrat) ----------
def tsahil(s, a):  # Цахил — цахилгаан сэвсгэр бөмбөлөг
    b = a["bob"]; blue, dark, belly = "#6d7cf5", "#4455d8", "#e6ecff"
    pts = []
    for i in range(28):
        ang = i / 28 * 2 * math.pi
        r = 1.0 if i % 2 == 0 else .86
        pts.append((200 + math.cos(ang) * 120 * r, 246 + b + math.sin(ang) * 100 * r))
    s.poly(blue, pts)
    s.ell(belly, 200, 282 + b, 58, 46)
    for sx in (-1, 1):
        s.ell(dark, 200 + sx * 44, 346, 28, 12)
    # төвгөр оройн чимэг: жижиг цахилгаан
    sw = a["sway"] * .8
    s.poly("#7ffbff", [(200, 150 + b), (186, 118 + b), (204, 118 + b), (196, 82 + b), (226 + sw * .3, 126 + b), (210, 128 + b), (216, 150 + b)], True)
    for sx, y in ((-1, 196), (1, 214)):
        s.ell("#7ffbff", 200 + sx * (140 + a["flick"] * 5), y + b, 7, 7, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 42, 240 + b, 17, a["blink"])
        s.ell("#ff9ab8", 200 + sx * 78, 270 + b, 15, 10, True)
    s.ell("#201830", 200, 262 + b, 6, 4, True); s.mouth(200, 272 + b, 10)


def tsahilaan(s, a):  # Цахилаан — өсөж буй цахилгаан мэрэгч
    b = a["bob"]; blue, dark, belly = "#5b6cf0", "#4455d8", "#e6ecff"
    s.line(dark, [(250, 312 + b), (310, 306 + b), (292, 266 + b), (336, 250 + b + a["sway"] * .6), (322, 206 + b + a["sway"])], 22)
    s.ell("#7ffbff", 324, 192 + b + a["sway"], 15 + a["flick"] * 2, 15 + a["flick"] * 2, True)
    s.ell(blue, 200, 282 + b, 70, 66); s.ell(belly, 200, 294 + b, 42, 44)
    feet(s, blue, 200, 342, 64)
    for sx in (-1, 1):
        s.ell(dark, 200 + sx * 78, 280 + b, 16, 28)
        x = 200 + sx * 56
        s.poly(dark, [(x - 26, 128 + b), (x + sx * (30 + a["sway"] * .4), 44 + b), (x + 24, 134 + b)], it=1)
        s.poly("#9aa8ff", [(x - 10, 122 + b), (x + sx * (22 + a["sway"] * .3), 66 + b), (x + 10, 124 + b)], it=1)
    s.ell(blue, 200, 180 + b, 80, 64)
    s.poly("#7ffbff", [(200, 112 + b), (190, 132 + b), (204, 130 + b), (198, 150 + b), (216, 124 + b), (204, 124 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 32, 182 + b, 12, a["blink"])
        s.ell("#ff9ab8", 200 + sx * 58, 206 + b, 11, 8, True)
    s.ell("#201830", 200, 198 + b, 6, 4, True); s.mouth(200, 208 + b, 11)


# ---------- flame: Дөл -> Дөлгөр -> (drakon) ----------
def dul(s, a):  # Дөл — амьд гал
    b = a["bob"]; fl = a["flick"] * 9; red = "#d43a34"
    tip = a["sway"] * .8
    s.poly(red, [(200 + tip, 56 + b), (236, 130 + b), (290, 200 + b), (306, 268 + b), (276, 330 + b), (200, 350 + b),
                 (124, 330 + b), (94, 268 + b), (110, 200 + b), (164, 130 + b)], it=2)
    for sx in (-1, 1):
        s.poly("#ff7a1a", [(200 + sx * 92, 214 + b), (200 + sx * (128 + fl * .5), 142 + b), (200 + sx * 114, 236 + b)], True, it=1)
    s.poly("#ff9a2a", [(200 + tip * .8, 96 + b), (230, 150 + b), (252, 214 + b), (200, 230 + b), (148, 214 + b), (170, 150 + b)], True, it=2)
    s.ell("#ffd24a", 200, 290 + b, 62, 48)
    for sx in (-1, 1):
        s.ell("#a82030", 200 + sx * 46, 348, 28, 11)
        s.eye(200 + sx * 40, 252 + b, 17, a["blink"], color="#3a1020", glow="#fff0a0")
    s.ell("#3a1020", 200, 278 + b, 6, 4, True); s.mouth(200, 292 + b, 12)


def dulgur(s, a):  # Дөлгөр — залуу луу
    b = a["bob"]; red, gold = "#b3283a", "#f4c24e"
    fl = a["flick"] * 8
    s.line(red, [(150, 312 + b), (84, 326 + b), (52, 284 + b), (70, 238 + b - a["sway"])], 32)
    s.poly("#ff7a1a", [(50, 244 + b - a["sway"]), (66, 196 + b - fl - a["sway"]), (86, 244 + b - a["sway"])], True, it=1)
    s.poly("#ffd24a", [(60, 242 + b - a["sway"]), (68, 218 + b - fl - a["sway"]), (78, 242 + b - a["sway"])], True)
    for sx in (-1, 1):
        s.poly("#7c1a36", [(200 + sx * 40, 236 + b), (200 + sx * (126 + a["sway"] * .5), 168 + b), (200 + sx * 108, 262 + b)], it=1)
    s.ell(red, 200, 280 + b, 72, 66); s.ell(gold, 200, 296 + b, 42, 46)
    for i in range(3):
        s.line("#c89a30", [(172, 282 + i * 20 + b), (228, 282 + i * 20 + b)], 3, True)
    feet(s, red, 200, 344, 84)
    for sx in (-1, 1):
        s.ell(red, 200 + sx * 74, 286 + b, 16, 26)
    s.ell(red, 200, 170 + b, 76, 60); s.ell("#d8545a", 200, 196 + b, 42, 28)
    for sx in (-1, 1):
        s.poly(gold, [(200 + sx * 34, 120 + b), (200 + sx * 56, 56 + b), (200 + sx * 66, 74 + b), (200 + sx * 52, 128 + b)])
        s.eye(200 + sx * 34, 166 + b, 11, a["blink"], glow="#fff0a0")
        s.ell("#3a1020", 200 + sx * 13, 194 + b, 4, 4, True)
    s.mouth(200, 210 + b, 20)
    s.poly("#ff7a1a", [(184, 118 + b), (192, 84 + b - fl), (200, 108 + b), (208, 78 + b - fl), (216, 118 + b)], True)


# ---------- fairy: Бөмбөг -> Туулин -> (bunny) ----------
def bumbug(s, a):  # Бөмбөг — сэвсгэр бөмбөлөг
    b = a["bob"]; c = "#efe6ff"
    pts = []
    for i in range(36):
        ang = i / 36 * 2 * math.pi
        r = 1 + .035 * math.cos(ang * 9)
        pts.append((200 + math.cos(ang) * 122 * r, 248 + b + math.sin(ang) * 104 * r))
    s.poly(c, pts, it=1)
    s.ell("#ffffff", 200, 290 + b, 62, 44)
    for sx in (-1, 1):
        s.ell(c, 200 + sx * 44, 346, 30, 12)
        x = 200 + sx * (64 + a["sway"] * .3)
        s.ell(c, x, 138 + b, 24, 32); s.ell("#ffb3d1", x, 144 + b, 11, 18)
    s.poly("#ffd24a", [(200, 158 + b), (206, 172 + b), (220, 174 + b), (209, 183 + b), (213, 197 + b), (200, 189 + b), (187, 197 + b),
                       (191, 183 + b), (180, 174 + b), (194, 172 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 44, 244 + b, 17, a["blink"], color="#5a2a7a")
        s.ell("#ffb3d1", 200 + sx * 82, 272 + b, 16, 11, True)
    s.ell("#ff7a9a", 200, 264 + b, 7, 5, True); s.mouth(200, 274 + b, 11)


def tuulin(s, a):  # Туулин — залуу туулай
    b = a["bob"]; c = "#efe6ff"
    s.ell("#ffffff", 280, 322 + b, 24, 24)
    s.ell(c, 200, 284 + b, 68, 62); s.ell("#ffffff", 200, 298 + b, 40, 40)
    feet(s, c, 200, 342, 70)
    for sx in (-1, 1):
        s.ell(c, 200 + sx * 70, 286 + b, 15, 26)
    for sx in (-1, 1):
        sw = a["sway"] * .5
        pts = [(200 + sx * 40, 134 + b), (200 + sx * 56, 84 + b), (200 + sx * (84 + sw), 66 + b)]
        s.line(c, pts, 44)
        s.line("#ffb3d1", [(200 + sx * 42, 130 + b), (200 + sx * 56, 90 + b), (200 + sx * (80 + sw), 74 + b)], 18, True)
    s.ell(c, 200, 182 + b, 80, 66)
    s.poly("#ffe9a0", [(200, 128 + b), (206, 142 + b), (220, 143 + b), (209, 152 + b), (213, 166 + b), (200, 158 + b), (187, 166 + b),
                       (191, 152 + b), (180, 143 + b), (194, 142 + b)], True)
    for sx in (-1, 1):
        s.ell("#ffb3d1", 200 + sx * 56, 208 + b, 13, 10, True)
        s.eye(200 + sx * 32, 186 + b, 12, a["blink"], color="#5a2a7a")
    s.ell("#ff7a9a", 200, 202 + b, 6, 5, True); s.mouth(200, 210 + b, 11)


# ---------- water: Дусал -> Нуурай -> (dusal) ----------
def dusal_baby(s, a):  # Дусал — жижиг ус/бөмбөлөг
    b = a["bob"]; blue = "#5ab4ff"
    tip = a["sway"] * .6
    s.ell(blue, 200, 258 + b, 120, 96)
    s.poly(blue, [(200 + tip, 78 + b), (236, 168 + b), (164, 168 + b)], it=2)
    s.ell("#bfe6ff", 200, 296 + b, 66, 42)
    s.ell("#ffffff", 128, 214 + b, 14, 22, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 44, 246 + b, 18, a["blink"])
    s.mouth(200, 276 + b, 14, "open")
    for i, (x, y, r) in enumerate(((330, 120, 22), (66, 150, 14))):
        yy = y - (a["t"] * 4 + i * 20) % 24
        s.add("#d8f0ff", lambda d, x=x, yy=yy, r=r: d.ellipse([x - r, yy - r, x + r, yy + r], outline=255, width=6), True)


def nuurai(s, a):  # Нуурай — гөлөг тамга / соногчин
    b = a["bob"]; blue, dk = "#3fa0ff", "#2a7fe0"
    sw = a["sway"]
    s.poly(dk, [(270, 300 + b), (318, 296 + b + sw * .3), (372, 232 + b + sw), (350, 290 + b + sw * .4), (380, 330 + b + sw * .3), (326, 336 + b),
                (268, 332 + b)], it=2)
    s.ell(blue, 210, 288 + b, 110, 62)
    s.ell("#bfe6ff", 196, 312 + b, 74, 30)
    s.poly(blue, [(160, 100 + b), (214, 180 + b), (230, 250 + b), (92, 250 + b), (106, 180 + b)], it=3)
    s.ell(blue, 156, 208 + b, 74, 66)
    s.ell("#bfe6ff", 148, 232 + b, 38, 24, True)
    s.ell(dk, 120, 332 + b, 36, 14); s.ell(dk, 192, 342 + b, 30, 12)
    s.poly(dk, [(240, 240 + b), (262, 292 + b + sw * .3), (230, 290 + b)], it=1)
    for x, y in ((112, 202), (172, 198)):
        s.eye(x, y + b, 14, a["blink"])
    s.ell("#1c4a8a", 140, 228 + b, 7, 5, True); s.mouth(142, 240 + b, 12, "open")
    for i, (x, y) in enumerate(((84, 130), (330, 160))):
        s.ell("#d8f0ff", x, y - (a["t"] * 4 + i * 20) % 22, 11 - i * 3, 11 - i * 3)


# ---------- leaf: Нахиа -> Навч -> (navel) ----------
def nahia(s, a):  # Нахиа — нахиа ургамал
    b = a["bob"]; g = "#62c45a"
    sw = a["sway"]
    s.line("#3f9a44", [(200, 214 + b), (200, 140 + b), (204 + sw * .3, 112 + b)], 16)
    for sx in (-1, 1):
        s.poly("#3f9a44", [(204 + sw * .3, 118 + b), (204 + sx * (74 + sw * .8) , 56 + b), (204 + sx * 138, 90 + b + sx * sw * .5), (204 + sx * 84, 142 + b)], it=2)
        s.poly("#7fd870", [(204 + sx * 20, 112 + b), (204 + sx * (74 + sw * .5), 82 + b), (204 + sx * 96, 100 + b)], True, it=1)
    s.ell(g, 200, 278 + b, 106, 82); s.ell("#dff5b0", 200, 296 + b, 62, 48)
    for sx in (-1, 1):
        s.ell("#4aa046", 200 + sx * 54, 348, 30, 12)
        s.eye(200 + sx * 40, 262 + b, 17, a["blink"], color="#2a4a2a")
        s.ell("#ff9ab8", 200 + sx * 74, 290 + b, 14, 9, True)
    s.mouth(200, 284 + b, 12)


def navch(s, a):  # Навч — мэлхий шиг ногоон амьтан
    b = a["bob"]; g = "#62c45a"; dk = "#3f9a44"
    for sx in (-1, 1):
        s.poly(dk, [(200 + sx * 70, 192 + b), (200 + sx * (96 + a["sway"] * .5), 96 + b), (200 + sx * 142, 106 + b), (200 + sx * 124, 176 + b)], it=2)
    s.ell(g, 200, 276 + b, 114, 70); s.ell("#dff5b0", 200, 296 + b, 70, 40)
    for sx in (-1, 1):
        s.ell("#4aa046", 200 + sx * 98, 330 + b, 38, 22)
        s.ell("#4aa046", 200 + sx * 60, 346, 34, 12)
    s.ell(g, 200, 200 + b, 96, 58)
    for sx in (-1, 1):
        s.ell(g, 200 + sx * 56, 160 + b, 38, 38)
        s.eye(200 + sx * 56, 160 + b, 14, a["blink"], color="#2a4a2a")
        s.ell("#ff9ab8", 200 + sx * 70, 226 + b, 14, 9, True)
    s.mouth(200, 222 + b, 36)
    s.poly("#ff8fb0", [(200, 74 + b), (222, 112 + b), (200, 150 + b), (178, 112 + b)], it=1)
    s.poly("#4aa046", [(200, 160 + b), (176, 124 + b), (200, 140 + b), (224, 124 + b)], True)


DRAW = {"tsahil": tsahil, "tsahilaan": tsahilaan, "dul": dul, "dulgur": dulgur, "bumbug": bumbug, "tuulin": tuulin,
        "dusal": dusal_baby, "nuurai": nuurai, "nahia": nahia, "navch": navch}
