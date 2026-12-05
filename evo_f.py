"""Харь гарагийн (alien) амьтад: Copycat (Morphlet -> Mimicron -> Doppelord), нисдэг таваг (Discle -> Orbitron -> Galaxar),
сансрын медуз (Plasmite -> Nebulord), нэг нүдтэй (Zorbit -> Zorgoth), болор (Prismite -> Prismarch), ганц шатт Singulon, Chronox."""
import math

from monsterart import Scene, feet, hx, mix


def _star(s, x, y, r, col, flat=True):
    s.poly(col, [(x, y - r), (x + r * .3, y - r * .3), (x + r, y), (x + r * .3, y + r * .3), (x, y + r), (x - r * .3, y + r * .3),
                 (x - r, y), (x - r * .3, y - r * .3)], flat)


# ---------- mimic: Morphlet -> Mimicron -> Doppelord ----------
def morphlet(s, a):  # Morphlet — хэлбэр нь хувирдаг бяцхан нялцгай хуулбарлагч
    b = a["bob"]; c = "#9a6ae8"; w = a["sway"]
    s.ell("#6a3ab8", 200, 346, 112, 14, True)
    s.ell(c, 200, 270 + b * .5, 118, 82 - b * .6)
    for x, h in ((120, 36), (170, 46), (240, 40), (290, 30)):
        s.ell(c, x, 330, 22, h * .5)                                         # дусал мэт хөл
    s.ell("#cdb4ff", 200, 296 + b, 70, 40)
    s.line("#6a3ab8", [(200, 190 + b), (200 + w * .5, 132 + b)], 9, True)    # антен
    s.ell("#7dffb0", 200 + w * .5, 122 + b, 17, 17, True); s.ell("#ffffff", 195 + w * .5, 116 + b, 6, 6, True)
    s.eye(150, 252 + b, 24, a["blink"], color="#18b8d8", glow="#ffffff")      # нэг нүд цэнхэр
    s.eye(250, 252 + b, 24, a["blink"], color="#e83a98", glow="#ffffff")      # нөгөө нь ягаан: хуулбарладаг
    s.mouth(200, 292 + b, 14)
    for x, y in ((92, 220), (316, 214)):
        _star(s, x, y + b, 12, "#e8d8ff")


def mimicron(s, a):  # Mimicron — хоёр өнгөт, нүүрээ өөрчилдөг хуулбарлагч
    b = a["bob"]; w = a["sway"]; L, R = "#a87af0", "#2ec8c0"
    feet(s, "#4a2a88", 200, 346, 90)
    s.poly(L, [(110, 212 + b), (200, 196 + b), (200, 336), (122, 336)], it=1)
    s.poly(R, [(200, 196 + b), (290, 212 + b), (278, 336), (200, 336)], it=1)
    s.ell("#eadcff", 200, 292 + b, 38, 40, True)
    for sx, col in ((-1, L), (1, R)):
        s.line(col, [(200 + sx * 88, 232 + b), (200 + sx * (124 + w * sx * .4), 286 + b), (200 + sx * 118, 330 + b)], 26)
        s.ell("#4a2a88", 200 + sx * 118, 332 + b, 17, 15)
    s.ell("#f4efff", 200, 148 + b, 84, 76)                                    # царай тагтай
    s.poly(R, [(200, 72 + b), (284, 150 + b), (200, 224 + b)], True, it=1)    # нүүрний баруун тал
    s.line("#4a2a88", [(200, 72 + b), (200, 224 + b)], 5, True)
    s.eye(160, 150 + b, 18, a["blink"], color="#e83a98", glow="#ffffff")
    s.eye(246, 150 + b, 18, a["blink"], color="#ffe14a", glow="#ffffff")
    s.line("#4a2a88", [(170, 196 + b), (190, 206 + b), (210, 190 + b), (232, 202 + b)], 5, True)
    s.line("#6a3ab8", [(200, 76 + b), (200 + w * .5, 40 + b)], 8, True)
    s.poly("#7dffb0", [(200 + w * .5, 22 + b), (214 + w * .5, 46 + b), (186 + w * .5, 46 + b)], True)


