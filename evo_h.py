"""Custom (Galaxy) төрлийн амьтад, зөвхөн админ өгнө: Astraeon, Cometra, Novaryn, Eclipsor, Orionyx,
Lunavex, Zodiarch, Galaxion, Meteorix, Auroraeth, Mimic (copy хийдэг). Бүгд ганц шатт."""
import math

from monsterart import Scene, feet, hx, mix

GOLD = "#ffd24a"


def _star(s, x, y, r, col, flat=True):
    s.poly(col, [(x, y - r), (x + r * .3, y - r * .3), (x + r, y), (x + r * .3, y + r * .3), (x, y + r), (x - r * .3, y + r * .3),
                 (x - r, y), (x - r * .3, y - r * .3)], flat)


def _ring(s, color, cx, cy, rx, ry, w, flat=True, a0=0.0, a1=2 * math.pi, n=30):
    pts = [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx, cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]
    s.line(color, pts, w, flat)


def _sparks(s, a, pts, col="#ffffff", r=8):
    for i, (x, y) in enumerate(pts):
        _star(s, x, y + a["flick"] * (3 if i % 2 else -3), r, col)


# ---------- Astraeon: оддын хамгаалагч ----------
def astraeon(s, a):
    b = a["bob"]; w = a["sway"]
    s.ell("#241a58", 200, 354, 100, 10, True)
    for sx in (-1, 1):                                                                                         # гэрлийн жигүүр
        s.poly("#ffe8a0", [(200 + sx * 60, 190 + b), (200 + sx * (150 + w), 108 + b), (200 + sx * 164, 190 + b), (200 + sx * (138 + w * .5), 256 + b),
                           (200 + sx * 64, 258 + b)], it=1)
        s.poly("#fff6d8", [(200 + sx * 70, 200 + b), (200 + sx * (130 + w), 144 + b), (200 + sx * 134, 214 + b), (200 + sx * 76, 244 + b)], True, it=1)
    s.poly("#c8b8ff", [(150, 190 + b), (120, 346), (280, 346), (250, 190 + b)], it=1)
    s.poly("#e8dcff", [(170, 200 + b), (150, 346), (250, 346), (230, 200 + b)], True, it=1)
    _star(s, 200, 262 + b, 30, GOLD)
    s.ell("#fff6d8", 200, 134 + b, 56, 56)
    for sx in (-1, 1):
        s.eye(200 + sx * 22, 132 + b, 12, a["blink"], color="#6a3ae8", glow="#ffffff")
        s.ell("#ffb0d8", 200 + sx * 40, 156 + b, 8, 6, True)
    s.mouth(200, 158 + b, 8)
    _ring(s, GOLD, 200, 64 + b, 40, 12, 9)
    _sparks(s, a, ((60, 120), (340, 130), (86, 330), (318, 320)))


# ---------- Cometra: сүүлт од ----------
def cometra(s, a):
    b = a["bob"]; w = a["sway"]; f = a["flick"] * 8
    s.ell("#241a58", 250, 354, 80, 9, True)
    s.poly("#4a6ae8", [(280, 150 + b), (22, 40 + w), (60, 150), (30, 250 + w), (240, 290 + b)], it=1)
    s.poly("#8ae8ff", [(270, 168 + b), (70, 82 + w), (96, 168), (70, 236 + w), (236, 272 + b)], True, it=1)
    s.poly("#e8fbff", [(262, 186 + b), (120, 130 + w * .5), (136, 186), (118, 226 + w * .5), (232, 258 + b)], True, it=1)
    for x, y in ((40, 100), (80, 210), (120, 70), (150, 250)):
        _star(s, x + f, y, 8, "#ffffff")
    s.ell("#3a5ad8", 276, 212 + b, 82, 82); s.ell("#8ae8ff", 276, 212 + b, 68, 68, True); s.ell("#d8f4ff", 276, 212 + b, 52, 52, True)
    for sx in (-1, 1):
        s.eye(276 + sx * 22, 204 + b, 12, a["blink"], color="#2a4ad8", glow="#ffffff")
    s.mouth(276, 236 + b, 10, "open")
    s.ell("#ffb0d8", 242, 232 + b, 8, 6, True); s.ell("#ffb0d8", 310, 232 + b, 8, 6, True)


