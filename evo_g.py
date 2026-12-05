"""VIP alien (зөвхөн админ өгнө): Vexar, Quasarix, Nullion, Solarix, Cryptor, Phantasmo, Biotron, Pulsarion, Riftwalker, Overmind.
Бүгд ганц шатт, том, алт/гэрэлт өнгөтэй."""
import math

from monsterart import Scene, feet, hx, mix

GOLD, GOLD2 = "#ffd24a", "#c8901e"


def _star(s, x, y, r, col, flat=True):
    s.poly(col, [(x, y - r), (x + r * .3, y - r * .3), (x + r, y), (x + r * .3, y + r * .3), (x, y + r), (x - r * .3, y + r * .3),
                 (x - r, y), (x - r * .3, y - r * .3)], flat)


def _ring(s, color, cx, cy, rx, ry, w, flat=True, a0=0.0, a1=2 * math.pi, n=28):
    pts = [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx, cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]
    s.line(color, pts, w, flat)


# ---------- Vexar: Эзэн хаан ----------
def vexar(s, a):
    b = a["bob"]; w = a["sway"]; rob, skin = "#6a2ab8", "#7dffb0"
    s.ell("#241a58", 200, 352, 122, 12, True)
    s.poly("#4a1a88", [(112, 156 + b), (58, 348), (342, 348), (288, 156 + b)], it=1)           # нөмрөг
    s.poly(rob, [(142, 176 + b), (112, 348), (288, 348), (258, 176 + b)], it=1)                 # дээл
    s.line(GOLD, [(200, 196 + b), (200, 344)], 9, True)
    s.line(GOLD, [(120, 330), (280, 330)], 9, True)
    for sx in (-1, 1):
        s.ell(GOLD, 200 + sx * 74, 184 + b, 28, 20)                                               # мөр
        s.ell(skin, 200 + sx * 98, 258 + b, 14, 14)                                               # гар
    s.ell(skin, 200, 124 + b, 60, 56)
    for sx in (-1, 1):
        s.poly("#0a0816", [(200 + sx * 12, 118 + b), (200 + sx * 54, 100 + b), (200 + sx * 46, 144 + b)], it=1)
        s.ell("#ffe14a", 200 + sx * 34, 120 + b, 6, 6, True)
    s.mouth(200, 152 + b, 8)
    s.poly(GOLD, [(142, 82 + b), (138, 34 + b), (168, 58 + b), (200, 20 + b), (232, 58 + b), (262, 34 + b), (258, 82 + b)], True)
    s.ell("#ff4a8a", 200, 52 + b, 10, 10, True); s.ell("#ffffff", 197, 48 + b, 3, 3, True)
    s.line(GOLD, [(340, 350), (340, 170 + b)], 9, True)                                           # савхан
    s.ell(skin, 340, 150 + b + w * .3, 20, 20, True); s.ell("#ffffff", 334, 144 + b + w * .3, 6, 6, True)


# ---------- Quasarix: од цөм ----------
def quasarix(s, a):
    b = a["bob"]; t = a["t"]; f = a["flick"] * 10
    s.ell("#241a58", 200, 352, 100, 10, True)
    for k in range(8):
        ang = k * math.pi / 4 + math.pi / 8
        L = (150 if k % 2 == 0 else 112) + f * (1 if k % 2 else -1)
        x1, y1 = 200 + math.cos(ang) * L, 200 + b + math.sin(ang) * L
        nx, ny = -math.sin(ang) * 18, math.cos(ang) * 18
        s.poly("#8ae8ff" if k % 2 == 0 else "#ffd24a", [(200 + nx, 200 + b + ny), (x1, y1), (200 - nx, 200 + b - ny)], True)
    s.ell("#ff9a3a", 200, 200 + b, 82, 82); s.ell("#ffe14a", 200, 200 + b, 66, 66, True)
    s.ell("#fff6c0", 200, 200 + b, 50, 50, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 24, 194 + b, 12, a["blink"], color="#e83a98", glow="#ffffff")
    s.mouth(200, 226 + b, 10)
    for k, col in enumerate(("#8ae8ff", "#ff7ad8", "#7dffb0")):
        ang = t + k * 2.1
        _star(s, 200 + math.cos(ang) * 150, 200 + b + math.sin(ang) * 52, 12, col)