def doppelord(s, a):  # Doppelord — хүн шиг дүртэй, нүүрээ хуулдаг эзэн
    b = a["bob"]; w = a["sway"]; L, R, dk = "#8a5ae0", "#20b8c8", "#3a1a78"
    for sx, col in ((-1, L), (1, R)):                                          # нөмрөг
        s.poly(col, [(200, 150 + b), (200 + sx * 124, 330), (200 + sx * 60, 352), (200, 352)], it=1)
    s.poly(dk, [(200, 150 + b), (150, 340), (250, 340)], it=1)
    for sx, col in ((-1, L), (1, R)):
        s.poly(col, [(200 + sx * 46, 146 + b), (200 + sx * 112, 118 + b), (200 + sx * 92, 176 + b)], it=1)   # мөр
        s.line(col, [(200 + sx * 94, 170 + b), (200 + sx * (128 + w * sx * .3), 236 + b), (200 + sx * 142, 286 + b)], 22)
        s.ell("#eadcff", 200 + sx * 144, 292 + b, 15, 15)
        mx = 200 + sx * 150; my = 200 + b + sx * w * .3                        # гар дээрх хөвөх толь
        s.poly("#e8fbff", [(mx, my - 40), (mx + 20, my), (mx, my + 40), (mx - 20, my)], True)
        s.poly(col, [(mx, my - 26), (mx + 10, my), (mx, my + 26), (mx - 10, my)], True)
    s.ell("#f4efff", 200, 112 + b, 54, 62)                                     # нүүрний тагтай
    s.poly(R, [(200, 52 + b), (254, 116 + b), (236, 166 + b), (200, 174 + b)], True, it=1)
    s.line(dk, [(200, 52 + b), (200, 174 + b)], 4, True)
    s.eye(178, 112 + b, 12, a["blink"], color="#e83a98", glow="#ffffff")
    s.eye(226, 112 + b, 12, a["blink"], color="#ffe14a", glow="#ffffff")
    s.line(dk, [(184, 146 + b), (200, 154 + b), (218, 144 + b)], 4, True)
    for sx in (-1, 1):                                                         # хуулбарласан нүүрүүд хөвөнө
        s.ell("#f4efff", 200 + sx * 150, 72 + b * .6 - sx * w * .3, 24, 28, True)
        s.eye(200 + sx * 150, 70 + b * .6, 8, False, color="#18b8d8" if sx < 0 else "#e83a98", glow="#ffffff")
    s.poly("#7dffb0", [(200, 20 + b), (216, 52 + b), (184, 52 + b)], True)


# ---------- saucer: Discle -> Orbitron -> Galaxar ----------
def discle(s, a):  # Discle — бяцхан мөнгөлөг таваг
    b = a["bob"] - 6; w = a["sway"]
    for x in (130, 200, 270):
        s.line("#8a96b0", [(x, 292 + b), (x + (x - 200) * .2, 338)], 9, True); s.ell("#6a7690", x + (x - 200) * .2, 342, 13, 7, True)
    s.ell("#c4ceea", 200, 262 + b, 150, 44)
    s.ell("#8a96b0", 200, 280 + b, 130, 26, True)
    for i, x in enumerate((104, 152, 200, 248, 296)):
        s.ell("#7dffb0" if (i + int(a["t"] * 1.5)) % 2 == 0 else "#ffe14a", x, 270 + b, 9, 9, True)
    s.ell("#9ae8ff", 200, 214 + b, 66, 62)                                     # бөмбөгөр
    s.ell("#e8fbff", 176, 190 + b, 18, 14, True)
    s.ell("#ffffff", 200, 226 + b, 38, 34, True)                               # нүд
    s.ell("#38c878", 200, 228 + b + w * .1, 22, 26, True); s.ell("#14281c", 202 + w * .4, 230 + b, 10, 16, True)
    s.line("#6a7690", [(200, 156 + b), (200 + w * .4, 118 + b)], 7, True)
    s.ell("#ff6a8a", 200 + w * .4, 110 + b, 12, 12, True)


