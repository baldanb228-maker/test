"""Evolution line yak (tugal -> sarlag), carp (zagashan -> zagaslud) and single species mazaalai, tahi."""
import math

from monsterart import Scene, feet, hx, mix


def _curve(pts, n=10):
    """Catmull-Rom spline through pts -> dense list of points."""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def _tube(s, color, path, r0, r1, flat=False, ox=0, oy=0):
    """Tapered tube along a dense path, drawn as one layer."""
    m = len(path)

    def f(d):
        for i, (x, y) in enumerate(path):
            r = r0 + (r1 - r0) * i / (m - 1)
            d.ellipse([x + ox - r, y + oy - r, x + ox + r, y + oy + r], fill=255)
    s.add(color, f, flat)


# ---------- yak: tugal -> sarlag ----------
def tugal(s, a):  # Тугал — woolly yak calf
    b = a["bob"]; sw = a["sway"]; fl = a["flick"]
    br, dk, cream, wool = "#5c4038", "#3a2e34", "#f2e6c8", "#7a5846"
    # tail tuft
    s.ell(dk, 322 + sw * .4, 292 + b, 20, 28)
    # woolly body with scalloped edge
    pts = []
    for i in range(36):
        ang = i / 36 * 2 * math.pi
        r = 1 + .045 * math.cos(ang * 9)
        pts.append((200 + math.cos(ang) * 122 * r, 268 + b + math.sin(ang) * 84 * r))
    s.poly(br, pts, it=1)
    s.ell(wool, 200, 300 + b, 70, 40, True)
    for sx in (-1, 1):
        s.ell(cream, 200 + sx * 56, 344, 32, 13)
    # ears
    for sx in (-1, 1):
        s.ell(dk, 200 + sx * 108, 168 + b + sx * sw * .4, 30, 17)
        s.ell("#e8a8a0", 200 + sx * 106, 170 + b + sx * sw * .4, 15, 8, True)
    # horn nubs
    for sx in (-1, 1):
        s.poly(cream, [(200 + sx * 40, 128 + b), (200 + sx * 70, 96 + b), (200 + sx * 84, 82 + b), (200 + sx * 90, 106 + b), (200 + sx * 84, 140 + b)], it=1)
    # head
    s.ell(br, 200, 192 + b, 94, 76)
    s.ell(cream, 200, 246 + b, 50, 32)
    # fringe
    s.poly(wool, [(122, 168 + b), (136, 124 + b), (200, 108 + b), (264, 124 + b), (278, 168 + b), (262, 168 + b + fl * 3), (244, 196 + b),
                  (226, 164 + b), (200, 200 + b + fl * 4), (174, 164 + b), (156, 196 + b), (138, 168 + b)], it=1)
    for sx in (-1, 1):
        s.eye(200 + sx * 46, 214 + b, 16, a["blink"])
        s.ell("#ff9a9a", 200 + sx * 84, 244 + b, 14, 9, True)
        s.ell(dk, 200 + sx * 14, 238 + b, 7, 6, True)
    s.mouth(200, 252 + b, 14)


