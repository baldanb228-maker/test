"""Тэжээвэр амьтдын тулааны GIF (1000x500). Нэр бичихгүй (pixel фонт кирилл дэмждэггүй) — тоо, HP зурвас, WIN тэмдэг."""
import io

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from monsterart import render_small

LW, LH = 250, 125  # логик, x4 = 1000x500
GROUND = (44, 58, 96)
HPC = ((90, 230, 120), (240, 200, 70), (240, 80, 80))


def _font(size):
    try:
        return ImageFont.load_default(size)
    except TypeError:  # хуучин Pillow
        return ImageFont.load_default()


def _bg():
    im = Image.new("RGB", (LW, LH))
    d = ImageDraw.Draw(im)
    for y in range(LH):
        t = y / LH
        d.line([(0, y), (LW, y)], fill=(int(30 + 20 * t), int(34 + 30 * t), int(70 + 40 * t)))
    d.rectangle([0, 96, LW, LH], fill=GROUND)
    d.line([(0, 96), (LW, 96)], fill=(110, 130, 190))
    return im


def _bar(d, x, y, w, hp, mx, flip=False):
    d.rectangle([x - 1, y - 1, x + w, y + 7], fill=(10, 10, 20))
    frac = max(0.0, hp / mx)
    col = HPC[0] if frac > .5 else HPC[1] if frac > .2 else HPC[2]
    fw = int(w * frac)
    if fw:
        if flip:
            d.rectangle([x + w - fw, y, x + w - 1, y + 6], fill=col)
        else:
            d.rectangle([x, y, x + fw - 1, y + 6], fill=col)


def _mon(key, frame, flip=False, gray=False, flash=False):
    im = render_small(key, frame)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if gray:
        a = im.split()[3]
        im = ImageEnhance.Color(im.convert("RGB")).enhance(0.0).convert("RGBA")
        im.putalpha(a)
    if flash:
        a = im.split()[3]
        im = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im.putalpha(a)
    return im


def battle_gif(key_a, key_b, log, winner, stats, ms=420) -> bytes:
    """log: simulate()-ийн лог, stats: [stat_a, stat_b]. Буцаах: GIF bytes."""
    mx = [stats[0]["hp"], stats[1]["hp"]]
    pa, pb = (14, 22), (136, 22)
    small = _font(14)
    big = _font(34)
    frames = []

    def frame(hp, ax=0, bx=0, fa=0, fb=0, flash_a=False, flash_b=False, gray=(False, False), text=None, shake=(0, 0), banner=None, jump=(0, 0)):
        im = _bg()
        d = ImageDraw.Draw(im)
        a = _mon(key_a, fa, False, gray[0], flash_a)
        b = _mon(key_b, fb, True, gray[1], flash_b)
        im.paste(a, (pa[0] + ax + shake[0], pa[1] + shake[0] // 2 - jump[0]), a)
        im.paste(b, (pb[0] + bx + shake[1], pb[1] + shake[1] // 2 - jump[1]), b)
        _bar(d, 8, 6, 96, hp[0], mx[0])
        _bar(d, 146, 6, 96, hp[1], mx[1], flip=True)
        if text:
            x, y, s, col = text
            d.text((x + 1, y + 1), s, font=small, fill=(0, 0, 0))
            d.text((x, y), s, font=small, fill=col)
        if banner:
            d.rectangle([60, 40, 190, 80], fill=(14, 14, 22), outline=banner[1])
            d.text((125, 60), banner[0], font=big, fill=banner[1], anchor="mm")
        return im

    hp = [mx[0], mx[1]]
    for f in range(2):
        frames.append(frame(hp, fa=f, fb=f))
    for i, e in enumerate(log):
        att = e["att"]
        lunge = 38 if att == 0 else -38
        newhp = e["hp"]
        col = (255, 235, 140) if not e["crit"] else (255, 120, 120)
        label = f"-{e['dmg']}" + ("!" if e["crit"] else "")
        tx = (140, 32, label, col) if att == 0 else (62, 32, label, col)
        k = i % 6
        if att == 0:
            frames.append(frame(hp, ax=lunge, fa=k, fb=k))
            frames.append(frame(newhp, ax=lunge, fa=k, fb=k, flash_b=True, text=tx, shake=(0, 4)))
        else:
            frames.append(frame(hp, bx=lunge, fa=k, fb=k))
            frames.append(frame(newhp, bx=lunge, fa=k, fb=k, flash_a=True, text=tx, shake=(4, 0)))
        hp = newhp
    lose = 1 - winner
    for j in range(3):
        g = [False, False]; g[lose] = True
        jump = [0, 0]; jump[winner] = 6 if j % 2 else 0
        frames.append(frame(hp, gray=tuple(g), fa=j, fb=j, jump=tuple(jump),
                            banner=("WIN", (120, 255, 160)) if winner == 0 else ("LOSE", (255, 110, 110)) if False else None))
    # төгсгөлийн banner: ялагч тал талд
    for j in range(3):
        g = [False, False]; g[lose] = True
        jump = [0, 0]; jump[winner] = 6 if j % 2 else 0
        frames.append(frame(hp, gray=tuple(g), fa=j, fb=j, jump=tuple(jump), banner=("WIN", (120, 255, 160))))
    # нэг палитр
    sheet = Image.new("RGB", (LW, LH * len(frames)))
    for k, f in enumerate(frames):
        sheet.paste(f, (0, LH * k))
    pal = sheet.quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    out = [f.resize((LW * 4, LH * 4), Image.NEAREST).quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    buf = io.BytesIO()
    durs = [ms] * len(out)
    durs[-1] = 3000
    out[0].save(buf, "GIF", save_all=True, append_images=out[1:], duration=durs, loop=0, disposal=1)
    return buf.getvalue()