def orbitron(s, a):  # Orbitron — гэрэлт цагирагтай, туяа цацдаг таваг
    b = a["bob"] - 8; w = a["sway"]
    s.poly("#bfffd8", [(150, 306 + b), (250, 306 + b), (302, 360), (98, 360)], True, it=1)       # татах туяа
    s.ell("#e8fff0", 200, 354, 104, 9, True)
    s.ell("#9aa8c8", 200, 262 + b, 164, 52)
    s.ell("#6a7898", 200, 286 + b, 140, 30)
    s.ell("#d4dcf4", 200, 250 + b, 130, 30, True)
    for i, x in enumerate((70, 112, 156, 200, 244, 288, 330)):
        s.ell("#ffe14a" if (i + int(a["t"] * 1.5)) % 2 else "#ff6a8a", x, 272 + b + abs(x - 200) * .06, 9, 9, True)
    s.ell("#9ae8ff", 200, 190 + b, 82, 78)
    s.ell("#e8fbff", 168, 150 + b, 20, 14, True)
    s.ell("#14281c", 200, 198 + b, 52, 50, True)
    s.eye(182, 194 + b, 12, a["blink"], color="#38c878", glow="#e8fff0"); s.eye(222, 194 + b, 12, a["blink"], color="#38c878", glow="#e8fff0")
    s.mouth(202, 226 + b, 10)
    for sx in (-1, 1):
        s.line("#6a7898", [(200 + sx * 70, 140 + b), (200 + sx * (96 + w * .4), 92 + b)], 7, True)
        s.ell("#7dffb0", 200 + sx * (96 + w * .4), 86 + b, 12, 12, True)


def galaxar(s, a):  # Galaxar — гайхамшигт хөлөг: том бөмбөгөр, их буу, гэрлийн цуваа
    b = a["bob"] - 6; w = a["sway"]
    s.poly("#aaf0cc", [(120, 308 + b), (280, 308 + b), (336, 362), (64, 362)], True, it=1)
    s.ell("#c8ffe0", 200, 356, 126, 10, True)
    s.ell("#808ca8", 200, 270 + b, 184, 60)
    s.ell("#4a5878", 200, 300 + b, 150, 34)
    s.ell("#aeb8d8", 200, 252 + b, 150, 34, True)
    for i in range(9):
        x = 52 + i * 37
        s.ell("#ffe14a" if (i + int(a["t"] * 1.5)) % 2 else "#ff5a7a", x, 284 + b + abs(x - 200) * .08, 9, 9, True)
    s.poly("#4a5878", [(172, 308 + b), (200, 342), (228, 308 + b)], True)
    s.ell("#38e8c0", 200, 336, 12, 8, True)
    s.ell("#9ae8ff", 200, 178 + b, 98, 92)
    s.ell("#e8fbff", 160, 128 + b, 24, 16, True)
    s.ell("#241a3a", 200, 186 + b, 62, 62, True)
    s.ell("#ff3a6a", 200, 186 + b, 36, 36, True); s.ell("#0a0816", 202 + w * .3, 188 + b, 14, 28, True)
    s.ell("#ffffff", 190, 172 + b, 8, 8, True)
    for sx in (-1, 1):
        s.line("#808ca8", [(200 + sx * 100, 244 + b), (200 + sx * 150, 214 + b), (200 + sx * 172, 164 + b + sx * w * .3)], 14)
        s.ell("#ff9a3a", 200 + sx * 172, 156 + b + sx * w * .3, 15, 15, True)
    s.line("#808ca8", [(200, 90 + b), (200 + w * .4, 62 + b)], 8, True)
    s.ell("#7dffb0", 200 + w * .4, 54 + b, 15, 15, True)


# ---------- jelly: Plasmite -> Nebulord ----------
def plasmite(s, a):  # Plasmite — гэрэлтэх цөмтэй бяцхан сансрын медуз
    b = a["bob"] - 8; w = a["sway"]
    for k, x in enumerate((130, 168, 232, 270)):
        s.line("#5ad8c8", [(x, 262 + b), (x + math.sin(a["t"] + k) * 12, 300), (x - math.sin(a["t"] + k) * 10, 340)], 14, True)
    s.ell("#38b8e8", 200, 214 + b, 130, 108)
    s.ell("#8ae8ff", 200, 246 + b, 112, 56, True)
    s.ell("#c8f8ff", 200, 190 + b, 52, 44, True)                               # гэрэлтэх цөм
    s.ell("#ffffff", 200, 190 + b, 26, 22, True)
    s.eye(152, 236 + b, 18, a["blink"], color="#24185a", glow="#ffffff"); s.eye(248, 236 + b, 18, a["blink"], color="#24185a", glow="#ffffff")
    s.mouth(200, 262 + b, 10)
    for x, y in ((98, 160), (310, 168), (226, 120)):
        _star(s, x, y + b, 10, "#e8fbff")