# ---------- Nullion: хоосрын баатар ----------
def nullion(s, a):
    b = a["bob"]; w = a["sway"]; armor, dark, glow = "#3a3a66", "#1a1a36", "#7dfff0"
    s.ell("#14102c", 200, 352, 110, 11, True)
    for i, x in enumerate((130, 168, 206, 244, 276)):                                              # доод хэсгийн сэнтийн хэлтэрхий
        s.poly(dark, [(x - 22, 270 + b), (x + 22, 270 + b), (x + 4 + w * .3 * (i % 2), 338 + b)], True)
    s.ell(armor, 200, 232 + b, 74, 64)
    s.ell("#5a5a96", 200, 240 + b, 40, 34, True)
    s.ell("#8a5aff", 200, 240 + b, 14, 14, True); s.ell("#ffffff", 197, 237 + b, 5, 5, True)
    for sx in (-1, 1):
        s.ell(armor, 200 + sx * 92, 188 + b, 42, 34)                                                # мөрний хуяг
        s.poly("#8a5aff", [(200 + sx * 70, 160 + b), (200 + sx * (96 + w * .3), 118 + b), (200 + sx * 112, 164 + b)], True, it=1)
    s.line(armor, [(300, 200 + b), (340, 240 + b), (360, 300 + b)], 22)                              # сэлэм гар
    s.poly(glow, [(354, 300 + b), (366, 300 + b), (362, 350), (358, 350)], True)
    s.ell(dark, 200, 138 + b, 56, 58)
    s.poly(armor, [(142, 126 + b), (200, 70 + b), (258, 126 + b), (252, 108 + b), (200, 40 + b + w * .3), (148, 108 + b)], True)
    s.poly("#0a0816", [(158, 128 + b), (242, 128 + b), (230, 160 + b), (170, 160 + b)], True)          # харагч
    for sx in (-1, 1):
        s.line(glow, [(200 + sx * 14, 142 + b), (200 + sx * 40, 138 + b)], 8, True)


# ---------- Solarix: нар шиг амьтан ----------
def solarix(s, a):
    b = a["bob"]; f = a["flick"] * 10
    s.ell("#241a58", 200, 352, 100, 10, True)
    s.poly("#5a2a98", [(150, 260 + b), (120, 346), (280, 346), (250, 260 + b)], it=1)
    s.line(GOLD, [(200, 270 + b), (200, 340)], 8, True)
    for sx in (-1, 1):
        s.ell("#5a2a98", 200 + sx * 70, 290 + b, 18, 36)
    for k in range(14):
        ang = k * 2 * math.pi / 14
        L = (120 + f) if k % 2 == 0 else (96 - f * .6)
        nx, ny = -math.sin(ang) * 17, math.cos(ang) * 17
        s.poly("#ff6a2a" if k % 2 == 0 else "#ffb030", [(200 + math.cos(ang) * 70 + nx, 150 + b + math.sin(ang) * 70 + ny),
                                                        (200 + math.cos(ang) * L, 150 + b + math.sin(ang) * L),
                                                        (200 + math.cos(ang) * 70 - nx, 150 + b + math.sin(ang) * 70 - ny)], True)
    s.ell("#ff9a2a", 200, 150 + b, 76, 76); s.ell("#ffd24a", 200, 150 + b, 60, 60, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 26, 140 + b, 12, a["blink"], color="#7a1a1a", glow="#ffffff")
        s.ell("#ff9a7a", 200 + sx * 44, 168 + b, 9, 6, True)
    s.mouth(200, 170 + b, 14, "open")


# ---------- Cryptor: бунхан ----------
def cryptor(s, a):
    b = a["bob"] * .6; w = a["sway"]; blue = "#3a7ad8"
    s.ell("#241a58", 200, 354, 100, 10, True)
    s.poly(GOLD, [(136, 56 + b), (264, 56 + b), (306, 130 + b), (282, 346 + b), (118, 346 + b), (94, 130 + b)], it=1)
    for y in (200, 250, 300):
        s.line(blue, [(116 + (y - 200) * .1, y + b), (284 - (y - 200) * .1, y + b)], 10, True)
    s.line(GOLD2, [(200, 214 + b), (200, 340 + b)], 6, True)
    s.poly(blue, [(150, 70 + b), (250, 70 + b), (270, 130 + b), (130, 130 + b)], True, it=1)               # нүүрний бүс
    s.ell("#7dffb0", 200, 130 + b, 46, 56)
    for sx in (-1, 1):
        s.poly("#0a0816", [(200 + sx * 8, 124 + b), (200 + sx * 40, 112 + b), (200 + sx * 36, 142 + b)], it=1)
        s.ell("#ff4a8a", 200 + sx * 26, 126 + b, 5, 5, True)
    s.mouth(200, 158 + b, 8)
    for sx in (-1, 1):                                                                                      # хөндлөн гар
        s.line("#7dffb0", [(200 + sx * 78, 214 + b), (200 + sx * 8, 252 + b)], 18)
    s.ell("#7dffb0", 192, 252 + b, 12, 12); s.ell("#7dffb0", 208, 252 + b, 12, 12)
    _star(s, 200, 178 + b + w * .2, 10, "#ffffff")
    for x in (96, 304):                                                                                     # хөвөх лаа
        s.ell("#ffb030", x, 220 + b - w * .6, 12, 18, True)


