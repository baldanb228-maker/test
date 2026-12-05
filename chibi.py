"""Chibi pixel-art avatar (кодоор зурсан, 36x60 логик пиксел).
Том толгой (~2.5 толгойн өндөр), том цэнхэр нүд, давхарласан үс, хувцас, гутал, малгай, сэлбэг.
`character(frame, gender, skin_hex, outfit, dead)` -> RGBA (LW x LH). frame 0..3 = алхалтын 4 кадр.
sprite.py-ийн render_scene / render_preview, photostudio, battleart.human_frames энэ функцийг дууддаг."""
from PIL import Image, ImageChops, ImageDraw

BW, BH = 36, 60                # биеийн логик хэмжээ (бүх координат энэ торонд)
PX, PY = 7, 11                  # өндөр малгай/үс, хажуугийн үс хальж ороход зориулсан хүрээ (дээд, хоёр хажуу)
LW, LH = BW + 2 * PX, BH + PY   # гаралтын зургийн хэмжээ (sprite.py, photostudio ийм хэмжээгээр хэрэглэнэ)
CX2 = 35                      # толин тусгал: x <-> 35 - x (төв нь x=17 ба 18-ын завсар)
DEFAULT_OUTFIT = {"top": ("tee", "#9ca3af"), "bottom": ("pants", "#374151"), "shoes": ("sneaker", "#e5e7eb")}
HAIR = {"male": "#2b1b12", "female": "#3a2314"}
IRIS = "#3b82f6"
HEAD = [(8, 5), (9, 7), (10, 8), (11, 9)] + [(y, 10) for y in range(12, 21)] + [(21, 9), (22, 9), (23, 8), (24, 7), (25, 5), (26, 3)]


def _rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def _sh(c, f):
    return tuple(max(0, min(255, int(c[i] * f))) for i in range(3)) + (255,)


def _mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)


def _col(v, default):
    if v is None:
        return default
    return _rgb(v) if isinstance(v, str) else tuple(v)[:3] + (255,)


class Mask:
    """Нэг давхаргын хэлбэр (L маск). Бүх координат inclusive."""

    def __init__(self):
        self.m = Image.new("L", (LW, LH), 0)
        self.d = ImageDraw.Draw(self.m)

    def r(self, x0, y0, x1, y1):
        self.d.rectangle([x0 + PX, y0 + PY, x1 + PX, y1 + PY], fill=255)
        return self

    def s(self, x0, y0, x1, y1):            # толин тусгалаар хоёр тал
        self.r(x0, y0, x1, y1)
        self.r(CX2 - x1, y0, CX2 - x0, y1)
        return self

    def rows(self, rows):                    # [(y, hw)] — төвөөс тэгш хэмтэй
        for y, hw in rows:
            self.r(18 - hw, y, 17 + hw, y)
        return self

    def poly(self, pts):
        self.d.polygon([(x + PX, y + PY) for x, y in pts], fill=255)
        return self

    def ell(self, x0, y0, x1, y1):
        self.d.ellipse([x0 + PX, y0 + PY, x1 + PX, y1 + PY], fill=255)
        return self

    def sub(self, other):
        self.m = ImageChops.subtract(self.m, other.m if isinstance(other, Mask) else other)
        self.d = ImageDraw.Draw(self.m)
        return self

    def both(self, other):
        return ImageChops.multiply(self.m, other.m if isinstance(other, Mask) else other)


def _shift(m, dx, dy):
    out = Image.new("L", m.size, 0)
    out.paste(m, (dx, dy))
    return out