def nebulord(s, a):  # Nebulord — гэдсэндээ галактик агуулсан сансрын медуз
    b = a["bob"] - 8; w = a["sway"]
    for k, x in enumerate((92, 136, 180, 220, 264, 308)):
        s.line("#7a4ae0" if k % 2 else "#4a8af0", [(x, 268 + b), (x + math.sin(a["t"] + k) * 18, 310), (x - math.sin(a["t"] + k * 1.3) * 16, 352)], 16, True)
        s.ell("#e8d8ff", x - math.sin(a["t"] + k * 1.3) * 16, 352, 8, 8, True)
    s.ell("#5a3ac8", 200, 196 + b, 164, 138)
    s.ell("#3a2290", 200, 224 + b, 150, 104, True)
    for r, c in ((88, "#8a5ae8"), (62, "#c870ff"), (34, "#ffd0ff")):             # галактикийн мяндас
        s.ell(c, 190, 190 + b, r, r * .56, True)
    for x, y in ((106, 150), (300, 160), (252, 108), (146, 120), (284, 232), (118, 234)):
        _star(s, x, y + b, 9, "#ffffff")
    s.ell("#241a58", 200, 268 + b, 76, 34, True)
    s.eye(168, 262 + b, 14, a["blink"], color="#ffd0ff", glow="#241a58"); s.eye(232, 262 + b, 14, a["blink"], color="#ffd0ff", glow="#241a58")
    s.line("#241a58", [(180, 288 + b), (200, 296 + b), (220, 288 + b)], 4, True)
    s.line("#e8b8ff", [(120, 98 + b), (138, 70 + b), (170, 56 + b)], 6, True)


# ---------- cyclops: Zorbit -> Zorgoth ----------
def zorbit(s, a):  # Zorbit — нэг нүдтэй бөөрөнхий ногоон
    b = a["bob"]; w = a["sway"]; c = "#5ad868"
    for k, x in enumerate((130, 170, 230, 270)):
        s.line("#38a848", [(x, 300 + b), (x + math.sin(a["t"] + k) * 10, 330), (x + (x - 200) * .3, 350)], 16, True)
    s.ell(c, 200, 240 + b, 122, 112)
    s.ell("#b8f8c0", 200, 290 + b, 80, 44, True)
    s.ell("#ffffff", 200, 218 + b, 78, 72, True)  # 
    s.ell("#ffe14a", 200, 220 + b, 50, 52, True)
    s.ell("#7a2438" if a["blink"] else "#201830", 200 + w * .4, 222 + b, 24, 36, True)
    s.ell("#ffffff", 188, 204 + b, 9, 9, True)
    if a["blink"]:
        s.ell(c, 200, 196 + b, 80, 44, True); s.line("#201830", [(130, 224 + b), (270, 224 + b)], 6, True)
    s.line("#38a848", [(170, 140 + b), (160, 96 + b)], 8, True); s.line("#38a848", [(230, 140 + b), (246 + w * .4, 98 + b)], 8, True)
    s.ell("#ff6ac8", 160, 90 + b, 11, 11, True); s.ell("#ff6ac8", 246 + w * .4, 92 + b, 11, 11, True)
    s.mouth(200, 296 + b, 20, "open")


def zorgoth(s, a):  # Zorgoth — шүдтэй, олон мэдрэгчтэй том нэг нүдтэн
    b = a["bob"]; w = a["sway"]; c = "#3ab858"
    for k, x in enumerate((70, 104, 140, 262, 298, 332)):
        sgn = -1 if x < 200 else 1
        s.line("#2a8840", [(x, 270 + b), (x + sgn * (26 + math.sin(a["t"] + k) * 10), 312), (x + sgn * (10 + math.cos(a["t"] + k) * 14), 352)], 20)
        s.ell("#ff6ac8", x + sgn * (10 + math.cos(a["t"] + k) * 14), 354, 10, 8, True)
    s.ell(c, 200, 220 + b, 142, 134)
    s.ell("#1e6a34", 200, 300 + b, 112, 50, True)
    for sx in (-1, 1):
        s.poly("#f4f0c8", [(200 + sx * 70, 126 + b), (200 + sx * 98, 52 + b), (200 + sx * 108, 134 + b)], it=1)       # эвэр
    s.ell("#ffffff", 200, 190 + b, 94, 78, True)
    s.ell("#ff9a2a", 200, 192 + b, 60, 62, True)
    s.ell("#201830", 200 + w * .4, 194 + b, 28, 44, True)
    s.ell("#ffffff", 186, 172 + b, 11, 11, True)
    if a["blink"]:
        s.ell(c, 200, 160 + b, 98, 54, True); s.line("#201830", [(106, 196 + b), (294, 196 + b)], 7, True)
    s.line("#1e6a34", [(110, 150 + b), (150, 136 + b)], 9, True); s.line("#1e6a34", [(290, 150 + b), (250, 136 + b)], 9, True)
    s.mouth(200, 292 + b, 40, "open")
    for sx in (-1, 1):
        for k in range(3):
            s.poly("#ffffff", [(200 + sx * (16 + k * 22) - 7, 290 + b), (200 + sx * (16 + k * 22) + 7, 290 + b), (200 + sx * (16 + k * 22), 312 + b)], True)