# ---------- Novaryn: суперновагийн хүүхэд ----------
def novaryn(s, a):
    b = a["bob"] * .5; f = a["flick"] * 12; t = a["t"]
    s.ell("#241a58", 200, 356, 90, 9, True)
    n = 12
    for layer, (col, R0, R1) in enumerate((("#ff3a2a", 170, 96), ("#ff9a2a", 140, 82), ("#ffe14a", 110, 70))):
        pts = []
        for k in range(n * 2):
            ang = k * math.pi / n + (0.12 * layer)
            r = (R0 + (f if k % 4 == 0 else -f * .5)) if k % 2 == 0 else R1
            pts.append((200 + math.cos(ang) * r, 196 + b + math.sin(ang) * r))
        s.poly(col, pts, True)
    s.ell("#fff6c0", 200, 196 + b, 62, 62, True)
    for sx in (-1, 1):
        s.poly("#3a1020", [(200 + sx * 12, 184 + b), (200 + sx * 48, 168 + b), (200 + sx * 44, 200 + b)], True, it=1)
        s.ell("#ffffff", 200 + sx * 30, 184 + b, 5, 5, True)
    s.mouth(200, 226 + b, 14, "open")
    _sparks(s, a, ((52, 70), (350, 70), (46, 330), (356, 330)), "#ffe14a", 9)


# ---------- Eclipsor: хиртэлт ----------
def eclipsor(s, a):
    b = a["bob"] * .5; f = a["flick"] * 8; w = a["sway"]
    s.ell("#241a58", 200, 356, 90, 9, True)
    for k in range(16):
        ang = k * math.pi / 8
        L = 168 + (f if k % 2 else -f)
        nx, ny = -math.sin(ang) * 12, math.cos(ang) * 12
        s.poly("#ffb030" if k % 2 else "#ff7a2a", [(200 + math.cos(ang) * 110 + nx, 196 + b + math.sin(ang) * 110 + ny), (200 + math.cos(ang) * L, 196 + b + math.sin(ang) * L),
                                                   (200 + math.cos(ang) * 110 - nx, 196 + b + math.sin(ang) * 110 - ny)], True)
    s.ell("#ffd24a", 200, 196 + b, 124, 124, True); s.ell("#fff0a0", 200, 196 + b, 112, 112, True)
    s.ell("#0a0816", 206, 200 + b, 100, 100, True)
    s.ell("#1a1038", 214, 204 + b, 80, 80, True)
    s.poly("#fff6d0", [(160, 200 + b), (200, 176 + b), (252, 200 + b), (200, 222 + b)], True, it=1)
    s.ell("#8a2ad8", 206, 200 + b, 17, 19, True); s.ell("#0a0816", 207, 200 + b, 6, 14, True); s.ell("#ffffff", 200, 194 + b, 4, 4, True)
    for k, col in enumerate(("#8ae8ff", "#ff7ad8")):
        ang = a["t"] * 1 + k * math.pi
        s.ell(col, 200 + math.cos(ang) * 150, 196 + b + math.sin(ang) * 40, 12, 12, True)


# ---------- Orionyx: оддын бүлэг ----------
def orionyx(s, a):
    b = a["bob"] * .5; f = a["flick"]
    s.ell("#241a58", 200, 354, 100, 9, True)
    s.ell("#2a2a78", 200, 200 + b, 160, 150); s.ell("#3a3a98", 200, 196 + b, 126, 120, True); s.ell("#4a4ab8", 200, 190 + b, 92, 86, True)
    nodes = [(200, 82), (160, 128), (240, 128), (118, 190), (282, 190), (176, 226), (224, 226), (150, 306), (250, 306), (96, 120), (310, 110), (200, 168)]
    edges = ((0, 1), (0, 2), (1, 3), (2, 4), (1, 11), (2, 11), (11, 5), (11, 6), (5, 7), (6, 8), (3, 9), (4, 10), (5, 6))
    for i, j in edges:
        s.line("#d8ecff", [(nodes[i][0], nodes[i][1] + b), (nodes[j][0], nodes[j][1] + b)], 9, True)
    for k, (x, y) in enumerate(nodes):
        _star(s, x, y + b, 20 if k in (0, 11) else 14 + f * (3 if k % 2 else -3), GOLD if k in (0, 11, 9, 10) else "#ffffff")
    for sx in (-1, 1):
        s.ell("#ff4a8a", 200 + sx * 9, 82 + b, 4, 4, True)
    _sparks(s, a, ((50, 70), (352, 60), (60, 320), (346, 318)), "#ffffff", 7)