class Cv:
    def __init__(self):
        self.im = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))

    def fill(self, m, c):
        self.im.paste(Image.new("RGBA", (LW, LH), c), (0, 0), m.m if isinstance(m, Mask) else m)

    def paint(self, m, c, shade=True, hi=1.2, lo=0.8):
        """Үндсэн өнгө + зүүн/дээд ирмэгт гэрэл, баруун/доод ирмэгт сүүдэр (3 өнгө)."""
        mm = m.m if isinstance(m, Mask) else m
        self.fill(mm, c)
        if shade:
            low = ImageChops.subtract(mm, _shift(mm, -1, -1))
            top = ImageChops.subtract(ImageChops.subtract(mm, _shift(mm, 1, 1)), low)
            self.fill(top, _mix(c, (255, 255, 255), hi - 1) if hi > 1 else _sh(c, hi))
            self.fill(low, _sh(c, lo))

    def p(self, x, y, c):
        x, y = x + PX, y + PY
        if 0 <= x < LW and 0 <= y < LH:
            self.im.putpixel((x, y), c)

    def px(self, pts, c):
        for x, y in pts:
            self.p(x, y, c)

    def r(self, x0, y0, x1, y1, c):
        ImageDraw.Draw(self.im).rectangle([x0 + PX, y0 + PY, x1 + PX, y1 + PY], fill=c)

    def sr(self, x0, y0, x1, y1, c):          # толин тусгалтай тэгш өнцөгт
        self.r(x0, y0, x1, y1, c)
        self.r(CX2 - x1, y0, CX2 - x0, y1, c)

    def bitmap(self, x, y, rows, pal, mirror=False):
        for j, row in enumerate(rows):
            if mirror:
                row = row[::-1]
            for i, ch in enumerate(row):
                if ch in pal:
                    self.p(x + i, y + j, pal[ch])


# ---------------- үс ----------------
DOME = [(5, 4), (6, 7), (7, 9), (8, 11), (9, 11), (10, 11)]


def _hair(style, fem):
    """(back, front) маскууд. back = бие, нүүрний ард; front = нүүрний өмнө."""
    b, f = Mask(), Mask()
    st = style if style and style != "default" else ("long" if fem else "default")
    if st == "default":
        f.rows(DOME).s(8, 11, 14, 11).s(8, 12, 11, 12).s(8, 13, 9, 13)
        if fem:
            b.s(6, 10, 17, 36)
    elif st == "long":
        b.s(6, 9, 17, 44)
        f.rows(DOME).s(8, 11, 16, 11).s(8, 12, 13, 12).s(6, 11, 8, 40).s(8, 13, 9, 14)
    elif st == "buzz":
        f.rows([(6, 5), (7, 8), (8, 10), (9, 10)])
    elif st == "side":
        f.rows(DOME).r(8, 11, 22, 11).r(8, 12, 15, 12).r(8, 13, 11, 13).r(26, 11, 27, 13)
    elif st == "pigtails":
        f.rows(DOME).s(8, 11, 14, 11).s(8, 12, 11, 12)
        for y in range(12, 31):
            w = 5 if y < 24 else 4
            f.s(2, y, 1 + w, y)
        f.s(1, 29, 6, 31)
    elif st == "ponytail":
        f.rows(DOME).s(8, 11, 14, 11).s(8, 12, 11, 12)
        b.poly([(27, 8), (33, 10), (34, 20), (31, 34), (28, 30), (29, 20)])
    elif st == "mohawk":
        f.s(8, 9, 9, 10).r(15, 0, 20, 10).r(16, -1, 19, 0)
    elif st == "afro":
        b.rows([(2, 5), (3, 9), (4, 11), (5, 13), (6, 14)] + [(y, 15) for y in range(7, 16)] + [(16, 14), (17, 13), (18, 11), (19, 9)])
        f.rows([(5, 6), (6, 9), (7, 11), (8, 12), (9, 12), (10, 12)]).s(8, 11, 14, 11).s(8, 12, 10, 12)
    elif st == "bun":
        f.rows(DOME).s(8, 11, 14, 11).s(8, 12, 11, 12).rows([(0, 2), (1, 4), (2, 4), (3, 5), (4, 5), (5, 5), (6, 3)])
    elif st == "bob":
        b.s(6, 10, 17, 25)
        f.rows(DOME).s(8, 11, 14, 11).s(8, 12, 11, 12).s(6, 11, 8, 24).s(8, 22, 10, 24)
    elif st == "spiky":
        f.rows([(7, 9), (8, 11), (9, 11), (10, 11)]).s(8, 11, 14, 11)
        for i, x0 in enumerate(range(7, 28, 4)):
            f.poly([(x0, 8), (x0 + 2, 2 + (i % 2) * 2), (x0 + 4, 8)])
    elif st == "curly":
        f.rows(DOME).s(8, 11, 13, 11)
        for cx, cy in ((9, 7), (14, 5), (21, 5), (26, 7), (7, 12), (28, 12), (7, 16), (28, 16)):
            f.ell(cx - 2, cy - 2, cx + 2, cy + 2)
    elif st == "bald":
        pass
    elif st == "middle":
        b.s(7, 10, 17, 28)
        f.rows(DOME).s(8, 11, 16, 11).s(8, 12, 13, 12).s(7, 11, 9, 26)
    elif st == "braids":
        f.rows(DOME).s(8, 11, 14, 11).s(8, 12, 11, 12)
        for y in range(12, 45):
            f.s(2, y, 5, y)
    elif st == "undercut":
        f.rows([(3, 4), (4, 7), (5, 9), (6, 9), (7, 9), (8, 10), (9, 10)]).s(8, 10, 9, 12)
    elif st == "bangs":
        b.s(7, 9, 17, 32)
        f.rows(DOME).r(8, 11, 27, 12).s(7, 11, 9, 30)
    else:
        f.rows(DOME).s(8, 11, 14, 11)
    return b, f


