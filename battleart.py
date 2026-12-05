"""Амьтдын тулааны хөдөлгөөнт GIF (1000x500): 1-1 болон баг (3-4 слот) тулаан.
Фонт шаардахгүй: тоо, үсгийг pix.GLYPHS-аар зурна. HP зурвас, баг доорх цэгүүд, хохирол, эдгээлт гэх мэт."""
import functools
import io
import math

from PIL import Image, ImageDraw

import monsterart
import petdata
from pix import GLYPHS

W, H = 1000, 500
SPR = 330
MAX_FRAMES = 150
RANK_COL = [(120, 120, 134), (190, 190, 200), (170, 120, 80), (90, 200, 110), (90, 150, 240), (170, 100, 230), (250, 150, 60),
            (240, 70, 80), (255, 215, 70), (120, 240, 255), (90, 200, 255), (255, 190, 60), (255, 120, 200)]


@functools.lru_cache(maxsize=256)
def _spr(key: str, frame: int, flip: bool):
    im = monsterart.render_small(key, frame).resize((SPR, SPR), Image.NEAREST)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def human_frames(gender, skin_hex, outfit, size=SPR):
    """Тоглогчийн дүрийг (profile-ийн дүр) тулааны спрайт хэмжээнд 4 фрэймээр бэлдэнэ. Copycat тэр хүн болж хувирахад хэрэглэнэ."""
    import sprite
    out = []
    for f in range(4):
        ch = sprite._character(f, gender or "male", skin_hex or "#e8be98", outfit or {}, False)
        k = max(1, size // ch.height)
        big = ch.resize((ch.width * k, ch.height * k), Image.NEAREST)
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        canvas.paste(big, ((size - big.width) // 2, size - big.height), big)
        out.append(canvas)
    return out


def _silhouette(spr, col=(255, 255, 255), amt=.85):
    px = Image.new("RGBA", spr.size, col + (255,))
    px.putalpha(spr.getchannel("A"))
    return Image.blend(spr, px, amt)


def _bg():
    im = Image.new("RGB", (W, H), (34, 38, 70))
    d = ImageDraw.Draw(im)
    for y in range(0, 300, 6):
        c = 34 + y // 14
        d.line([(0, y), (W, y)], fill=(c, c + 4, c + 36))
    d.rectangle([0, 400, W, H], fill=(60, 88, 70))
    d.rectangle([0, 400, W, 408], fill=(84, 120, 92))
    for x in range(0, W, 40):
        d.line([(x, 408), (x - 60, H)], fill=(52, 76, 62))
    return im


_BG = None


def _txt(d, x, y, s, c, sc=3, shadow=(10, 8, 20)):
    for i, ch in enumerate(s.upper()):
        g = GLYPHS.get(ch, GLYPHS["?"])
        for ry, row in enumerate(g):
            for rx, v in enumerate(row):
                if v == "#":
                    px, py = x + (i * 4 + rx) * sc, y + ry * sc
                    if shadow:
                        d.rectangle([px + sc // 2, py + sc // 2, px + sc // 2 + sc - 1, py + sc // 2 + sc - 1], fill=shadow)
                    d.rectangle([px, py, px + sc - 1, py + sc - 1], fill=c)


def _tw(s, sc):
    return len(s) * 4 * sc - sc


def _bar(d, x, y, w, frac, left=True):
    d.rectangle([x - 4, y - 4, x + w + 4, y + 22], fill=(18, 14, 28))
    d.rectangle([x, y, x + w, y + 18], fill=(70, 30, 40))
    f = max(0.0, min(1.0, frac))
    col = (80, 220, 110) if f > .5 else (240, 200, 60) if f > .2 else (235, 70, 70)
    ww = int(w * f)
    if ww:
        xs = x if left else x + w - ww
        d.rectangle([xs, y, xs + ww, y + 18], fill=col)


def _star(d, x, y, r, c):
    d.polygon([(x, y - r), (x + r * .3, y - r * .3), (x + r, y), (x + r * .3, y + r * .3), (x, y + r), (x - r * .3, y + r * .3),
               (x - r, y), (x - r * .3, y - r * .3)], fill=c)


def battle_gif(info: dict, log: list, winner: int, ms: int = 140, humans=None) -> bytes:
    """info: simulate_team-ийн info. log: simulate_team-ийн лог. humans: [A-н дүр, B-н дүр] (human_frames, байхгүй бол None) —
    Copycat тоглогчийн амьтантай тулбал тэр тоглогчийн дүр болж хувирна."""
    global _BG
    if _BG is None:
        _BG = _bg()
    keys, maxhp, levels, ranks = info["keys"], info["maxhp"], info["levels"], info["ranks"]
    n = [len(keys[0]), len(keys[1])]
    pos = [(40, 78), (W - 40 - SPR, 78)]
    hp = [list(maxhp[0]), list(maxhp[1])]
    act = [0, 0]
    humans = humans or [None, None]
    disp = [list(keys[0]), list(keys[1])]    # дэлгэцэнд харагдах дүр (Copycat хувирахад солигдоно)
    frames = []
    k_hit = 5 if len(log) * 5 + 24 <= MAX_FRAMES else 2

    def draw(tick, off=(0, 0), hit=None, flash=False, dead=None, crown=None, burst=None, popup=None, aura=None, enter=None, tint=None):
        im = _BG.copy()
        d = ImageDraw.Draw(im)
        for i in (0, 1):
            x, y = pos[i]
            bob = round(math.sin((tick + i * 2) / 1.5) * 4)
            dx = off[0] if off[1] == i else 0
            cur = disp[i][act[i]]
            spr = humans[cur[1]][tick % 4] if isinstance(cur, tuple) else _spr(cur, tick % 6, i == 1)
            if dead == i:
                spr = spr.copy()
                spr.putalpha(spr.getchannel("A").point(lambda v: v // 3))
                y += 60
            if enter == i:
                dx += -160 if i == 0 else 160
            if tint and tint[0] == i:
                spr = _silhouette(spr, amt=tint[1])
            if hit == i and flash:
                px = Image.new("RGBA", spr.size, (255, 255, 255, 255))
                px.putalpha(spr.getchannel("A"))
                spr = Image.blend(spr, px, .7)
                dx += 10 if i == 1 else -10
            if aura and aura[0] == i:
                ac = aura[1]
                cx, cy = x + SPR // 2 + dx, y + SPR // 2 + bob
                for k in range(6):
                    a = k / 6 * 2 * math.pi + tick * .6
                    _star(d, cx + math.cos(a) * 150, cy + math.sin(a) * 120, 11, ac)
            im.paste(spr, (x + dx, y + bob), spr)
        # HP зурвас, түвшин, зэрэглэл
        for i in (0, 1):
            bx = 30 if i == 0 else W - 430
            mh = maxhp[i][act[i]]
            _bar(d, bx, 14, 400, hp[i][act[i]] / mh, i == 0)
            lv, rk = levels[i][act[i]], ranks[i][act[i]]
            tag = f"LV{lv}"
            rt = petdata.rank_name(rk)
            if i == 0:
                _txt(d, bx, 44, tag, (255, 255, 255), 3)
                _txt(d, bx + _tw(tag, 3) + 16, 44, rt, RANK_COL[rk], 3)
            else:
                _txt(d, bx + 400 - _tw(tag, 3), 44, tag, (255, 255, 255), 3)
                _txt(d, bx + 400 - _tw(tag, 3) - 16 - _tw(rt, 3), 44, rt, RANK_COL[rk], 3)
            # багийн цэгүүд
            if n[i] > 1:
                for j in range(n[i]):
                    cx = (40 + j * 34) if i == 0 else (W - 40 - j * 34)
                    col = (80, 220, 110) if hp[i][j] > 0 else (90, 90, 100)
                    d.ellipse([cx - 11, 462, cx + 11, 484], fill=col, outline=(255, 255, 255) if j == act[i] else (20, 16, 30), width=3)
        if burst is not None:
            bx, by = pos[burst][0] + SPR // 2, pos[burst][1] + SPR // 2
            for k in range(8):
                a = k / 8 * 2 * math.pi + tick
                _star(d, bx + math.cos(a) * 90, by + math.sin(a) * 90, 14, (255, 230, 90))
        if popup:
            who, text, col = popup
            cx = pos[who][0] + SPR // 2
            sc = 6
            _txt(d, cx - _tw(text, sc) // 2, 120 - (tick % 3) * 4, text, col, sc)
        if crown is not None:
            cx = pos[crown][0] + SPR // 2
            d.polygon([(cx - 40, 66), (cx - 40, 26), (cx - 20, 50), (cx, 14), (cx + 20, 50), (cx + 40, 26), (cx + 40, 66)], fill=(246, 196, 62))
            _star(d, cx, 140, 20, (255, 255, 255))
        return im

    t = 0
    for _ in range(4):                           # танилцуулга
        frames.append(draw(t)); t += 1
    for e in log:
        a = e["att"]; b = 1 - a
        direction = 1 if a == 0 else -1
        act[0], act[1] = e["act"]
        kind = e["kind"]
        th = e["team_hp"]
        if kind == "transform":
            old = disp[a][act[a]]
            for _ in range(2):                          # хуучин дүр цагаан дүрс болж эргэлдэнэ
                frames.append(draw(t, aura=(a, (125, 255, 176)), tint=(a, .85))); t += 1
            fs = e.get("foe_side", b)
            disp[a][act[a]] = ("human", fs) if humans[fs] else e["into"]
            for _ in range(2):                          # шинэ дүр цагаанаас гарч ирнэ
                frames.append(draw(t, aura=(a, (125, 255, 176)), tint=(a, .6))); t += 1
            frames.append(draw(t, popup=(a, "COPY", (125, 255, 176)))); t += 1
            continue
        if kind == "skip":
            frames.append(draw(t, aura=(a, (255, 230, 90)))); t += 1
        elif kind in ("heal", "guard", "boost"):
            col = {"heal": (110, 240, 140), "guard": (120, 190, 255), "boost": (255, 120, 90)}[kind]
            pop = (a, f"+{e['heal']}", (110, 240, 140)) if kind == "heal" else None
            hp[a] = list(th[a])
            for _ in range(max(1, k_hit - 2)):
                frames.append(draw(t, aura=(a, col), popup=pop)); t += 1
        else:
            lunge = (40, 110, 150) if k_hit >= 5 else (150,)
            for dx in lunge:                     # довтолгоо: урагшлах
                frames.append(draw(t, (dx * direction, a))); t += 1
            hp[0], hp[1] = list(th[0]), list(th[1])
            if e["miss"]:
                pop = (b, "BLOCK" if e.get("blocked") else "DODGE" if e.get("note") in ("dodge", "foresight") else "MISS", (230, 230, 240))
            else:
                pop = (b, f"-{e['dmg']}", (255, 90, 90) if not e["crit"] else (255, 220, 60))
            for fl in ((True, False, True) if k_hit >= 5 else (True,)):   # цохилт
                frames.append(draw(t, (110 * direction, a), hit=b, flash=fl and not e["miss"], popup=pop,
                                   burst=b if (e["eff"] > 1 or e["crit"]) and not e["miss"] else None)); t += 1
            if k_hit >= 5:
                for dx in (60, 20):              # буцах
                    frames.append(draw(t, (dx * direction, a))); t += 1
            if kind == "stun" and not e["miss"]:
                frames.append(draw(t, aura=(b, (255, 235, 90)))); t += 1
            if e["heal"] and kind == "drain":
                frames.append(draw(t, aura=(a, (110, 240, 140)))); t += 1
        if e["ko"]:
            for _ in range(2):
                frames.append(draw(t, dead=b)); t += 1
            nxt = [j for j in range(n[b]) if hp[b][j] > 0]
            if nxt:
                act[b] = nxt[0]
                for _ in range(2):
                    frames.append(draw(t, enter=b)); t += 1
                frames.append(draw(t)); t += 1
    loser = 1 - winner
    for _ in range(3):
        frames.append(draw(t, dead=loser)); t += 1
    for _ in range(6):
        frames.append(draw(t, dead=loser, crown=winner)); t += 1
    # нийтлэг palette: фреймүүдийн жишээ + бүх спрайт
    sw = Image.new("RGB", (W, H + 220), (0, 0, 0))
    step = max(1, len(frames) // 15)
    picks = frames[::step][:15] + [frames[-1]]
    for n_, f in enumerate(picks):
        sw.paste(f.resize((250, 125), Image.NEAREST), ((n_ % 4) * 250, (n_ // 4) * 125))
    seen = []
    for i in (0, 1):
        for k in keys[i]:
            if k not in seen:
                seen.append(k)
    for hf in humans:
        if hf:
            seen.append(hf[0])
    for n_, k in enumerate(seen[:16]):
        s = (k if isinstance(k, Image.Image) else _spr(k, 0, False)).resize((100, 100), Image.NEAREST)
        sw.paste(s.convert("RGB"), ((n_ % 10) * 100, H + (n_ // 10) * 100), s.getchannel("A"))
    pal = sw.quantize(colors=112, method=Image.MEDIANCUT, dither=Image.NONE)
    out = [f.quantize(palette=pal, dither=Image.NONE) for f in frames]
    buf = io.BytesIO()
    out[0].save(buf, "GIF", save_all=True, append_images=out[1:], duration=[ms] * (len(out) - 1) + [3000], loop=0, disposal=1)
    return buf.getvalue()


def scene_png(left: dict, right: dict, note: str = "") -> bytes:
    """Газрын зураг дээрх барих тулааны зураг (1000x440). left/right: {key, level, rank, hp, maxhp}. Бичиггүй: тоо, үсэг pix.GLYPHS-аар."""
    global _BG
    if _BG is None:
        _BG = _bg()
    im = _BG.copy().crop((0, 0, W, 440))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 400, W, 440], fill=(60, 88, 70))
    for i, side in enumerate((left, right)):
        spr = _spr(side["key"], 0, i == 1)
        x = 40 if i == 0 else W - 40 - SPR
        if side["hp"] <= 0:
            spr = spr.copy()
            spr.putalpha(spr.getchannel("A").point(lambda v: v // 3))
        im.paste(spr, (x, 66), spr)
        bx = 30 if i == 0 else W - 430
        _bar(d, bx, 14, 400, side["hp"] / max(1, side["maxhp"]), i == 0)
        tag, rt = f"LV{side['level']}", petdata.rank_name(side["rank"])
        if i == 0:
            _txt(d, bx, 44, tag, (255, 255, 255), 3)
            _txt(d, bx + _tw(tag, 3) + 16, 44, rt, RANK_COL[side["rank"]], 3)
        else:
            _txt(d, bx + 400 - _tw(tag, 3), 44, tag, (255, 255, 255), 3)
            _txt(d, bx + 400 - _tw(tag, 3) - 16 - _tw(rt, 3), 44, rt, RANK_COL[side["rank"]], 3)
    buf = io.BytesIO()
    im.quantize(colors=96, method=Image.MEDIANCUT, dither=Image.NONE).save(buf, "PNG", optimize=True)
    return buf.getvalue()


def morph_gif(from_key: str, to, ms: int = 120) -> bytes:
    """Copycat-ийн хувирлын GIF. to: амьтны form key эсвэл human_frames() (хүн болох)."""
    global _BG
    if _BG is None:
        _BG = _bg()
    pairs = []

    def look(src, tick, flip=False):
        return src[tick % 4] if isinstance(src, list) else _spr(src, tick % 6, flip)

    frames = []
    t = 0
    for phase, n in (("a", 6), ("m", 8), ("b", 10)):
        for _ in range(n):
            im = _BG.copy()
            d = ImageDraw.Draw(im)
            src = from_key if phase == "a" else to
            if phase == "m":
                src = from_key if t % 8 < 4 else to          # хурдан солигдож мөрдөнө
            spr = look(src, t)
            if phase == "m":
                spr = _silhouette(spr, amt=.5 + .4 * math.sin(t))
            x, y = (W - SPR) // 2, 100 + round(math.sin(t / 1.5) * 4)
            if phase == "m":
                for k in range(10):
                    ang = k / 10 * 2 * math.pi + t * .7
                    _star(d, W // 2 + math.cos(ang) * 190, 260 + math.sin(ang) * 130, 12, (125, 255, 176))
            im.paste(spr, (x, y), spr)
            frames.append(im)
            t += 1
    sw = Image.new("RGB", (W, H), (0, 0, 0))
    for n_, f in enumerate(frames[::4][:8]):
        sw.paste(f.resize((250, 125), Image.NEAREST), ((n_ % 4) * 250, (n_ // 4) * 125))
    pal = sw.quantize(colors=112, method=Image.MEDIANCUT, dither=Image.NONE)
    out = [f.quantize(palette=pal, dither=Image.NONE) for f in frames]
    buf = io.BytesIO()
    out[0].save(buf, "GIF", save_all=True, append_images=out[1:], duration=[ms] * (len(out) - 1) + [2500], loop=0, disposal=1)
    return buf.getvalue()
