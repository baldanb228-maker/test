"""Бамбаруш/дунд/ганц шатны зургийн урьдчилсан харалт (50x50 pixel art).
Хэрэглээ:  python3 -I tools/evo_preview.py evo_c /path/out.png [frame]
Мөр бүр = нэг язгуур, багана бүр = хөгжлийн шат (1-3). evo_x.DRAW дахь функцүүдийг зурна."""
import importlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import monsterart as M  # noqa: E402
import petdata as P  # noqa: E402


def iou(x, y):
    xs, ys = x.load(), y.load()
    inter = sum(1 for i in range(64) for j in range(64) if xs[i, j] and ys[i, j])
    uni = sum(1 for i in range(64) for j in range(64) if xs[i, j] or ys[i, j])
    return inter / max(1, uni)


def main():
    mod = importlib.import_module(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else "evo_preview.png"
    frame = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    M._EVO_LOADED = True
    M.EVO.update(mod.DRAW)
    lines = [l for l in P.LINES if any(k in mod.DRAW for k in l[4])]
    cell = 300
    sheet = Image.new("RGB", (cell * 3, 40 + cell * len(lines)), (36, 40, 68))
    d = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    except Exception:
        f = ImageFont.load_default()
    for r, l in enumerate(lines):
        for st, key in enumerate(l[4]):
            im = M.render_small(key, frame).convert("RGBA").resize((cell - 20, cell - 20), Image.NEAREST)
            x, y = st * cell + 10, 40 + r * cell
            sheet.paste(im, (x, y), im)
            d.text((x + 6, y + 4), f"{st + 1}. {l[3][st]}", fill=(255, 230, 150), font=f)
    sheet.save(out)
    for l in lines:
        masks = []
        for key in l[4]:
            a = M.render_small(key, 0).split()[3]
            bb = a.getbbox()
            masks.append(a.crop(bb).resize((64, 64)).point(lambda v: 255 if v > 0 else 0))
        pairs = [f"{i + 1}-vs-{j + 1} IoU {iou(masks[i], masks[j]):.2f}" for i in range(len(masks)) for j in range(i + 1, len(masks))]
        print(f"{l[0]:9s}", "  ".join(pairs) or "(ганц шатт)")
    print("saved", out)


main()