def _hat(kind):
    m, band = Mask(), Mask()
    if kind == "cap":
        m.rows([(4, 5), (5, 8), (6, 10), (7, 11), (8, 11), (9, 11), (10, 11)]).r(8, 11, 31, 12)
    elif kind == "beanie":
        m.rows([(4, 5), (5, 8), (6, 10), (7, 11), (8, 11), (9, 11), (10, 11), (11, 11)]).ell(15, 0, 20, 5)
        band.rows([(10, 11), (11, 11)])
    elif kind == "bucket":
        m.rows([(5, 6), (6, 9), (7, 10), (8, 10), (9, 10)]).rows([(10, 14), (11, 14)])
    elif kind == "fedora":
        m.rows([(3, 6), (4, 8), (5, 8), (6, 8), (7, 8), (8, 8), (9, 8)]).rows([(10, 14), (11, 14)])
        band.rows([(8, 8), (9, 8)])
    elif kind == "tophat":
        m.rows([(y, 7) for y in range(0, 10)]).rows([(10, 12), (11, 12)])
        band.rows([(8, 7), (9, 7)])
    elif kind == "mongolhat":
        m.rows([(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12)])
        band.rows([(10, 11), (11, 12)])
    return m, band


# ---------------- нүүр ----------------
EYE = ["KKKK", "DHDD", "IIII", "IIIL", ".LL."]


def _eye(cv, x, y, iris, mirror, lash, dead):
    if dead:
        k = (30, 22, 34, 255)
        cv.px([(x, y + 1), (x + 3, y + 1), (x + 1, y + 2), (x + 2, y + 2), (x, y + 3), (x + 3, y + 3)], k)
        return
    pal = {"K": (28, 20, 34, 255), "D": _sh(iris, 0.55), "I": iris, "L": _mix(iris, (255, 255, 255), 0.45), "H": (255, 255, 255, 255)}
    cv.bitmap(x, y, EYE, pal, mirror)
    if lash:   # гадна буланд сормуус
        cv.p(x - 1 if not mirror else x + 4, y, pal["K"])
        cv.p(x - 1 if not mirror else x + 4, y - 1, pal["K"])