# ---------- Lunavex: хавар сар ----------
def lunavex(s, a):
    b = a["bob"]; w = a["sway"]

    def crescent(d):
        d.ellipse([60, 40, 280, 260], fill=255)
        d.ellipse([112, 30, 322, 240], fill=0)
    s.ell("#241a58", 200, 354, 100, 10, True)
    s.poly("#4a3a98", [(146, 258 + b), (116, 346), (284, 346), (254, 258 + b)], it=1)
    s.poly("#6a5ac8", [(160, 268 + b), (140, 346), (260, 346), (240, 268 + b)], True, it=1)
    for sx in (-1, 1):
        s.ell("#e8dcff", 200 + sx * 62, 300 + b, 14, 22)
    s.add("#fff0a0", lambda d: (d.ellipse([60, 40 + b, 280, 260 + b], fill=255), d.ellipse([122, 30 + b, 322, 240 + b], fill=0)))
    s.add("#ffe070", lambda d: (d.ellipse([84, 62 + b, 236, 238 + b], fill=255), d.ellipse([138, 50 + b, 300, 226 + b], fill=0)), True)
    s.eye(120, 168 + b, 12, a["blink"], color="#4a2a8a", glow="#ffffff")
    s.ell("#ffb0d8", 118, 200 + b, 8, 6, True)
    s.line("#201830", [(98, 218 + b), (112, 232 + b), (132, 236 + b)], 4, True)
    _star(s, 262, 74 + b - w * .5, 14, GOLD)
    _star(s, 90, 78 + b + w * .4, 9, "#ffffff")
    _sparks(s, a, ((330, 280), (52, 300), (330, 50)), "#ffffff", 9)


# ---------- Zodiarch: зурхайн хүрд ----------
def zodiarch(s, a):
    b = a["bob"] * .5; t = a["t"] * .5
    s.ell("#241a58", 200, 356, 100, 9, True)
    s.ell("#4a2a98", 200, 200 + b, 152, 152); s.ell("#6a4ac8", 200, 200 + b, 140, 140, True)
    _ring(s, GOLD, 200, 200 + b, 140, 140, 14)
    _ring(s, "#fff0a0", 200, 200 + b, 104, 104, 8)
    for k in range(12):
        ang = t + k * math.pi / 6
        x, y = 200 + math.cos(ang) * 122, 200 + b + math.sin(ang) * 122
        s.ell("#fff6d0" if k % 3 else "#ff7ad8", x, y, 11, 11, True)
        _star(s, 200 + math.cos(ang + .26) * 80, 200 + b + math.sin(ang + .26) * 80, 7, "#8ae8ff")
    s.ell("#ffe070", 200, 200 + b, 62, 62); s.ell("#fff6c0", 200, 200 + b, 48, 48, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 20, 194 + b, 11, a["blink"], color="#6a2ad8", glow="#ffffff")
    s.mouth(200, 220 + b, 10)
    s.poly(GOLD, [(178, 62 + b), (200, 34 + b), (222, 62 + b)], True)