# ---------- crystal: Prismite -> Prismarch ----------
def prismite(s, a):  # Prismite — бяцхан болор бөөгнөрөл
    b = a["bob"]; w = a["sway"]
    s.ell("#6a5a98", 200, 346, 98, 11, True)
    for x, y, h, wd, col in ((130, 330, 120, 30, "#7ad8ff"), (270, 330, 100, 28, "#ff9ad8"), (200, 336, 170, 52, "#c8a8ff")):
        s.poly(col, [(x - wd, y), (x - wd * .8, y - h * .62 + b * .3), (x, y - h + b * .3), (x + wd * .8, y - h * .62 + b * .3), (x + wd, y)], it=0)
        s.line(mix(hx(col), (255, 255, 255), .6), [(x - wd * .3, y - h * .55), (x - wd * .1, y - h * .92)], 6, True)
    s.ell("#ffffff", 200, 250 + b, 34, 38, True)
    s.eye(200, 246 + b, 20, a["blink"], color="#5a2ac8", glow="#ffffff")
    s.ell("#ffb0e8", 160, 280 + b, 12, 8, True); s.ell("#ffb0e8", 240, 280 + b, 12, 8, True)
    for x, y in ((90, 180), (318, 160)):
        _star(s, x + w * .3, y + b, 12, "#ffffff")


def prismarch(s, a):  # Prismarch — өндөр, ирмэгтэй болор эзэн, эргэн тойронд нь хавтан хөвнө
    b = a["bob"]; w = a["sway"]
    s.ell("#6a5a98", 200, 350, 116, 11, True)
    s.poly("#8a5af0", [(120, 340), (92, 230 + b), (140, 150 + b), (200, 40 + b), (260, 150 + b), (308, 230 + b), (280, 340)])
    s.poly("#c8a8ff", [(200, 40 + b), (260, 150 + b), (236, 340), (200, 340)], True)
    s.poly("#e8d8ff", [(200, 40 + b), (170, 140 + b), (140, 150 + b)], True)
    s.line("#ffffff", [(150, 170 + b), (126, 280)], 8, True)
    for sx in (-1, 1):  # 
        s.poly("#5ad8ff" if sx < 0 else "#ff7ad8", [(200 + sx * 138, 150 + b - sx * w * .5), (200 + sx * 164, 214 + b - sx * w * .5),
                                                      (200 + sx * 136, 272 + b - sx * w * .5), (200 + sx * 112, 214 + b - sx * w * .5)])
    s.poly("#ffffff", [(200, 200 + b), (232, 236 + b), (200, 276 + b), (168, 236 + b)], True)   # цөм
    s.eye(200, 232 + b, 16, a["blink"], color="#5a2ac8", glow="#ffffff")
    s.eye(166, 164 + b, 10, a["blink"], color="#e83a98", glow="#ffffff"); s.eye(234, 164 + b, 10, a["blink"], color="#18b8d8", glow="#ffffff")
    for x, y in ((70, 120), (332, 100), (344, 300)):
        _star(s, x, y + b - w, 11, "#ffffff")


