"""Evolution art set C: 5 babies (horhoi, gorhi, harlag, shoroo, nud) + 2 single-stage species (tarvaga, buga)."""
import math

from monsterart import Scene, feet, hx, mix


def chain(s, color, pts, rs, flat=False):
    """One mask: circles interpolated along a polyline, radii rs (tapered tubes in a single layer)."""
    def f(d):
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            r0, r1 = rs[i], rs[i + 1]
            steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 4))
            for k in range(steps + 1):
                t = k / steps
                x, y, r = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    s.add(color, f, flat)


def rect(s, color, x0, y0, x1, y1, rad=6, flat=True):
    s.add(color, lambda d: d.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=255), flat)


def star(cx, cy, r_out, r_in, n=8, rot=0.0):
    pts = []
    for i in range(n * 2):
        ang = rot + i * math.pi / n
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    return pts


# ---------- bug: horhoi -> (flutter) ----------
def horhoi(s, a):  # Хорхой — chubby segmented caterpillar
    b = a["bob"]; sw = a["sway"]; t = a["t"]
    lil, pink, cream, dk = "#a98ad8", "#ff9ad0", "#f4e0c0", "#6a4a9a"
    segs = [(84, 322, 32), (140, 314, 42), (202, 304, 52)]
    # tiny cream feet under every segment
    for x, y, r in segs:
        s.ell(cream, x, 344, r * .5, 11)
    s.ell(cream, 268, 336, 28, 13)
    # body segments back -> front, tail wiggles
    for i, (x, y, r) in enumerate(segs):
        yy = y + b * .6 + math.sin(t + i * 1.2) * 4 * (1 - i / 3)
        s.ell(lil if i % 2 == 0 else "#bd9ae6", x, yy, r, r * .94)
        s.ell(pink, x, yy - r * .44, r * .34, r * .24, True)
    # head
    hy = 238 + b
    for sx in (-1, 1):
        x1 = 268 + sx * 34
        tip = (268 + sx * (60 + sw * .8), 132 + b - abs(sw) * .5)
        s.line(dk, [(x1, 188 + b), (x1 + sx * 8, 160 + b), tip], 9, True)
        s.ell("#ffd24a", tip[0], tip[1], 13, 13, True)
    s.ell(cream, 268, hy, 74, 70)
    s.ell("#ffe9c8", 268, hy + 22, 44, 30)
    s.ell(pink, 268, 176 + b, 20, 11, True)
    for sx in (-1, 1):
        s.eye(268 + sx * 31, hy - 6, 15, a["blink"])
        s.ell("#ffb3d1", 268 + sx * 58, hy + 26, 13, 9, True)
    s.mouth(268, hy + 30, 11)


# ---------- sea: gorhi -> (seasnake) ----------
def gorhi(s, a):  # Горхи — tadpole sea-snake with a curly tail
    b = a["bob"]; sw = a["sway"]
    c, dk, belly = "#2fb5a8", "#1f8a8a", "#bff5ea"
    # curly tail: straight run then a spiral
    cx, cy = 312, 292
    pts = [(210, 300), (250, 322)]
    rs = [38, 30]
    n = 26
    for i in range(n + 1):
        u = i / n
        th = math.pi * .5 - u * math.pi * 2.1
        R = 46 - u * 34
        pts.append((cx + math.cos(th) * R, cy + math.sin(th) * R * .95 + math.sin(a["t"] + u * 3) * 3 * u))
        rs.append(28 - u * 17)
    pts = [(x, y + (b * .5 if i < 3 else 0)) for i, (x, y) in enumerate(pts)]
    chain(s, c, pts, rs)
    s.ell(belly, pts[-1][0], pts[-1][1], 12, 12, True)
    # head: tadpole bulb
    hx0, hy0 = 168, 240 + b
    # crest fins on top
    for k, dx in enumerate((-34, 4, 42)):
        s.poly(dk, [(hx0 + dx - 20, 178 + b), (hx0 + dx + 4 + sw * .5, 128 + b + abs(dx) * .3), (hx0 + dx + 24, 182 + b)], it=1)
    # side fins
    for sx in (-1, 1):
        s.poly(dk, [(hx0 + sx * 84, 230 + b), (hx0 + sx * (138 + sw * .8), 196 + b), (hx0 + sx * 100, 276 + b)], it=1)
    s.ell(c, hx0, hy0, 100, 90)
    s.ell(belly, hx0, hy0 + 52, 66, 36)
    for sx in (-1, 1):
        s.eye(hx0 + sx * 44, hy0 - 12, 18, a["blink"])
        s.ell("#ff9ab8", hx0 + sx * 76, hy0 + 26, 12, 8, True)
    s.mouth(hx0, hy0 + 30, 14)


