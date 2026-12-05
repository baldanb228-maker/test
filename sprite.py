"""Дүрийн өгөгдөл (үс, будалт), сцен/preview зурах. Дүрийг өөрийг нь chibi.py зурна."""
import io

from PIL import Image, ImageDraw

from petart import render_pet

import chibi

LW, LH = chibi.LW, chibi.LH  # логик (pixel) хэмжээ: chibi дүр 36x60
SCALE = 6
DEFAULT_OUTFIT = {"top": ("tee", "#9ca3af"), "bottom": ("pants", "#374151"), "shoes": ("sneaker", "#e5e7eb")}


def _rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def _sh(c, f):
    return (max(0, min(255, int(c[0] * f))), max(0, min(255, int(c[1] * f))), max(0, min(255, int(c[2] * f))), 255)


HAIR = {"male": "#2b1b12", "female": "#3a2314"}

# ---------- үсний засалт (16 хэв маяг) ----------
HAIR_STYLES = [  # (түлхүүр, нэр, emoji)
    ("default", "Ердийн", "🙂"), ("buzz", "Богино", "💈"), ("side", "Хажуу сугалсан", "😎"),
    ("long", "Урт шулуун", "👩"), ("pigtails", "Хоёр гэзэг", "👧"), ("ponytail", "Нэг гэзэг", "🐴"),
    ("mohawk", "Хуйх (Mohawk)", "🦜"), ("afro", "Афро", "🧑‍🦱"), ("bun", "Зангилаа", "🍙"),
    ("bob", "Каре (Bob)", "💁"), ("spiky", "Сэртэгнэсэн", "⚡"), ("curly", "Буржгар", "🌀"),
    ("bald", "Халзан", "🥚"), ("middle", "Голоор нь хуваасан", "🧖"), ("braids", "Монгол сүлд", "🎀"),
    ("undercut", "Андеркат", "✂️"), ("bangs", "Хүйтэн хөмсөг (Bangs)", "🌸"),
]
HAIR_COLORS = [  # (түлхүүр, нэр, hex)
    ("black", "Хар", "#1a1a1d"), ("darkbrown", "Бараан хүрэн", "#2b1b12"), ("brown", "Хүрэн", "#5a3825"),
    ("chestnut", "Туулайн хүрэн", "#7a4a2a"), ("blonde", "Шар", "#d6b25e"), ("platinum", "Цагаавтар", "#e8e0c8"),
    ("red", "Улаан", "#b3402a"), ("ginger", "Улбар шар", "#c8662b"), ("pink", "Ягаан", "#e879a8"),
    ("blue", "Цэнхэр", "#3b82f6"), ("purple", "Нил ягаан", "#8b5cf6"), ("green", "Ногоон", "#22c55e"),
    ("white", "Цагаан", "#f3f4f6"), ("teal", "Номин", "#14b8a6"),
]
HAIR_HEX = {k: h for k, _, h in HAIR_COLORS}

# ---------- Makeup ----------
MAKEUP_LIPS = [  # (түлхүүр, нэр, hex)
    ("red", "Улаан", "#d1243a"), ("pink", "Ягаан", "#ec6fa0"), ("nude", "Нүцгэн (nude)", "#c98a7a"),
    ("berry", "Нэрс", "#8e2a5a"), ("coral", "Шүрэн", "#f0725c"), ("purple", "Нил ягаан", "#7a3bb0"),
    ("black", "Хар", "#26202c"), ("gold", "Алт", "#e2b53c"),
]
MAKEUP_EYES = [
    ("blue", "Цэнхэр", "#3b82f6"), ("purple", "Нил ягаан", "#8b5cf6"), ("pink", "Ягаан", "#f472b6"),
    ("green", "Ногоон", "#22c55e"), ("gold", "Алт", "#eab308"), ("smoky", "Утаан (smoky)", "#4b5563"),
    ("teal", "Номин", "#14b8a6"), ("red", "Улаан", "#ef4444"),
]
MAKEUP_BLUSH = [
    ("peach", "Тоорын", "#f8a58b"), ("pink", "Ягаан", "#f472b6"), ("rose", "Сарнай", "#e11d6a"),
    ("red", "Улаан", "#dc2626"), ("purple", "Нил ягаан", "#a855f7"), ("coral", "Шүрэн", "#fb7185"),
]
MAKEUP_EXTRAS = [  # (түлхүүр, нэр, emoji)
    ("freckles", "Сорви (freckles)", "🟤"), ("mole", "Хар хэвлий (beauty mark)", "⚫"),
    ("liner", "Нүдний шугам (eyeliner)", "🖊️"), ("lashes", "Сормуус", "👁️"),
    ("star", "Одон гялгар (face gem)", "⭐"), ("warpaint", "Дайны будаг", "🔥"),
    ("tears", "Нулимсны дусал", "💧"),
]
MAKEUP_HEX = {
    "lips": {k: h for k, _, h in MAKEUP_LIPS},
    "eyes": {k: h for k, _, h in MAKEUP_EYES},
    "blush": {k: h for k, _, h in MAKEUP_BLUSH},
}