def _face(cv, g, fem, skin, hair_c, mk, dead):
    mk = mk or {}
    sk_sh = _sh(skin, 0.82)
    iris = _rgb(IRIS)
    extra = mk.get("extra") or []
    lash = fem or "lashes" in extra
    # хөмсөг
    br = _sh(hair_c, 0.7)
    if hair_c == _rgb("#f3f4f6") or sum(hair_c[:3]) > 600:
        br = _sh(hair_c, 0.6)
    for x0 in (11, 21):
        cv.r(x0, 13, x0 + 3, 13, br)
    if not fem:
        cv.r(11, 12, 14, 12, br)
        cv.r(21, 12, 24, 12, br)
    # нүд
    if mk.get("eyes") and not dead:
        c = _rgb(g["MAKEUP_HEX"]["eyes"][mk["eyes"]])
        cv.r(10, 14, 15, 14, c)
        cv.r(20, 14, 25, 14, c)
    _eye(cv, 11, 15, iris, False, lash, dead)
    _eye(cv, 21, 15, iris, True, lash, dead)
    if "liner" in extra:
        cv.p(10, 15, (28, 20, 34, 255)); cv.p(25, 15, (28, 20, 34, 255))
    # хамар
    cv.p(18, 21, sk_sh)
    # ам
    if mk.get("lips"):
        lc = _rgb(g["MAKEUP_HEX"]["lips"][mk["lips"]])
        cv.r(16, 23, 19, 23, lc)
        cv.r(17, 24, 18, 24, _sh(lc, 0.8))
    elif dead:
        cv.r(16, 23, 19, 23, (60, 30, 30, 255))
    else:
        mc = (176, 84, 84, 255) if not fem else (200, 96, 106, 255)
        cv.r(17, 23, 18, 23, mc)
        cv.p(16, 22, _sh(mc, 1.1)); cv.p(19, 22, _sh(mc, 1.1))
    # хацар, сорви, тэмдэг
    if mk.get("blush"):
        bc = _mix(skin, _rgb(g["MAKEUP_HEX"]["blush"][mk["blush"]]), 0.7)
        cv.r(9, 20, 10, 21, bc); cv.r(25, 20, 26, 21, bc)
    if "freckles" in extra:
        fc = _sh(skin, 0.68)
        cv.px([(10, 19), (12, 20), (13, 19), (22, 19), (23, 20), (25, 19), (11, 21), (24, 21)], fc)
    if "mole" in extra:
        cv.p(24, 23, (40, 24, 20, 255))
    if "star" in extra:
        cv.p(26, 17, (255, 236, 120, 255)); cv.p(26, 16, (255, 255, 255, 255)); cv.p(25, 17, (255, 236, 120, 255))
    if "warpaint" in extra:
        red = (200, 30, 40, 255)
        cv.r(8, 19, 11, 19, red); cv.r(8, 21, 11, 21, red); cv.r(24, 19, 27, 19, red); cv.r(24, 21, 27, 21, red)
    if "tears" in extra:
        cv.p(12, 20, (120, 200, 255, 255)); cv.p(12, 21, (190, 230, 255, 255)); cv.p(23, 20, (120, 200, 255, 255))


# ---------------- бие, хувцас ----------------
def _torso(fem):
    m = Mask()
    if fem:
        m.rows([(29, 7), (30, 7), (31, 6), (32, 6), (33, 6), (34, 5), (35, 5), (36, 5), (37, 5), (38, 6), (39, 6), (40, 7), (41, 7), (42, 7)])
    else:
        m.rows([(29, 8), (30, 8)] + [(y, 7) for y in range(31, 43)])
    return m


def _legs(fem, side):
    m = Mask()
    x0, x1 = (14, 16) if fem else (13, 16)
    if side == 0:
        m.r(x0, 43, x1, 51)
    else:
        m.r(CX2 - x1, 43, CX2 - x0, 51)
    return m