# ---------- night: harlag -> (darkcat) ----------
def harlag(s, a):  # Харлаг — round dark kitten
    b = a["bob"]; sw = a["sway"]
    c, dk, belly = "#4c3c78", "#3a2c60", "#9a8ac8"
    s.line(dk, [(290, 318), (338, 314 + b * .5), (350, 270 + b * .5 + sw), (330, 236 + b * .5 + sw * 1.3)], 22)
    s.ell("#ffd24a", 330, 228 + b * .5 + sw * 1.3, 15, 15, True)
    for sx in (-1, 1):
        s.ell(dk, 200 + sx * 64, 346, 34, 14)
    for sx in (-1, 1):
        tw = a["flick"] * 3 * sx
        s.poly(c, [(200 + sx * 36, 166 + b), (200 + sx * (80 + tw), 100 + b), (200 + sx * 114, 186 + b)])
        s.poly("#d890d8", [(200 + sx * 62, 164 + b), (200 + sx * (82 + tw), 130 + b), (200 + sx * 94, 172 + b)], True)
    s.ell(c, 200, 252 + b, 130, 104)
    s.ell(belly, 200, 300 + b, 62, 44)
    s.poly("#ffd24a", [(214, 156 + b), (232, 178 + b), (214, 198 + b), (222, 178 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 52, 242 + b, 21, a["blink"], color="#201830", glow="#ffe060")
        s.ell("#d890d8", 200 + sx * 92, 280 + b, 12, 8, True)
    s.ell("#ff8fb0", 200, 272 + b, 8, 6, True); s.mouth(200, 282 + b, 14)
    s.poly("#ffffff", [(184, 292 + b), (192, 292 + b), (188, 304 + b)], True)


# ---------- earth: shoroo -> (mole) ----------
def shoroo(s, a):  # Шороо — mole pup peeking out of a dirt mound
    b = a["bob"]; fl = a["flick"]
    c, dirt, dirt2 = "#b8895a", "#6a4a30", "#7e5a3a"
    s.ell(dirt, 200, 338, 150, 44)
    s.ell(dirt, 84, 322, 50, 40); s.ell(dirt, 316, 322, 50, 40)
    for sx in (-1, 1):
        s.ell("#8a5a30", 200 + sx * 84, 160 + b, 26, 26)
    s.ell(c, 200, 236 + b * 1.0, 102, 90)
    s.ell("#d8b080", 200, 264 + b, 66, 44)
    # star nose
    s.poly("#ff9ab8", star(200, 252 + b, 34, 20, 8, math.pi / 8), True)
    s.ell("#ffc4d8", 200, 252 + b, 14, 12, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 54, 214 + b, 12, a["blink"])
    # dirt in front covers the lower head
    s.ell(dirt2, 200, 352, 128, 36)
    s.ell(dirt2, 130, 330, 40, 22); s.ell(dirt2, 276, 328, 40, 22)
    # paws with claws resting on the mound
    for sx in (-1, 1):
        px = 200 + sx * 106
        s.ell(c, px, 306 + b * .5, 28, 22)
        for k in (-1, 0, 1):
            s.poly("#f6ead0", [(px + k * 17 - 8, 312 + b * .5), (px + k * 17 + sx * 2, 342 + b * .5 + fl * 2), (px + k * 17 + 8, 312 + b * .5)], True)
    # flying crumbs
    for i, (x, y) in enumerate(((128, 160), (276, 140), (330, 196))):
        s.ell(dirt, x, y - (a["t"] * 3 + i * 12) % 20, 11 - i * 2, 11 - i * 2, True)


# ---------- mind: nud -> (psyorb) ----------
def nud(s, a):  # Нүд — tiny floating blob, one huge eye
    b = a["bob"] - 8; sw = a["sway"]
    c, dk = "#d86ad8", "#a84aa8"
    s.ell("#6a3a90", 200, 354, 80 + b * 1.5, 11, True)
    for k in range(3):
        x = 200 + (k - 1) * 48
        chain(s, dk, [(x, 318 + b), (x + (k - 1) * 4 + sw * .5, 346 + b)], [15, 12])
    # sprout with gold bead
    s.line(dk, [(200, 130 + b), (206 + sw * .5, 100 + b), (222 + sw, 82 + b)], 10, True)
    s.ell("#ffd24a", 222 + sw, 78 + b, 13, 13, True)
    for sx in (-1, 1):
        s.ell(c, 200 + sx * 134, 252 + b + sw * .3, 20, 20)
    s.ell(c, 200, 230 + b, 128, 108)
    s.ell("#f4b8f4", 200, 282 + b, 72, 44)
    s.ell("#ffffff", 200, 220 + b, 80, 70, True)
    lx = sw * .5
    s.ell("#4a2a8a", 200 + lx, 224 + b, 46, 48, True)
    s.ell("#9a6aea", 200 + lx, 228 + b, 26, 28, True)
    s.ell("#1c1030", 200 + lx, 226 + b, 14, 15, True)
    s.ell("#ffffff", 184 + lx, 204 + b, 12, 12, True)
    if a["blink"]:
        s.ell(c, 200, 206 + b, 84, 52, True)
        s.line("#201830", [(126, 226 + b), (200, 234 + b), (274, 226 + b)], 6, True)
    for sx in (-1, 1):
        s.ell("#ff9ad0", 200 + sx * 100, 288 + b, 14, 9, True)
    s.mouth(200, 296 + b, 10)


# ---------- single stage: tarvaga ----------
def tarvaga(s, a):  # Тарвага — Mongolian steppe marmot, meerkat pose
    b = a["bob"]; sw = a["sway"]; fl = a["flick"]
    fur, dark, cream, paw = "#c8a064", "#8a6238", "#f2e2bc", "#6a4628"
    # stubby tail
    s.ell(dark, 296 + sw * .6, 318 + b * .5, 26, 20)
    # hind feet
    for sx in (-1, 1):
        s.ell(dark, 200 + sx * 58, 346, 40, 15)
    # body
    s.ell(fur, 200, 268 + b, 92, 90)
    s.ell(dark, 200, 214 + b, 74, 38)
    s.ell(cream, 200, 292 + b, 58, 64)
    # forearms + raised paws
    for sx in (-1, 1):
        ay = 262 + b + fl * 3
        s.line(fur, [(200 + sx * 84, 236 + b), (200 + sx * 70, ay)], 34)
        s.ell(paw, 200 + sx * 62, ay + 4, 20, 18)
        for k in (-1, 1):
            s.ell("#f6ead0", 200 + sx * 62 + k * 9, ay - 12, 5, 6, True)
    # head
    s.ell(dark, 138, 112 + b, 22, 22); s.ell(dark, 262, 112 + b, 22, 22)
    s.ell("#e8c8a0", 138, 114 + b, 10, 10, True); s.ell("#e8c8a0", 262, 114 + b, 10, 10, True)
    s.ell(fur, 200, 150 + b, 82, 66)
    s.ell(dark, 200, 108 + b, 56, 22)
    s.ell(cream, 200, 182 + b, 42, 32)
    for sx in (-1, 1):
        s.eye(200 + sx * 46, 148 + b, 12, a["blink"], color="#2a1810")
        s.ell("#e8a890", 200 + sx * 64, 176 + b, 12, 8, True)
    s.ell("#3a2418", 200, 170 + b, 11, 8, True)
    s.ell("#7a2438", 200, 200 + b, 17, 9, True)
    rect(s, "#ffffff", 188, 196 + b, 199, 220 + b, 4)
    rect(s, "#ffffff", 201, 196 + b, 212, 220 + b, 4)


# ---------- single stage: buga ----------
def buga(s, a):  # Буга — fairy deer with glowing branching antlers
    b = a["bob"]; sw = a["sway"]; fl = a["flick"]
    fur, belly, hoof = "#e0a868", "#fff0d8", "#7a4a34"
    shaft, gold, pink = "#b87a3c", "#ffd24a", "#ff8fc8"
    # hind legs peeking out + tail
    for sx in (-1, 1):
        s.line(fur, [(200 + sx * 92, 290 + b), (200 + sx * 96, 340)], 36)
        s.ell(hoof, 200 + sx * 96, 346, 24, 12)
    s.ell(belly, 294 + sw * .4, 284 + b, 16, 20)
    # body
    s.ell(fur, 200, 274 + b, 92, 70)
    s.ell(belly, 200, 300 + b, 56, 44)
    for x, y, r in ((142, 262, 9), (262, 258, 10), (160, 300, 8), (240, 306, 8), (122, 296, 7)):
        s.ell("#fff8e8", x, y + b, r, r, True)
    # front legs
    for sx in (-1, 1):
        s.line(fur, [(200 + sx * 38, 302 + b), (200 + sx * 40, 338)], 34)
        s.ell(hoof, 200 + sx * 40, 346, 22, 12)
    # antlers (behind head), mirrored; tips glow
    for sx in (-1, 1):
        def P(x, y):
            return (200 + sx * x, y + b)
        main = [P(28, 132), P(62, 108), P(96, 84), P(118, 54 + fl * -2)]
        s.line(shaft, main, 17)
        t1 = [P(58, 108), P(56, 82), P(66 + sw * .3, 58)]
        s.line(shaft, t1, 14)
        t2 = [P(98, 76), P(134, 82), P(150 + sw * .3, 58)]
        s.line(shaft, t2, 14)
        for pt, r in ((main[-1], 15), (t1[-1], 12), (t2[-1], 12)):
            g = 1 + fl * .12
            s.ell(pink, pt[0], pt[1], (r + 8) * g, (r + 8) * g, True)
            s.ell(gold, pt[0], pt[1], r * .75, r * .75, True)
    # ears
    for sx in (-1, 1):
        s.poly(fur, [(200 + sx * 50, 170 + b), (200 + sx * (116 + sw * .4), 138 + b), (200 + sx * 88, 190 + b)], it=1)
        s.poly("#ffb3d1", [(200 + sx * 62, 172 + b), (200 + sx * (102 + sw * .3), 152 + b), (200 + sx * 84, 184 + b)], True)
    # head
    s.ell(fur, 200, 186 + b, 72, 60)
    s.ell(belly, 200, 212 + b, 38, 28)
    s.poly(gold, [(200, 128 + b), (210, 148 + b), (200, 164 + b), (190, 148 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 40, 184 + b, 13, a["blink"], color="#3a2030")
        s.ell("#ffb3d1", 200 + sx * 62, 208 + b, 11, 8, True)
    s.ell("#3a2030", 200, 204 + b, 10, 7, True); s.mouth(200, 218 + b, 12)


DRAW = {"horhoi": horhoi, "gorhi": gorhi, "harlag": harlag, "shoroo": shoroo, "nud": nud, "tarvaga": tarvaga, "buga": buga}