# ---------- Galaxion: спираль галактик ----------
def galaxion(s, a):
    b = a["bob"] * .5; t = a["t"]
    s.ell("#241a58", 200, 356, 100, 9, True)
    s.ell("#241a68", 200, 200 + b, 160, 150)
    for k, (col, w) in enumerate((("#6a4ae8", 34), ("#c85ae8", 26), ("#ff8ad0", 18))):
        for arm in (0, 1):
            pts = []
            for i in range(26):
                ang = i * 0.28 + arm * math.pi + k * 0.0 + t * .25
                r = 14 + i * 5.2
                pts.append((200 + math.cos(ang) * r, 200 + b + math.sin(ang) * r * .94))
            s.line(col, pts, w if k < 2 else 14, k == 2)
    s.ell("#fff0a0", 200, 200 + b, 54, 54); s.ell("#ffffff", 200, 200 + b, 40, 40, True)
    s.ell("#6a2ad8", 200, 202 + b, 24, 24, True); s.ell("#0a0816", 200, 203 + b, 9, 17, True); s.ell("#ffffff", 193, 194 + b, 5, 5, True)
    if a["blink"]:
        s.ell("#fff0a0", 200, 190 + b, 42, 22, True); s.line("#201830", [(160, 202 + b), (240, 202 + b)], 5, True)
    _sparks(s, a, ((50, 70), (352, 80), (56, 330), (350, 322), (200, 34)), "#ffffff", 8)


# ---------- Meteorix: солир ----------
def meteorix(s, a):
    b = a["bob"]; f = a["flick"] * 10
    s.ell("#241a58", 240, 356, 90, 9, True)
    s.poly("#ff3a2a", [(236, 136 + b), (30, 40 - f), (80, 120), (24, 196 + f), (90, 250), (60, 330 - f), (240, 290 + b)], it=1)
    s.poly("#ff9a2a", [(228, 160 + b), (84, 84 - f), (120, 140), (76, 196), (126, 244), (110, 304 - f), (226, 268 + b)], True, it=1)
    s.poly("#ffe14a", [(220, 182 + b), (140, 138), (160, 190), (136, 226), (214, 250 + b)], True, it=1)
    s.poly("#7a6a60", [(190, 92 + b), (264, 78 + b), (332, 122 + b), (350, 202 + b), (326, 282 + b), (252, 322 + b), (184, 296 + b), (162, 214 + b), (166, 140 + b)], it=1)
    for x, y, r in ((250, 130, 18), (312, 200, 22), (232, 290, 20), (190, 210, 12), (300, 276, 14)):
        s.ell("#4a3e3a", x, y + b, r, r * .8, True); s.ell("#9a8a80", x - 2, y + b - 3, r * .55, r * .4, True)
    for sx in (-1, 1):
        s.poly("#1a0a0a", [(270 + sx * 6 + (sx * 14), 168 + b - 6), (270 + sx * 36, 156 + b), (270 + sx * 32, 186 + b)], True, it=1) if False else None
    s.eye(246, 196 + b, 14, a["blink"], color="#e82a2a", glow="#ffe14a")
    s.eye(300, 196 + b, 14, a["blink"], color="#e82a2a", glow="#ffe14a")
    s.line("#1a0a0a", [(228, 172 + b), (264, 184 + b)], 7, True); s.line("#1a0a0a", [(320, 172 + b), (284, 184 + b)], 7, True)
    s.mouth(274, 242 + b, 18, "open")
    s.poly("#ffffff", [(258, 240 + b), (268, 240 + b), (263, 254 + b)], True); s.poly("#ffffff", [(280, 240 + b), (290, 240 + b), (285, 254 + b)], True)


