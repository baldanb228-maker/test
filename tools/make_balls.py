"""Барих бөмбөг (10) ба бөмбөгний хайрцаг (7)-ын pixel дүрсийг үүсгээд icons.pack руу нэмнэ.
Бүх дүр өөрийн зохиол: тойрог бөмбөг + налуу бүс + үнэт чулуу. Ажиллуулах: python3 tools/make_balls.py"""
import io
import math
import os
import sys
import zipfile

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import petdata  # noqa: E402

PACK = os.path.join(os.path.dirname(__file__), "..", "icons.pack")
N = 32
OUT = (22, 16, 34)

# key: (бөмбөгний суурь өнгө, бүсний өнгө, чулууны өнгө, онцлог)
STYLE = {
    "ball_stone": ((150, 150, 158), (96, 96, 108), (220, 220, 230), "none"),
    "ball_bronze": ((196, 122, 64), (120, 70, 36), (255, 205, 120), "none"),
    "ball_iron": ((96, 112, 134), (52, 62, 82), (150, 190, 255), "gem"),
    "ball_silver": ((206, 214, 226), (120, 134, 158), (110, 200, 255), "gem"),
    "ball_gold": ((244, 190, 50), (170, 104, 20), (255, 90, 90), "gem"),
    "ball_crystal": ((90, 200, 230), (40, 110, 170), (230, 255, 255), "gem"),
    "ball_diamond": ((226, 240, 255), (130, 170, 230), (120, 255, 240), "spark"),
    "ball_star": ((120, 80, 210), (50, 30, 120), (255, 226, 90), "star"),
    "ball_sky": ((70, 140, 240), (240, 248, 255), (255, 230, 120), "star"),
    "ball_legend": ((236, 70, 110), (255, 205, 70), (255, 255, 255), "crown"),
}


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def ball(key: str) -> Image.Image:
    base, belt, gem, extra = STYLE[key]
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    cx, cy, r = 15.5, 16.5, 12.2
    ang = math.radians(-32)
    ca, sa = math.cos(ang), math.sin(ang)
    lx, ly, lz = -0.55, -0.6, 0.58
    for y in range(N):
        for x in range(N):
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            if d2 > r * r:
                continue
            nx, ny = dx / r, dy / r
            nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
            lit = nx * lx + ny * ly + nz * lz
            tone = 1.28 if lit > 0.78 else 1.08 if lit > 0.45 else 0.86 if lit > 0.12 else 0.64
            band = abs(dx * sa * -1 + dy * ca)       # налуу бүс
            band = abs(-dx * sa + dy * ca)
            if band < 2.4:
                col = shade(belt, tone)
            elif band < 3.4:
                col = shade(base, tone * 0.7)
            else:
                col = shade(base, tone)
            im.putpixel((x, y), col + (255,))
    # хүрээ
    a = im.split()[3]
    px = im.load()
    for y in range(N):
        for x in range(N):
            if a.getpixel((x, y)) == 0:
                for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + ox, y + oy
                    if 0 <= X < N and 0 <= Y < N and a.getpixel((X, Y)) > 0:
                        px[x, y] = OUT + (255,)
                        break
    # бүсний голд чулуу
    gx, gy = int(round(cx + 1)), int(round(cy + 1))
    if extra != "none":
        for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            px[gx + ox, gy + oy] = gem + (255,)
        px[gx, gy] = (255, 255, 255, 255)
        for ox, oy in ((-1, 0), (2, 0), (0, -1), (0, 2), (1, -1), (-1, 1), (2, 1), (1, 2)):
            px[gx + ox, gy + oy] = shade(gem, 0.55) + (255,)
    if extra == "star":
        for ox, oy in ((-3, -3), (3, 3)):
            px[gx + ox, gy + oy] = (255, 250, 200, 255)
    if extra in ("spark", "crown"):
        for sx, sy in ((6, 6), (25, 9), (8, 25), (26, 24)):
            for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= sx + ox < N and 0 <= sy + oy < N:
                    px[sx + ox, sy + oy] = (255, 255, 255, 255) if (ox, oy) == (0, 0) else (255, 240, 170, 255)
    if extra == "crown":
        for i, h in enumerate((3, 5, 3, 5, 3)):
            x = 10 + i * 3
            for yy in range(1, 1 + h):
                if 0 <= x < N:
                    px[x, 3 + 5 - yy] = (255, 215, 70, 255)
                    px[x + 1, 3 + 5 - yy] = (255, 215, 70, 255)
        for x in range(9, 24):
            px[x, 8] = (200, 140, 30, 255)
    # гялбаа
    for ox, oy in ((-7, -7), (-6, -7), (-7, -6)):
        X, Y = int(cx + ox), int(cy + oy)
        if px[X, Y][3]:
            px[X, Y] = (255, 255, 255, 255)
    return im