# ---------- Phantasmo: хий үзэгдэл ----------
def phantasmo(s, a):
    b = a["bob"]; w = a["sway"]
    s.ell("#241a58", 200, 352, 100, 8, True)
    s.poly("#7a9ae8", [(118 + w, 108 + b), (66 + w * 2, 330), (110, 310), (150, 346), (200, 312), (250, 346), (290, 310), (334 - w * 2, 330), (282 - w, 108 + b)], it=1)
    s.ell("#9ab8f4", 200, 190 + b, 94, 120)
    s.poly("#bfe8ff", [(118, 150 + b), (150, 330), (200, 350), (250, 330), (282, 150 + b)], it=1)
    for k, (x, y) in enumerate(((148, 118), (252, 118), (200, 76))):                                        # гурван нүүр
        s.ell("#e8f4ff", x, y + b, 26, 30)
        s.eye(x - 8, y - 2 + b, 7, a["blink"], color="#4a2a8a")
        s.eye(x + 8, y - 2 + b, 7, a["blink"], color="#4a2a8a")
    s.ell("#e8f4ff", 200, 190 + b, 54, 50)
    s.eye(200, 182 + b, 22, a["blink"], color="#8a2ad8", glow="#ffffff")
    s.mouth(200, 226 + b, 14, "open")
    for x, y, r in ((60, 160, 12), (340, 190, 10), (320, 90, 8)):
        s.ell("#d8ecff", x, y + b * .6 - w, r, r, True)


# ---------- Biotron: үүрийн механик ----------
def biotron(s, a):
    b = a["bob"] * .6; w = a["sway"]; skin, plate = "#5aa07a", "#8aa8b8"
    s.ell("#241a58", 200, 354, 130, 10, True)
    for sx in (-1, 1):                                                                                       # 4 хөл
        s.line("#6a7a88", [(200 + sx * 70, 262 + b), (200 + sx * 138, 250 + b), (200 + sx * 150, 346)], 12)
        s.line("#6a7a88", [(200 + sx * 40, 290 + b), (200 + sx * 90, 320 + b), (200 + sx * 96, 346)], 12)
        s.ell("#3a4a58", 200 + sx * 150, 348, 14, 8, True); s.ell("#3a4a58", 200 + sx * 96, 348, 14, 8, True)
    s.ell(skin, 200, 262 + b, 106, 74)
    for i, (x, y) in enumerate(((150, 256), (200, 238), (250, 256), (172, 290), (228, 290))):               # зургаан өнцөгт хавтан
        s.poly(plate, [(x - 24, y + b), (x - 12, y - 20 + b), (x + 12, y - 20 + b), (x + 24, y + b), (x + 12, y + 20 + b), (x - 12, y + 20 + b)], True)
    s.ell(skin, 200, 176 + b, 74, 62)
    for sx in (-1, 1):
        s.line("#6a7a88", [(200 + sx * 40, 128 + b), (200 + sx * (62 + w * .4), 64 + b)], 8, True)
        s.ell("#ff4a4a", 200 + sx * (62 + w * .4), 60 + b, 13, 13, True)
    s.poly("#2a2a3a", [(150, 160 + b), (250, 160 + b), (238, 204 + b), (162, 204 + b)], True, it=1)        # нүдний хавтан
    for x, y, r in ((176, 176, 9), (200, 170, 11), (224, 176, 9), (188, 192, 7), (212, 192, 7)):
        s.ell("#ff4a4a", x, y + b, r, r, True); s.ell("#ffd0d0", x - 2, y - 2 + b, r * .35, r * .35, True)
    s.ell("#ffd24a", 200, 262 + b, 11, 11, True)