def parse_makeup(text):
    """'lips:red|eyes:blue|blush:pink|extra:freckles,liner' -> dict. Хоосон бол {}."""
    out = {}
    for part in (text or "").split("|"):
        if ":" not in part:
            continue
        k, v = part.split(":", 1)
        if k == "extra":
            out[k] = [x for x in v.split(",") if x in {e[0] for e in MAKEUP_EXTRAS}]
        elif k in MAKEUP_HEX and v in MAKEUP_HEX[k]:
            out[k] = v
    if not out.get("extra"):
        out.pop("extra", None)
    return out


def dump_makeup(mk: dict) -> str:
    parts = [f"{k}:{mk[k]}" for k in ("lips", "eyes", "blush") if mk.get(k)]
    if mk.get("extra"):
        parts.append("extra:" + ",".join(mk["extra"]))
    return "|".join(parts)


def _mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)



def _character(frame, gender, skin_hex, outfit, dead=False, view="down"):
    """Нэг кадрын дүр (RGBA, LW x LH). Зурах логик chibi.py-д."""
    return chibi.character(frame, gender, skin_hex, outfit, dead, view)


def _background(w, h):
    bg = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(bg)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=(int(70 - 30 * t), int(90 - 30 * t), int(150 - 60 * t)))
    d.rectangle([0, int(h * 0.9), w, h], fill=(52, 98, 62))
    d.rectangle([0, int(h * 0.9), w, int(h * 0.9) + 6], fill=(72, 128, 80))
    for sx, sy in ((30, 24), (110, 50), (250, 20), (300, 66), (190, 14)):
        d.rectangle([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    return bg


def render_scene(gender, skin_hex, outfit, dead=False, pet_key=None, name_tag=None):
    """-> (bytes, 'gif'|'png'). outfit: {slot: (style, hex)}. Дүр зүүн талд, тэжээвэр амьтан баруун талд."""
    W, H = 380, LH * SCALE
    CHX = 18                                   # дүрийн зүүн ирмэг (дэлгэц дээр)
    frames = []
    bg = _background(W, H).convert("RGBA")
    pets = [render_pet(pet_key, 120, 0), render_pet(pet_key, 120, 1)] if pet_key else None
    n = 1 if dead else 4
    for f in range(n):
        ch = _character(f, gender, skin_hex, outfit, dead)
        big = ch.resize((LW * SCALE, LH * SCALE), Image.NEAREST)
        fr = bg.copy()
        shadow = Image.new("RGBA", fr.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).ellipse([CHX + 36, H - 30, CHX + LW * SCALE - 36, H - 8], fill=(0, 0, 0, 70))
        fr.alpha_composite(shadow)
        fr.alpha_composite(big, (CHX, 0))
        if pets is not None:
            p = pets[f % 2 if not dead else 0]
            if dead:
                p = pets[0].convert("LA").convert("RGBA")
                p.putalpha(pets[0].split()[3])
            sh2 = Image.new("RGBA", fr.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh2).ellipse([248, H - 28, 372, H - 8], fill=(0, 0, 0, 70))
            fr.alpha_composite(sh2)
            fr.alpha_composite(p, (250, H - 126))
        frames.append(fr.convert("RGB"))
    from pix import fit
    frames = [fit(f) for f in frames]
    buf = io.BytesIO()
    if n == 1:
        frames[0].save(buf, "PNG")
        return buf.getvalue(), "png"
    pal = [f.convert("P", palette=Image.ADAPTIVE, colors=128) for f in frames]
    pal[0].save(buf, "GIF", save_all=True, append_images=pal[1:], duration=220, loop=0, disposal=2)
    return buf.getvalue(), "gif"


def render_preview(gender, skin_hex, outfit, scale: int = 10) -> bytes:
    """Үс сонгох үеийн тогтмол PNG (толгой, мөр хүртэл)."""
    ch = _character(1, gender, skin_hex, outfit, False)
    ch = ch.crop((0, 0, LW, 34 + chibi.PY))
    big = ch.resize((ch.width * scale, ch.height * scale), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (58, 64, 104, 255))
    bg.alpha_composite(big)
    from pix import fit
    buf = io.BytesIO()
    fit(bg.convert("RGB")).save(buf, "PNG")
    return buf.getvalue()