def sarlag(s, a):  # Сарлаг — mighty shaggy yak
    b = a["bob"]; sw = a["sway"]; fl = a["flick"]
    dk, br, hair, cream, horn, tip = "#33282e", "#5a4038", "#43323a", "#f2e6c8", "#8a7866", "#f6eedb"
    # bushy tail
    s.poly(dk, [(318, 214 + b), (356 + sw * .5, 244 + b), (366 + sw, 306 + b), (338 + sw * .6, 334 + b), (314, 300 + b), (322, 250 + b)], it=2)
    # far horn (behind head)
    s.poly(horn, [(150, 186 + b), (196, 172 + b), (222, 140 + b), (218, 112 + b), (232, 118 + b), (238, 150 + b), (216, 190 + b), (170, 204 + b)], it=1)
    s.poly(tip, [(218, 140 + b), (218, 112 + b), (232, 118 + b), (236, 140 + b)], True, it=1)
    # body + hump
    s.ell(dk, 226, 252 + b, 118, 80)
    s.ell(dk, 256, 186 + b, 64, 58)
    # snowy tuft on hump
    for x, y, r in ((236, 140, 18), (262, 134, 22), (288, 144, 16)):
        s.ell("#ffffff", x, y + b, r, r * .8, True)
    # shaggy skirt to the ground
    skirt = [(106, 262 + b), (130, 232 + b), (230, 226 + b), (330, 236 + b), (342, 300 + b)]
    for i, x in enumerate(range(342, 100, -28)):
        skirt += [(x - 6 + fl * 3 * (i % 2), 348 if i % 2 == 0 else 324 + b * .5)]
    skirt += [(104, 322 + b)]
    s.poly(br, skirt, it=0)
    for x in (150, 206, 262, 312):
        s.line("#7a5a4c", [(x, 276 + b), (x - 4, 326 + b)], 9, True)
    for sx in (160, 280):
        s.ell("#241a20", sx, 350, 22, 8, True)
    # head
    s.ell(br, 118, 226 + b, 64, 58)
    s.ell("#e8d6b8", 80, 256 + b, 38, 28)
    # near horn
    s.poly(horn, [(96, 192 + b), (58, 196 + b), (28, 168 + b), (24, 130 + b), (40, 112 + b), (50, 128 + b), (56, 152 + b), (86, 170 + b), (116, 180 + b)], it=1)
    s.poly(tip, [(24, 134 + b), (40, 112 + b), (50, 128 + b), (50, 148 + b)], True, it=1)
    # forehead shag + tuft
    s.poly(hair, [(82, 196 + b), (96, 170 + b), (118, 160 + b), (146, 172 + b), (158, 204 + b), (140, 196 + b + fl * 2), (126, 216 + b), (112, 192 + b), (96, 214 + b)], it=1)
    s.poly("#ffffff", [(104, 170 + b), (110, 126 + b - fl * 4), (122, 100 + b - fl * 3), (134, 128 + b), (140, 172 + b)], True, it=1)
    # ear
    s.ell(hair, 172, 204 + b + sw * .4, 26, 14)
    s.eye(138, 220 + b, 12, a["blink"]); s.eye(98, 224 + b, 10, a["blink"])
    s.ell("#2a1c22", 58, 252 + b, 7, 6, True); s.ell("#2a1c22", 78, 248 + b, 5, 5, True)
    s.line("#2a1c22", [(52, 270 + b), (72, 274 + b), (88, 268 + b)], 5, True)


# ---------- carp: zagashan -> zagaslud ----------
def zagashan(s, a):  # Загасхан — chubby baby goldfish
    b = a["bob"]; sw = a["sway"]; fl = a["flick"]
    org, gold, cream, blue, dblue = "#ff8f2e", "#ffc24a", "#fff0c0", "#4aa8ff", "#2a78d8"
    # tail fan
    s.poly(gold, [(168, 296 + b), (104 + sw, 336 + b), (110 + sw, 356), (150, 346), (200, 362), (250, 346), (290 - sw, 356), (296 - sw, 336 + b), (232, 296 + b)], it=2)
    s.poly(blue, [(104 + sw, 336 + b), (110 + sw, 356), (140, 350), (126, 334 + b)], True, it=1)
    s.poly(blue, [(296 - sw, 336 + b), (290 - sw, 356), (260, 350), (274, 334 + b)], True, it=1)
    # dorsal crest
    s.poly(blue, [(146, 140 + b), (160, 92 + b), (186, 118 + b), (200, 82 + b + fl * 3), (214, 118 + b), (240, 92 + b), (254, 140 + b)], it=1)
    # pectoral fins
    for sx in (-1, 1):
        s.ell(gold, 200 + sx * (104 + sw * .3), 262 + b, 34, 24)
        s.ell(blue, 200 + sx * (120 + sw * .3), 262 + b, 14, 12, True)
    # body
    s.ell(org, 200, 232 + b, 96, 98)
    s.ell(cream, 200, 272 + b, 58, 48)
    for x, y in ((150, 226), (250, 226), (200, 214), (168, 252), (232, 252)):
        s.ell("#ffb45c", x, y + b, 12, 10, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 44, 196 + b, 18, a["blink"])
        s.ell("#ff8a8a", 200 + sx * 70, 244 + b, 13, 9, True)
        s.line(gold, [(200 + sx * 16, 240 + b), (200 + sx * 50, 256 + b), (200 + sx * 62, 238 + b + fl * 3)], 7)
    s.ell("#c04030", 200, 240 + b, 10, 8, True)
    # bubbles
    for i, (x, y, r) in enumerate(((330, 168, 20), (62, 120, 14), (346, 100, 10))):
        yy = y - (a["t"] * 5 + i * 18) % 26
        s.add("#d8f0ff", lambda d, x=x, yy=yy, r=r: d.ellipse([x - r, yy - r, x + r, yy + r], outline=255, width=6), True)