# ---------- Pulsarion: пульсар ----------
def pulsarion(s, a):
    b = a["bob"] * .5; f = a["flick"] * 14
    s.ell("#241a58", 200, 356, 70, 8, True)
    s.poly("#8ae8ff", [(184, 190 + b), (200, 10 - f * .3), (216, 190 + b)], True)
    s.poly("#e8fbff", [(192, 190 + b), (200, 36 - f * .3), (208, 190 + b)], True)
    s.poly("#8ae8ff", [(184, 210 + b), (200, 392 + f * .3 - 20), (216, 210 + b)], True)
    s.poly("#e8fbff", [(192, 210 + b), (200, 366), (208, 210 + b)], True)
    _ring(s, "#ff9a3a", 200, 200 + b, 130, 38, 12)
    _ring(s, "#ffd46a", 200, 200 + b, 112, 30, 6)
    s.ell("#4a2ab8", 200, 200 + b, 66, 66); s.ell("#8a6aff", 200, 200 + b, 54, 54, True)
    s.ell("#e8d8ff", 200, 200 + b, 36, 36, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 16, 194 + b, 9, a["blink"], color="#4a2ab8", glow="#ffffff")
    s.mouth(200, 218 + b, 8)
    _ring(s, "#ff9a3a", 200, 200 + b, 130, 38, 12, a0=0.0, a1=math.pi, n=16)
    for x, y in ((70, 90), (330, 100), (84, 320), (320, 310)):
        _star(s, x, y, 10, "#ffffff")


# ---------- Riftwalker: хагарлын алхагч ----------
def riftwalker(s, a):
    b = a["bob"] * .6; w = a["sway"]; t = a["t"]
    s.ell("#241a58", 200, 354, 110, 10, True)
    s.ell("#6a3ae8", 200, 200, 150, 168); s.ell("#9a6aff", 200, 200, 128, 146, True)
    s.ell("#1a0a48", 200, 200, 104, 124, True); s.ell("#2a1068", 200, 210, 70, 90, True)
    for k, col in enumerate(("#ff7ad8", "#8ae8ff", "#ffd24a")):
        ang = t + k * 2.1
        s.ell(col, 200 + math.cos(ang) * 112, 200 + math.sin(ang) * 130, 9, 9, True)
    s.poly("#14102c", [(150, 150 + b), (110, 346), (290, 346), (250, 150 + b)], it=1)                       # нөмрөг
    s.poly("#2a2058", [(168, 190 + b), (140, 346), (260, 346), (232, 190 + b)], it=1)
    s.ell("#14102c", 200, 138 + b, 54, 56)                                                                   # малгай
    s.ell("#0a0816", 200, 146 + b, 38, 40, True)
    for sx in (-1, 1):
        s.ell("#ffe14a", 200 + sx * 16, 146 + b, 8, 7, True)
        s.line("#14102c", [(200 + sx * 56, 228 + b), (200 + sx * (110 + w), 190 + b)], 16)
        for k in range(3):
            s.line("#7dffb0", [(200 + sx * (110 + w) + k * sx * 4 - 6, 190 + b), (200 + sx * (126 + w) + k * sx * 3, 168 + b + k * 10)], 5, True)


# ---------- Overmind: дээд тархи ----------
def overmind(s, a):
    b = a["bob"] * .6; w = a["sway"]
    s.ell("#241a58", 200, 356, 120, 10, True)
    for sx in (-1, 1):                                                                                        # мэдрэгч
        for k, y in enumerate((250, 292)):
            s.line("#9a5ad8", [(200 + sx * 50, y + b), (200 + sx * (110 + k * 20 + w * (1 + k * .4)), y + 24 + b), (200 + sx * (150 + k * 12), y + 70 + b + w * .5)], 16)
            s.ell("#ffd0f0", 200 + sx * (150 + k * 12), y + 70 + b + w * .5, 8, 8, True)
    s.poly("#4a4a68", [(120, 340), (140, 270 + b), (260, 270 + b), (280, 340)], it=1)                          # суурь
    s.line("#8a8aa8", [(140, 300), (260, 300)], 8, True)
    s.ell("#bfeaff", 200, 176 + b, 118, 108)                                                                   # шилэн бөмбөгөр
    s.ell("#e8f8ff", 200, 176 + b, 104, 94, True)
    s.ell("#ff8ad0", 200, 176 + b, 92, 80)
    for pts in (((120, 156), (160, 130), (200, 150), (240, 130), (280, 156)), ((126, 190), (170, 170), (210, 196), (250, 172), (276, 196)),
                ((150, 124), (160, 100), (200, 108), (240, 100), (250, 124))):
        s.line("#d84a98", [(x, y + b) for x, y in pts], 7, True)
    s.eye(168, 190 + b, 18, a["blink"], color="#8a2ad8", glow="#ffffff")
    s.eye(232, 190 + b, 18, a["blink"], color="#8a2ad8", glow="#ffffff")
    s.mouth(200, 226 + b, 10)
    _star(s, 200, 96 + b, 11, "#ffffff")


DRAW = {"vexar": vexar, "quasarix": quasarix, "nullion": nullion, "solarix": solarix, "cryptor": cryptor, "phantasmo": phantasmo,
        "biotron": biotron, "pulsarion": pulsarion, "riftwalker": riftwalker, "overmind": overmind}