CASE_COL = {  # хайрцгийн өнгө: (мод/хүрээ, тагны өнгө, түгжээ)
    1: ((150, 100, 56), (110, 72, 40), (230, 200, 120)),
    2: ((170, 110, 60), (214, 150, 76), (255, 220, 140)),
    3: ((96, 112, 134), (140, 160, 184), (190, 220, 255)),
    4: ((140, 150, 170), (214, 222, 236), (120, 200, 255)),
    5: ((196, 130, 30), (250, 200, 60), (255, 90, 90)),
    6: ((90, 60, 150), (150, 110, 230), (255, 226, 90)),
    7: ((170, 30, 70), (255, 205, 70), (255, 255, 255)),
}


def case(i: int) -> Image.Image:
    body, lid, lock = CASE_COL[i]
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = im.load()
    spec = petdata.BALLS
    # хайрцагт гарах хамгийн дээд бөмбөг (жижиг) - тагны дээр
    from_key = ["ball_stone", "ball_bronze", "ball_iron", "ball_silver", "ball_gold", "ball_crystal", "ball_legend"][i - 1]
    b = ball(from_key).resize((14, 14), Image.NEAREST)
    im.alpha_composite(b, (9, 3))

    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px[x, y] = c + (255,)
    rect(4, 16, 27, 27, shade(body, 0.8))
    rect(4, 16, 27, 17, shade(body, 1.2))
    rect(4, 12, 27, 16, lid)
    rect(4, 12, 27, 12, shade(lid, 1.25))
    rect(4, 16, 27, 16, shade(lid, 0.6))
    for x in (8, 23):
        rect(x, 12, x + 1, 27, shade(body, 0.55))
    rect(14, 15, 17, 20, lock)
    px[15, 17] = OUT + (255,)
    px[16, 17] = OUT + (255,)
    # хүрээ
    a = im.split()[3]
    for y in range(N):
        for x in range(N):
            if a.getpixel((x, y)) == 0:
                for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + ox, y + oy
                    if 0 <= X < N and 0 <= Y < N and a.getpixel((X, Y)) > 0:
                        px[x, y] = OUT + (255,)
                        break
    return im


def main():
    icons = {}
    for k in STYLE:
        icons[f"{k}.png"] = ball(k)
    for i in range(1, 8):
        icons[f"bcase_{i}.png"] = case(i)
    old = {}
    with zipfile.ZipFile(PACK) as z:
        for n in z.namelist():
            if n not in icons:
                old[n] = z.read(n)
    with zipfile.ZipFile(PACK, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in old.items():
            z.writestr(n, d)
        for n, im in icons.items():
            buf = io.BytesIO()
            im.save(buf, "PNG")
            z.writestr(n, buf.getvalue())
    print("icons:", len(old) + len(icons))
    # урьдчилсан харагдац
    sheet = Image.new("RGBA", (N * 10 * 4, N * 2 * 4 + 8), (60, 70, 80, 255))
    for j, k in enumerate(STYLE):
        sheet.alpha_composite(icons[f"{k}.png"].resize((N * 4, N * 4), Image.NEAREST), (j * N * 4, 0))
    for i in range(1, 8):
        sheet.alpha_composite(icons[f"bcase_{i}.png"].resize((N * 4, N * 4), Image.NEAREST), ((i - 1) * N * 4, N * 4 + 8))
    return sheet


if __name__ == "__main__":
    s = main()
    out = sys.argv[1] if len(sys.argv) > 1 else None
    if out:
        s.convert("RGB").save(out)