def character(frame, gender, skin_hex, outfit, dead=False, view="down"):
    """Нэг кадрын дүр: RGBA (LW x LH). Тэг тал нь x=17|18."""
    from sprite import MAKEUP_HEX
    g = {"MAKEUP_HEX": MAKEUP_HEX}
    outfit = outfit or {}
    fem = gender == "female"
    skin = _rgb(skin_hex or "#e8be98")
    sk_hi, sk_sh, sk_dp = _mix(skin, (255, 255, 255), 0.22), _sh(skin, 0.84), _sh(skin, 0.66)
    hs, hcol = outfit.get("hair", (None, None))
    hair_c = _rgb(hcol) if isinstance(hcol, str) else _rgb(HAIR["female" if fem else "male"])
    top_style, top_c = outfit.get("top", DEFAULT_OUTFIT["top"])
    bot_style, bot_c = outfit.get("bottom", DEFAULT_OUTFIT["bottom"])
    sh_style, sh_c = outfit.get("shoes", DEFAULT_OUTFIT["shoes"])
    top_c, bot_c, sh_c = _col(top_c, (156, 163, 175, 255)), _col(bot_c, (55, 65, 81, 255)), _col(sh_c, (229, 231, 235, 255))
    swing = {0: (1, -1), 1: (0, 0), 2: (-1, 1), 3: (0, 0)}[frame % 4] if not dead else (0, 0)
    lift = (1 if frame % 4 == 0 else 0, 1 if frame % 4 == 2 else 0) if not dead else (0, 0)
    cv = Cv()
    back, front = _hair(hs, fem)

    # --- ард үс ---
    cv.paint(back, _sh(hair_c, 0.92))
    # --- хөл ---
    long_bot = bot_style in ("pants", "jeans")
    for side in (0, 1):
        lg = _legs(fem, side)
        dy = -lift[side]
        leg = Mask(); leg.m = _shift(lg.m, 0, dy)
        cv.paint(leg, skin)
        if long_bot or (bot_style == "shorts"):
            end = 51 if long_bot else 47
            cm = Mask(); cm.m = ImageChops.multiply(leg.m, Mask().r(0, 0, LW - 1, end + dy).m)
            cv.paint(cm, bot_c)
            if bot_style == "jeans":
                cv.r(13 if side == 0 else 19, 47 + dy, 16 if side == 0 else 22, 47 + dy, _sh(bot_c, 1.25))
        # гутал
        sx0 = (12 if side == 0 else 19) if not fem else (13 if side == 0 else 19)
        sx1 = sx0 + (4 if not fem else 3) + 1
        by = 51 + dy
        shm = Mask()
        if sh_style in ("boot", "mongolboot"):
            shm.r(sx0 - (0 if side else 1), by - 4, sx1 + (1 if side else 0), by + 4)
        elif sh_style == "sandal":
            shm.r(sx0, by + 2, sx1, by + 3)
        else:
            shm.r(sx0 - (0 if side else 1), by + 1, sx1 + (1 if side else 0), by + 4)
        if sh_style == "sandal":
            cv.paint(Mask().r(sx0, by, sx1 - 1, by + 2), skin)
        cv.paint(shm, _sh(sh_c, 0.85) if sh_style == "dress" else sh_c)
        sole = Mask(); sole.m = ImageChops.multiply(shm.m, Mask().r(0, by + 4, LW - 1, by + 4).m)
        cv.fill(sole, (245, 245, 250, 255) if sum(sh_c[:3]) < 560 and sh_style == "sneaker" else _sh(sh_c, 0.55))
        if sh_style == "mongolboot":
            cv.r(sx0 - (0 if side else 1), by - 1, sx1 + (1 if side else 0), by - 1, (250, 204, 21, 255))
            cv.p(sx0 - 1 if side == 0 else sx1 + 1, by + 3, sh_c)
    # --- өмд/банзал/шорт: бэлхүүс ---
    torso = _torso(fem)
    waist = Mask().r(0, 41, LW - 1, 43)
    if bot_style == "skirt":
        sk = Mask().rows([(41, 7), (42, 7), (43, 8), (44, 8), (45, 9), (46, 9), (47, 10)])
        cv.paint(sk, bot_c)
        cv.r(9, 47, 26, 47, _sh(bot_c, 0.72))
    else:
        wm = Mask(); wm.m = ImageChops.multiply(torso.m, waist.m)
        cv.paint(wm, bot_c)
        cv.r(11, 41, 24, 41, _sh(bot_c, 0.7)) if not fem else cv.r(12, 41, 23, 41, _sh(bot_c, 0.7))
    # --- гар (хөдөлгөөнтэй) ---
    sleeve_long = top_style in ("hoodie", "shirt", "jacket", "sweater", "coat", "deel", "suit")
    sleeveless = top_style == "dress"
    aw = 2 if fem else 3
    for side in (0, 1):
        ax0 = (8 if fem else 7) if side == 0 else CX2 - (9 if fem else 9)
        ax1 = ax0 + aw - 1
        dy = swing[side]
        arm = Mask().r(ax0, 30 + dy, ax1, 40 + dy)
        hand = Mask().r(ax0, 41 + dy, ax1, 43 + dy)
        cv.paint(arm, skin)
        cv.paint(hand, skin)
        cv.r(ax0, 43 + dy, ax1, 43 + dy, sk_sh)
        if not sleeveless:
            ey = 40 if sleeve_long else 34
            sm = Mask().r(ax0, 30 + dy, ax1, ey + dy)
            cv.paint(sm, top_c)
            cv.r(ax0, ey + dy, ax1, ey + dy, _sh(top_c, 0.72))
            if top_style == "sweater":
                for yy in range(32, ey, 3):
                    cv.r(ax0, yy + dy, ax1, yy + dy, _sh(top_c, 0.85))
        if sleeve_long and top_style == "suit":
            cv.r(ax0, 40 + dy, ax1, 40 + dy, (245, 245, 250, 255))
    # --- бие/топ ---
    hem = {"tee": 40, "hoodie": 40, "shirt": 40, "sweater": 40, "jacket": 41, "suit": 41, "coat": 48, "deel": 49, "dress": 47}.get(top_style, 40)
    tm = Mask()
    if top_style in ("coat", "deel"):
        tm.m = torso.m.copy()
        for y in range(43, hem + 1):
            hw = 7 + (y - 42) // 3 if top_style == "coat" else 7 + (y - 42) // 2
            tm.r(18 - hw, y, 17 + hw, y)
        tm.m = ImageChops.multiply(tm.m, Mask().r(0, 0, LW - 1, hem).m)
    elif top_style == "dress":
        tm.m = torso.m.copy()
        for y in range(38, hem + 1):
            hw = 6 + (y - 38) * 4 // 9
            tm.r(18 - hw, y, 17 + hw, y)
    else:
        tm.m = ImageChops.multiply(torso.m, Mask().r(0, 0, LW - 1, hem).m)
    cv.paint(tm, top_c)
    cv.r(12, hem, 23, hem, _sh(top_c, 0.72)) if hem <= 42 else cv.r(18 - (7 + (hem - 42) // 3), hem, 17 + (7 + (hem - 42) // 3), hem, _sh(top_c, 0.7))
    # хүзүүний нүх
    neck_open = {"tee": 3, "hoodie": 2, "shirt": 2, "jacket": 2, "sweater": 2, "coat": 2, "deel": 2, "suit": 2, "dress": 4}.get(top_style, 3)
    cv.r(18 - neck_open, 29, 17 + neck_open, 29, skin)
    cv.r(18 - neck_open + 1, 30, 17 + neck_open - 1, 30, skin) if neck_open >= 3 else None
    # хувцасны дэлгэрэнгүй
    if top_style == "hoodie":
        cv.sr(10, 29, 13, 30, _sh(top_c, 0.78))
        cv.px([(16, 32), (16, 33), (19, 32), (19, 33)], (240, 240, 240, 255))
        cv.r(13, 37, 22, 40, _sh(top_c, 0.86)); cv.r(13, 37, 22, 37, _sh(top_c, 0.7))
    elif top_style == "shirt":
        cv.sr(14, 29, 16, 31, (245, 245, 245, 255))
        cv.r(17, 31, 18, 40, _sh(top_c, 0.72))
        for yy in (33, 36, 39):
            cv.p(17, yy, (240, 240, 240, 255))
    elif top_style == "jacket":
        cv.r(17, 31, 18, 41, _sh(top_c, 1.5) if sum(top_c[:3]) < 450 else _sh(top_c, 0.62))
        cv.sr(12, 29, 14, 30, _sh(top_c, 0.7))
        cv.sr(11, 38, 14, 38, _sh(top_c, 0.7))
    elif top_style == "sweater":
        cv.r(12 if not fem else 13, 39, 23 if not fem else 22, 40, _sh(top_c, 0.84))
        for yy in range(32, 38, 2):
            for xx in range(12, 24, 2):
                cv.p(xx, yy, _sh(top_c, 0.9))
    elif top_style == "coat":
        cv.r(17, 31, 17, hem, _sh(top_c, 0.5))
        for yy in (33, 37, 41, 45):
            cv.p(14, yy, (230, 230, 230, 255)); cv.p(21, yy, (230, 230, 230, 255))
        cv.sr(13, 29, 15, 31, _sh(top_c, 0.72))
    elif top_style == "deel":
        gold = (250, 204, 21, 255)
        for k in range(9):
            cv.p(15 + k // 2 + 1, 29 + k, gold); cv.p(16 + k // 2 + 1, 29 + k, gold)
        cv.r(10, 37, 25, 38, gold)
        cv.r(10, hem, 25 + (hem - 42) // 2, hem, gold)
        cv.r(22, 39, 23, 43, _sh(gold, 0.85))
    elif top_style == "suit":
        cv.r(16, 29, 19, 37, (245, 245, 250, 255))
        cv.r(17, 30, 18, 37, (200, 30, 40, 255))
        cv.sr(13, 30, 15, 37, _sh(top_c, 0.66))
        cv.sr(11, 40, 14, 41, _sh(top_c, 0.66))
    elif top_style == "dress":
        cv.r(11, 36, 24, 36, _sh(top_c, 0.72))
        for xx in (12, 16, 20, 24):
            cv.r(xx, 40, xx, 46, _sh(top_c, 0.9))
        cv.sr(12, 29, 13, 29, skin)
    # --- хүзүү ---
    nm = Mask().r(16, 27, 19, 28)
    cv.paint(nm, sk_sh, shade=False)
    # --- толгой ---
    head = Mask().rows(HEAD)
    ears = Mask().s(7, 15, 7, 18)
    cv.paint(ears, skin, shade=False)
    cv.paint(head, skin, hi=1.18, lo=0.82)
    cv.r(18 - 3, 26, 17 + 3, 26, sk_sh)                         # эрүү
    cv.sr(7, 16, 7, 17, sk_sh)                                    # чихний дотор
    # --- нүүр ---
    _face(cv, g, fem, skin, hair_c, outfit.get("makeup") or {}, dead)
    # --- үс (нүүрний өмнө) ---
    if front.m.getbbox():
        hl = _mix(hair_c, (255, 255, 255), 0.22)
        cv.paint(front, hair_c, shade=True, hi=1.0, lo=0.78)
        if hs not in ("bald", "buzz"):
            sheen = ImageChops.multiply(ImageChops.subtract(front.m, _shift(front.m, 0, 1)), Mask().r(0, 0, LW - 1, 8).m)
            cv.fill(sheen, hl)
    # --- сэлбэг ---
    ac_style, ac_c = outfit.get("acc", (None, None))
    if ac_style:
        ac = _col(ac_c, (20, 20, 20, 255))
        if ac_style == "glasses":
            for x0 in (10, 20):
                for (a, b, c, d) in ((x0, 14, x0 + 5, 14), (x0, 20, x0 + 5, 20), (x0, 14, x0, 20), (x0 + 5, 14, x0 + 5, 20)):
                    cv.r(a, b, c, d, ac)
            cv.r(16, 16, 19, 16, ac)
        elif ac_style == "necklace":
            cv.r(14, 29, 21, 29, ac); cv.px([(15, 30), (20, 30), (17, 31), (18, 31)], ac); cv.p(17, 32, (255, 230, 120, 255)); cv.p(18, 32, (255, 230, 120, 255))
        elif ac_style == "scarf":
            cv.r(11, 27, 24, 30, ac); cv.r(11, 27, 24, 27, _sh(ac, 1.3)); cv.r(19, 31, 22, 38, ac)
        elif ac_style == "belt":
            cv.r(11, 40, 24, 41, ac); cv.r(17, 40, 18, 41, (250, 204, 21, 255))
        elif ac_style == "watch":
            cv.r(CX2 - 9, 40 + swing[1], CX2 - 7, 41 + swing[1], ac); cv.p(CX2 - 8, 40 + swing[1], (255, 255, 255, 255))
        elif ac_style == "bag":
            cv.px([(x, 30 + (x - 12) * 10 // 12) for x in range(12, 25)], _sh(ac, 0.8)); cv.r(5, 39, 11, 45, ac); cv.r(5, 39, 11, 39, _sh(ac, 1.3))
    # --- малгай ---
    hat_style, hat_c = outfit.get("hat", (None, None))
    if hat_style:
        hc = _col(hat_c, (60, 60, 60, 255))
        hm, band = _hat(hat_style)
        cv.paint(hm, hc, shade=True, hi=1.25, lo=0.78)
        if band.m.getbbox():
            bc = (30, 30, 30, 255) if hat_style == "fedora" else (220, 38, 38, 255) if hat_style == "tophat" else _sh(hc, 0.72)
            if hat_style == "mongolhat":
                bc = (250, 204, 21, 255)
            cv.fill(band, bc)
        if hat_style == "mongolhat":
            cv.r(16, 0, 19, 1, (220, 38, 38, 255)); cv.r(17, -1, 18, -1, (250, 204, 21, 255))
        if hat_style == "beanie":
            cv.ell_ = None
    # --- outline ---
    im = cv.im
    if frame % 4 in (1, 3) and not dead:
        im = ImageChops.offset(im, 0, -1)                        # алхахад бие дээшилнэ
    im = _outline(im)
    if dead:
        grey = im.convert("LA").convert("RGBA")
        grey.putalpha(im.split()[3])
        im = grey
        d = ImageDraw.Draw(im)
        d.ellipse([11 + PX, PY - 2, 24 + PX, PY + 4], outline=(255, 246, 170, 255))
    return im


def _outline(im):
    px = im.load()
    out = im.copy()
    po = out.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            if px[x, y][3]:
                continue
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3]:
                    c = px[nx, ny]
                    po[x, y] = (max(22, int(c[0] * 0.34)), max(16, int(c[1] * 0.3)), max(26, int(c[2] * 0.34)), 255)
                    break
    return out