def zagaslud(s, a):  # Загас лууд — carp-dragon coiled in an S
    b = a["bob"]; sw = a["sway"]; fl = a["flick"]
    org, gold, cream, blue, dblue = "#ff8a2a", "#ffc24a", "#fff0c0", "#3a98f0", "#2a64c8"
    pts = []
    for k in range(9):
        y = 168 + k * 20
        pts.append((205 - 72 * math.sin((y - 168) / 170 * 2 * math.pi), y + b))
    pts += [(172, 346 + b * .5), (126, 340 + b * .5), (108 + sw * .5, 312 + b * .5)]
    path = _curve(pts, 8)
    m = len(path)
    # tail fan
    tx, ty = path[-1]
    s.poly(blue, [(tx + 6, ty + 10), (tx - 30 + sw, ty - 36), (tx - 6, ty - 8), (tx - 12, ty - 52 + sw), (tx + 16, ty - 14), (tx + 34, ty - 40 + sw), (tx + 26, ty + 10)], it=1)
    # dorsal fin spikes along the outside of the body
    def spikes(d):
        for i in range(6, m - 10, 5):
            x, y = path[i]; x2, y2 = path[i + 1]
            dx, dy = x2 - x, y2 - y; ln = math.hypot(dx, dy) or 1
            nx, ny = dy / ln, -dx / ln
            r = 34 - 26 * i / (m - 1)
            ex, ey = x + nx * (r + 24), y + ny * (r + 24)
            d.polygon([(x + nx * r * .6 - dx / ln * 9, y + ny * r * .6 - dy / ln * 9), (ex + fl * 3, ey), (x + nx * r * .6 + dx / ln * 9, y + ny * r * .6 + dy / ln * 9)], fill=255)
    s.add(blue, spikes)
    # body, belly stripe
    _tube(s, org, path, 33, 6)
    belly = []
    for i in range(m):
        x, y = path[i]; x2, y2 = path[min(i + 1, m - 1)]; x1, y1 = path[max(i - 1, 0)]
        dx, dy = x2 - x1, y2 - y1; ln = math.hypot(dx, dy) or 1
        r = 33 - 27 * i / (m - 1)
        belly.append((x - dy / ln * r * .5, y + dx / ln * r * .5))
    _tube(s, cream, belly[4:-14], 15, 4, True)
    for i in range(10, m - 14, 7):
        x, y = path[i]
        s.ell(gold, x, y, 8, 7, True)
    # mane / back-of-head fins
    for sx in (-1, 1):
        s.poly(blue, [(205 + sx * 40, 110 + b), (205 + sx * 88, 80 + b + fl * 3), (205 + sx * 74, 120 + b), (205 + sx * 98, 148 + b), (205 + sx * 52, 150 + b)], it=1)
    # whiskers
    for sx in (-1, 1):
        s.line(gold, [(205 + sx * 36, 152 + b), (205 + sx * (80 + sw * .5), 170 + b), (205 + sx * (96 + sw), 200 + b)], 8)
    # horns
    for sx in (-1, 1):
        s.poly("#fff4d0", [(205 + sx * 20, 108 + b), (205 + sx * 28, 70 + b), (205 + sx * 50, 62 + b), (205 + sx * 40, 84 + b), (205 + sx * 40, 112 + b)], it=1)
    # head
    s.ell(org, 205, 140 + b, 52, 42)
    s.ell(cream, 205, 160 + b, 30, 20, True)
    for sx in (-1, 1):
        s.eye(205 + sx * 28, 130 + b, 12, a["blink"], color="#201830", glow="#fff0c0")
    s.mouth(205, 164 + b, 12)