# ---------- Auroraeth: туяа ----------
def auroraeth(s, a):
    b = a["bob"] * .5; w = a["sway"]; t = a["t"]
    s.ell("#241a58", 200, 356, 90, 9, True)
    cols = ("#4affb0", "#4ad8ff", "#a86aff", "#ff7ad8")
    for k, col in enumerate(cols):
        x0 = 112 + k * 58
        pts = [(x0 + math.sin(t + i * .8 + k) * (14 + i * 3), 150 + b + i * 38) for i in range(6)]
        s.line(col, pts, 44 - k * 3)
    for k, col in enumerate(("#bfffe0", "#bfeeff", "#e0c8ff", "#ffd0f0")):
        x0 = 112 + k * 58
        pts = [(x0 + math.sin(t + i * .8 + k) * (14 + i * 3) + 4, 150 + b + i * 38) for i in range(5)]
        s.line(col, pts, 12, True)
    s.ell("#1a2a68", 200, 120 + b, 120, 96); s.ell("#2a4a98", 200, 118 + b, 100, 80, True)
    s.ell("#e8fff4", 200, 116 + b, 70, 62); s.ell("#ffffff", 200, 114 + b, 56, 50, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 24, 108 + b, 13, a["blink"], color="#2a8a8a", glow="#ffffff")
        s.ell("#ffb0d8", 200 + sx * 44, 134 + b, 8, 6, True)
    s.mouth(200, 138 + b, 9)
    _sparks(s, a, ((52, 60), (350, 70), (62, 330), (344, 326), (200, 34)), "#ffffff", 8)


# ---------- Mimic: нүд, шүд, хэлтэй сансрын авдар. Дайсныг хуулдаг ----------
def mimic(s, a):
    b = a["bob"]; w = a["sway"]; fl = a["flick"]
    wood, dark, gold = "#6a44a8", "#3e2668", "#ffd24a"
    s.ell("#241a58", 200, 356, 126, 12, True)
    # нээлттэй тагны ар тал
    s.poly(wood, [(92, 250 + b), (116, 112 + b - fl * 2), (284, 112 + b - fl * 2), (308, 250 + b)], it=1)
    # таг доторх сансар: од, ухаалаг нүд
    s.poly("#1a1445", [(120, 246 + b), (138, 134 + b - fl * 2), (262, 134 + b - fl * 2), (280, 246 + b)], True, it=1)
    s.ell("#5a34c8", 164, 176 + b, 34, 18, True)
    s.ell("#b05ae8", 246, 214 + b, 26, 14, True)
    _star(s, 150, 226 + b, 9, "#ffffff"); _star(s, 262, 160 + b, 8, "#ffffff"); _star(s, 232, 142 + b, 6, GOLD)
    for sx in (-1, 1):
        s.eye(200 + sx * 40, 190 + b, 17, a["blink"], color="#6a3ae8", glow="#ffffff")
    # тагны оройн очир
    s.poly("#7ee0ff", [(200, 78 + b - fl * 2), (216, 100 + b), (200, 124 + b), (184, 100 + b)], True)
    # авдрын их бие
    s.poly(wood, [(84, 252 + b), (316, 252 + b), (302, 338), (98, 338)], it=1)
    for x in (128, 272):                                           # алтан тууз
        s.poly(gold, [(x - 14, 276 + b), (x + 14, 276 + b), (x + 12, 338), (x - 12, 338)], True)
    # ам: харанхуй дотор
    s.ell("#14082e", 200, 262 + b, 108, 26, True)
    for i in range(-3, 4):                                         # дээд шүд
        x = 200 + i * 30
        s.poly("#fff6e0", [(x - 13, 244 + b), (x, 274 + b + (4 if i % 2 else 0) + fl * 2), (x + 13, 244 + b)], True)
    for i in range(-3, 3):                                         # доод шүд
        x = 215 + i * 30
        s.poly("#fff6e0", [(x - 12, 282 + b), (x, 254 + b - fl * 2), (x + 12, 282 + b)], True)
    # хэл
    s.line("#ff5a8e", [(200, 270 + b), (206 + w, 304 + b), (196 + w * 1.5, 332 + b)], 28)
    s.ell("#ff9ab8", 196 + w * 1.5, 332 + b, 18, 12, True)
    # хөл
    for sx in (-1, 1):
        s.ell(gold, 200 + sx * 98, 344, 30, 14)
    _sparks(s, a, [(72, 120), (330, 96), (342, 200)])


DRAW = {"astraeon": astraeon, "cometra": cometra, "novaryn": novaryn, "eclipsor": eclipsor, "orionyx": orionyx, "lunavex": lunavex,
        "zodiarch": zodiarch, "galaxion": galaxion, "meteorix": meteorix, "auroraeth": auroraeth, "mimic": mimic}