# ---------- ганц шатт: Singulon ----------
def singulon(s, a):  # Singulon — хар нүхний бөмбөлөг, эргэлдэгч цагираг, хөвөх сарнууд
    b = a["bob"] * .6; t = a["t"]
    s.ell("#241a58", 200, 346, 108, 12, True)
    s.ell("#ff9a3a", 200, 214 + b, 166, 50, True)  # ring
    s.ell("#ffd46a", 200, 214 + b, 142, 36, True)
    s.ell("#0a0816", 200, 204 + b, 118, 118)
    s.ell("#241a58", 200, 214 + b, 98, 98, True)
    s.ell("#0a0816", 200, 204 + b, 90, 90, True)
    s.ell("#ff9a3a", 200, 252 + b, 152, 24, True)                              # front ring arc
    s.ell("#ffd46a", 200, 258 + b, 124, 16, True)
    s.ell("#0a0816", 200, 236 + b, 108, 46, True)
    s.ell("#ffffff", 200, 190 + b, 44, 40, True)
    s.ell("#a8e8ff", 200, 194 + b, 28, 28, True)
    s.ell("#0a0816", 203, 196 + b, 12, 20, True)
    s.ell("#ffffff", 192, 182 + b, 6, 6, True)
    if a["blink"]:
        s.ell("#241a58", 200, 176 + b, 48, 24, True); s.line("#ffd46a", [(156, 196 + b), (244, 196 + b)], 6, True)
    for k, col in enumerate(("#8ae8ff", "#ff7ad8", "#7dffb0")):
        ang = t + k * 2.1
        s.ell(col, 200 + math.cos(ang) * 148, 120 + b + math.sin(ang) * 40, 14, 14, True)
    for x, y in ((60, 80), (340, 70), (336, 330), (64, 320)):
        _star(s, x, y, 10, "#ffffff")


# ---------- ганц шатт: Chronox ----------
def chronox(s, a):  # Chronox — цагийн харь гарагийн амьтан: цагийн нүүртэй, шүд, цагийн зүү гартай
    b = a["bob"]; w = a["sway"]; t = a["t"]
    feet(s, "#6a5a98", 200, 344, 96)
    for sx in (-1, 1):
        s.line("#8a7ad0", [(200 + sx * 40, 300 + b), (200 + sx * 50, 330)], 22, True)
    s.ell("#7a5ae8", 200, 252 + b, 108, 88)
    for sx in (-1, 1):                                                         # gears on shoulders
        gx, gy = 200 + sx * 118, 214 + b
        s.ell("#ffd46a", gx, gy, 34, 34, True)
        for k in range(8):
            ang = k / 8 * 2 * math.pi + t * sx
            s.ell("#ffd46a", gx + math.cos(ang) * 38, gy + math.sin(ang) * 38, 9, 9, True)
        s.ell("#7a5ae8", gx, gy, 14, 14, True)
        s.line("#ffd46a", [(200 + sx * 94, 250 + b), (200 + sx * (150 + w * sx * .3), 290 + b)], 16, True)
    s.ell("#c8b8ff", 200, 146 + b, 94, 94)                                   # clock face
    s.ell("#f4efff", 200, 146 + b, 78, 78, True)
    for k in range(12):
        ang = k / 12 * 2 * math.pi
        s.ell("#241a58", 200 + math.cos(ang) * 66, 146 + b + math.sin(ang) * 70, 5, 5, True)
    s.line("#241a58", [(200, 146 + b), (200 + math.cos(t * 2 - 1.57) * 54, 146 + b + math.sin(t * 2 - 1.57) * 54)], 6, True)
    s.line("#e83a98", [(200, 146 + b), (200 + math.cos(t - 1.57) * 36, 146 + b + math.sin(t - 1.57) * 36)], 8, True)
    s.ell("#241a58", 200, 146 + b, 9, 9, True)
    s.eye(166, 132 + b, 12, a["blink"], color="#18b8d8", glow="#ffffff"); s.eye(234, 132 + b, 12, a["blink"], color="#18b8d8", glow="#ffffff")
    s.mouth(200, 184 + b, 12)
    s.ell("#ffd46a", 200, 44 + b, 12, 12, True)
    s.line("#8a7ad0", [(200, 62 + b), (200, 54 + b)], 7, True)
    s.poly("#ffd46a", [(152, 66 + b), (166, 38 + b), (182, 62 + b)], True); s.poly("#ffd46a", [(218, 62 + b), (234, 38 + b), (248, 66 + b)], True)
    s.poly("#e8fbff", [(184, 236 + b), (216, 236 + b), (200, 268 + b)], True)   # hourglass sigil
    s.poly("#e8fbff", [(184, 300 + b), (216, 300 + b), (200, 268 + b)], True)


DRAW = {"morphlet": morphlet, "mimicron": mimicron, "doppelord": doppelord, "discle": discle, "orbitron": orbitron, "galaxar": galaxar,
        "plasmite": plasmite, "nebulord": nebulord, "zorbit": zorbit, "zorgoth": zorgoth, "prismite": prismite, "prismarch": prismarch,
        "singulon": singulon, "chronox": chronox}