# ---------- single: mazaalai ----------
def mazaalai(s, a):  # Мазаалай — gentle Gobi bear
    b = a["bob"]; sw = a["sway"]; fl = a["flick"]
    body, dk, sand, cream = "#6a4a30", "#42301f", "#b8905a", "#efdcb0"
    s.ell("#e6c88a", 200, 352, 150, 18, True)
    # body
    s.ell(body, 200, 270 + b, 112, 92)
    s.ell(sand, 200, 296 + b, 62, 50)
    # arms
    for sx in (-1, 1):
        s.ell(dk, 200 + sx * 106, 286 + b + sx * sw * .3, 34, 62)
        s.ell(sand, 200 + sx * 106, 332 + b + sx * sw * .3, 28, 18, True)
    # feet
    for sx in (-1, 1):
        s.ell(dk, 200 + sx * 62, 338, 46, 22)
        s.ell(sand, 200 + sx * 62, 346, 22, 10, True)
    # chest patch
    s.ell(cream, 200, 232 + b, 46, 30, True)
    # ears
    for sx in (-1, 1):
        s.ell(dk, 200 + sx * 70, 84 + b + sx * sw * .3, 30, 30)
        s.ell(sand, 200 + sx * 70, 88 + b + sx * sw * .3, 15, 15, True)
    # head
    s.ell(sand, 200, 152 + b, 94, 76)
    s.ell(body, 200, 108 + b, 56, 22, True)
    s.ell(cream, 200, 182 + b, 48, 36)
    s.ell("#201820", 200, 170 + b, 15, 11, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 44, 142 + b, 11, a["blink"], color="#2a1810")
    s.mouth(200, 190 + b, 14)


# ---------- single: tahi ----------
def tahi(s, a):  # Тахь — Przewalski wild horse
    b = a["bob"]; sw = a["sway"]; fl = a["flick"]
    dun, pale, dk, bolt = "#d8b078", "#f0dcb4", "#3a2a28", "#ffe14a"
    # tail with spark
    tx, ty = 350 + sw * .6, 288 + b
    s.line(dk, [(318, 226 + b), (350, 240 + b), (tx, ty)], 24)
    s.poly(bolt, [(tx, ty - 6), (tx + 18, ty + 12), (tx + 6, ty + 14), (tx + 12 + fl * 4, ty + 38), (tx - 14, ty + 14), (tx - 2, ty + 12)], True)
    # far legs
    for x in (178, 330):
        s.line("#2a1e1c", [(x, 290 + b), (x + 2, 344)], 34)
    # body
    s.ell(dun, 224, 246 + b, 106, 58)
    s.ell(pale, 214, 280 + b, 80, 24)
    # near legs
    for x in (148, 296):
        s.line(dk, [(x, 292 + b), (x - 2, 344)], 36)
        s.ell("#241a18", x - 2, 346, 24, 10, True)
    # neck + head
    s.line(dun, [(170, 236 + b), (118, 170 + b)], 84)
    s.ell(dun, 104, 150 + b, 48, 42)
    s.ell(pale, 64, 178 + b, 38, 28)
    s.ell("#201818", 40, 178 + b, 7, 6, True)
    s.ell("#ff9a9a", 112, 176 + b, 12, 8, True)
    # dorsal stripe
    s.line("#5a4030", [(196, 198 + b), (236, 194 + b), (274, 198 + b), (308, 216 + b)], 14, True)
    # mane (stiff, upright)
    s.poly(dk, [(134, 106 + b), (128, 70 + b), (150, 94 + b), (156, 62 + b - fl * 3), (172, 98 + b), (184, 72 + b), (190, 120 + b), (210, 100 + b), (212, 170 + b), (196, 196 + b), (158, 170 + b)], it=0)
    s.poly(dk, [(108, 116 + b), (112, 82 + b - fl * 2), (132, 112 + b)], True)
    # lightning bolt on shoulder
    s.poly(bolt, [(190, 218 + b), (160, 256 + b), (178, 256 + b), (162, 292 + b), (204, 244 + b), (184, 244 + b)], True)
    s.eye(98, 144 + b, 12, a["blink"], color="#2a1810")


DRAW = {"tugal": tugal, "sarlag": sarlag, "zagashan": zagashan, "zagaslud": zagaslud, "mazaalai": mazaalai, "tahi": tahi}
