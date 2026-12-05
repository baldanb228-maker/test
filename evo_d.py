"""Evolution lines: leopard (shih -> irves), wolf (golog -> huhchono), camel (botgo -> temee) + single-stage mangas."""
import math

from monsterart import Scene, feet, hx, mix


def tri(x, y, w, h):  # small upward triangle helper (flat spikes)
    return [(x - w / 2, y), (x, y - h), (x + w / 2, y)]


# ---------- leopard: shih -> irves ----------
def shih(s, a):  # Цасан ших — fluffy snow-leopard cub
    b = a["bob"]; sw = a["sway"]
    fur, dk, wh, spot = "#bccbe0", "#8497b4", "#f3f8fd", "#4f5b75"
    # stubby curled tail
    s.line(fur, [(262, 322 + b), (316, 322 + b), (340, 296 + b + sw * .5)], 36)
    s.ell(spot, 340, 296 + b + sw * .5, 17, 17, True)
    # body
    s.ell(fur, 200, 292 + b, 94, 62)
    s.ell(wh, 200, 312 + b, 56, 42)
    for x, y in ((128, 272), (272, 276), (118, 312), (284, 316)):
        s.ell(spot, x, y + b, 11, 9, True)
    for sx in (-1, 1):
        s.ell(wh, 200 + sx * 62, 342, 38, 19)
        s.ell(spot, 200 + sx * 62, 334, 10, 5, True)
    # ears (round)
    for sx in (-1, 1):
        ex = 200 + sx * 76 + sx * sw * .25
        s.ell(fur, ex, 120 + b, 36, 34)
        s.ell(spot, ex, 126 + b, 18, 16, True)
    # head with cheek fluff
    for sx in (-1, 1):
        s.poly(fur, [(200 + sx * 100, 176 + b), (200 + sx * 134, 224 + b), (200 + sx * 108, 232 + b), (200 + sx * 126, 266 + b),
                     (200 + sx * 84, 262 + b)], it=1)
    s.ell(fur, 200, 200 + b, 114, 94)
    s.ell(wh, 200, 244 + b, 52, 34)
    for dx in (-30, 0, 30):
        s.ell(spot, 200 + dx, 136 + b + (6 if dx else 0), 8, 13, True)
    for sx in (-1, 1):
        s.ell(spot, 200 + sx * 92, 214 + b, 8, 8, True)
        s.ell(spot, 200 + sx * 106, 240 + b, 7, 7, True)
        s.ell("#f0b0c8", 200 + sx * 80, 246 + b, 13, 9, True)
        s.eye(200 + sx * 46, 202 + b, 17, a["blink"], color="#3f74b4")
    s.poly("#e8849c", [(188, 226 + b), (212, 226 + b), (200, 240 + b)], True)
    s.mouth(200, 250 + b, 12)


def irves(s, a):  # Цасан ирвэс — sleek snow leopard, long curling tail
    b = a["bob"]; sw = a["sway"]
    fur, dk, wh, spot = "#c3d2e6", "#8597b6", "#f3f8fd", "#4f5b75"
    # long thick tail
    tp = [(318, 268 + b), (350, 296 + b), (362, 258 + b), (346, 218 + b), (322 + sw * 1.2, 196 + b - abs(sw) * .4)]
    s.line(fur, tp, 36)
    s.ell(spot, tp[-1][0], tp[-1][1], 18, 18, True)
    for i in (0, 1):
        x, y = (tp[1][0] + 2 + i * 8, tp[1][1] - i * 30 - 10)
    # far legs (darker)
    for x in (122, 296):
        s.line(dk, [(x + 22, 280 + b), (x + 22, 336)], 30)
        s.ell(dk, x + 24, 344, 22, 11)
    # body
    s.ell(fur, 236, 262 + b, 112, 56)
    s.ell(wh, 220, 292 + b, 80, 26)
    # haunch + hind leg
    s.ell(fur, 296, 278 + b, 48, 54)
    s.line(fur, [(300, 300 + b), (304, 338)], 34)
    s.ell(wh, 308, 344, 28, 13)
    # rosettes on body
    for x, y in ((218, 238), (262, 232), (300, 262), (196, 274), (250, 270), (330, 280)):
        s.ell(spot, x, y + b, 14, 12, True)
        s.ell(fur, x, y + b, 6, 5, True)
    # chest / neck
    s.ell(fur, 160, 228 + b, 54, 66)
    s.ell(wh, 150, 262 + b, 36, 36)
    # front legs
    for x in (146, 186):
        s.line(fur, [(x, 280 + b), (x, 336)], 32)
        s.ell(wh, x, 343, 24, 12)
    s.ell(spot, 300, 302 + b, 8, 8, True)
    # ears
    for sx in (-1, 1):
        ex = 112 + sx * 52
        s.ell(fur, ex, 108 + b, 22, 22)
        s.ell(spot, ex, 112 + b, 11, 11, True)
    # head
    s.poly(fur, [(66, 150 + b), (50, 190 + b), (76, 192 + b), (62, 220 + b), (96, 212 + b)], it=1)
    s.poly(fur, [(158, 150 + b), (176, 190 + b), (150, 192 + b), (162, 220 + b), (128, 212 + b)], it=1)
    s.ell(fur, 112, 160 + b, 64, 56)
    s.ell(wh, 112, 188 + b, 34, 22)
    for dx in (-22, 0, 22):
        s.ell(spot, 112 + dx, 118 + b + (5 if dx else 0), 6, 11, True)
    s.ell(spot, 62, 178 + b, 6, 6, True); s.ell(spot, 162, 178 + b, 6, 6, True)
    for sx in (-1, 1):
        s.eye(112 + sx * 28, 156 + b, 13, a["blink"], color="#5cb4ec")
    s.poly("#e8849c", [(104, 176 + b), (120, 176 + b), (112, 187 + b)], True)
    s.mouth(112, 192 + b, 10)


# ---------- wolf: golog -> huhchono ----------
def golog(s, a):  # Гөлөг — round wolf pup with big paws and floppy ears
    b = a["bob"]; sw = a["sway"]
    c, dk, lt, wh = "#7f95b4", "#566b8e", "#b9c9dd", "#eef4fb"
    # bushy tail stub
    s.poly(c, [(262, 322 + b), (300, 304 + b), (334 + sw * .6, 268 + b), (356 + sw * .8, 300 + b), (334, 336 + b), (290, 344 + b)], it=2)
    s.ell(wh, 338 + sw * .7, 290 + b, 14, 20, True)
    # body
    s.ell(c, 200, 296 + b, 82, 58)
    s.ell(wh, 200, 314 + b, 46, 36)
    # oversized paws
    for sx in (-1, 1):
        s.ell(lt, 200 + sx * 58, 338, 42, 24)
        for k in (-1, 0, 1):
            s.line(dk, [(200 + sx * 58 + k * 14, 330), (200 + sx * 58 + k * 14, 338)], 5, True)
    # floppy ears
    for sx in (-1, 1):
        t = sx * sw * .4
        s.poly(dk, [(200 + sx * 40, 112 + b), (200 + sx * 92, 112 + b), (200 + sx * (128 + t), 196 + b), (200 + sx * 84, 176 + b)], it=1)
    # head
    s.ell(c, 200, 208 + b, 104, 88)
    s.poly(lt, [(176, 126 + b), (200, 92 + b), (224, 126 + b)], it=1)
    s.ell(wh, 200, 242 + b, 56, 38)
    for sx in (-1, 1):
        s.ell(lt, 200 + sx * 46, 164 + b, 9, 7, True)
        s.eye(200 + sx * 48, 204 + b, 17, a["blink"], color="#2a3a64", glow="#ffffff")
    s.ell("#2a3550", 200, 226 + b, 15, 11, True)
    s.mouth(200, 250 + b, 14, "open")
    s.ell("#ff8aa0", 200, 262 + b, 10, 8, True)


def huhchono(s, a):  # Хөх чоно — noble blue wolf, howling
    b = a["bob"]; sw = a["sway"]; fl = a["flick"]
    c, dk, lt, wh = "#6d86ac", "#465c84", "#a9bfdc", "#f0f6ff"
    # wind swirl
    sp = [(262, 112), (300, 78), (344, 94), (352, 134), (318, 150), (296, 128)]
    s.line("#d8f0ff", [(x + sw * .8 * (1 if i < 3 else -.3), y + b * .5) for i, (x, y) in enumerate(sp)], 13, True)
    # bushy tail
    s.poly(dk, [(318, 236 + b), (350, 226 + b), (378 + sw, 280 + b), (366, 332 + b), (332, 340 + b), (326, 290 + b)], it=2)
    s.poly(lt, [(360 + sw, 296 + b), (374 + sw, 296 + b), (366, 332 + b), (346, 340 + b)], True, it=1)
    # far legs
    for x in (200, 282):
        s.line(dk, [(x, 280 + b), (x + 2, 336)], 30)
        s.ell(lt, x + 4, 344, 22, 11)
    # body + haunch
    s.ell(c, 244, 254 + b, 104, 54)
    s.ell(c, 296, 274 + b, 46, 50)
    s.line(c, [(298, 296 + b), (304, 336)], 32)
    s.ell(lt, 308, 344, 26, 12)
    # neck up to head
    s.line(c, [(166, 252 + b), (136, 196 + b), (118, 156 + b)], 74)
    # front legs
    for x in (150, 192):
        s.line(c, [(x, 282 + b), (x, 336)], 30)
        s.ell(lt, x, 343, 24, 12)
    # ears
    s.poly(dk, [(92, 118 + b), (96, 62 + b), (130, 108 + b)], it=0)
    s.poly(c, [(122, 112 + b), (140, 60 + b), (168, 124 + b)], it=0)
    s.poly("#b8cae4", [(130, 112 + b), (140, 78 + b), (156, 120 + b)], True)
    # head + upward snout (howl)
    s.line("#6a1f34", [(100, 130 + b), (54, 88 + b)], 40)
    s.line(c, [(106, 124 + b), (60, 80 + b)], 26)
    s.line(lt, [(112, 150 + b), (74, 124 + b)], 20)
    s.ell(c, 124, 144 + b, 46, 42)
    s.ell("#2a3550", 52, 76 + b, 12, 11, True)
    # chest ruff
    s.poly(wh, [(176, 214 + b), (146, 222 + b), (122, 252 + b), (138, 258 + b), (120, 288 + b), (150, 284 + b), (146, 318 + b),
                (176, 296 + b), (192, 322 + b), (204, 288 + b), (214, 260 + b), (200, 232 + b)])
    s.eye(116, 140 + b, 11, a["blink"], color="#203a6a", glow="#c8f4ff")
    s.line("#203a6a", [(138, 124 + b), (156, 134 + b)], 6, True)


# ---------- camel: botgo -> temee ----------
def botgo(s, a):  # Ботго — camel calf
    b = a["bob"]; sw = a["sway"]
    c, lt, dk, br = "#d9a866", "#f0d6a0", "#a9743a", "#8a5a30"
    # tail tuft
    s.line(c, [(318, 262 + b), (342, 282 + b + sw * .4)], 20)
    s.ell(br, 344, 288 + b + sw * .4, 16, 18, True)
    # legs
    for x in (178, 214, 270, 304):
        s.line(c if x in (214, 304) else lt, [(x, 290 + b), (x, 338)], 34)
        s.ell(dk, x, 344, 22, 12)
    # body + tiny hump
    s.ell(c, 236, 262 + b, 88, 60)
    s.ell(c, 262, 200 + b, 34, 36)
    s.poly(br, [(244, 172 + b), (262, 150 + b - a["flick"] * 3), (280, 172 + b)], True, it=1)
    s.ell(lt, 236, 284 + b, 54, 26)
    # head (big, front) with muzzle
    for sx in (-1, 1):
        s.ell(c, 200 + sx * 86 - 40, 138 + b, 22, 26)
        s.ell("#e8a0a0", 200 + sx * 86 - 40, 142 + b, 10, 14, True)
    s.ell(c, 160, 192 + b, 82, 72)
    s.ell(lt, 156, 226 + b, 48, 34)
    s.poly(br, [(120, 140 + b), (140, 100 + b), (156, 128 + b), (168, 92 + b), (184, 126 + b), (206, 100 + b), (206, 144 + b)], it=1)
    for sx in (-1, 1):
        s.eye(160 + sx * 44, 188 + b, 17, a["blink"], color="#4a2a1a")
    s.ell("#6a4020", 144, 226 + b, 6, 6, True); s.ell("#6a4020", 168, 226 + b, 6, 6, True)
    s.mouth(156, 244 + b, 12)


def temee(s, a):  # Тэмээ — Bactrian camel, two humps, woolly mane
    b = a["bob"]; sw = a["sway"]
    c, lt, dk, br = "#d9a866", "#f0d6a0", "#a9743a", "#8a5a30"
    # tail
    s.line(c, [(330, 232 + b), (350, 262 + b + sw * .4)], 18)
    s.poly(br, [(342, 262 + b + sw * .4), (360, 262 + b + sw * .4), (358, 296 + b + sw * .6), (346, 296 + b + sw * .6)], True, it=1)
    # legs
    for x in (150, 186, 286, 322):
        far = x in (186, 322)
        s.line(dk if far else c, [(x, 270 + b), (x, 336)], 30)
        s.ell(br if far else dk, x, 343, 22, 11)
    # body + humps
    s.ell(c, 238, 232 + b, 100, 58)
    for x, y in ((214, 168), (290, 170)):
        s.ell(c, x, y + b, 36, 48)
        s.poly(br, [(x - 30, y - 24 + b), (x - 14, y - 52 + b), (x, y - 34 + b), (x + 14, y - 56 + b), (x + 30, y - 24 + b)], it=1)
    s.ell(lt, 240, 262 + b, 66, 22)
    # neck
    s.line(c, [(162, 240 + b), (132, 190 + b), (106, 150 + b), (96, 118 + b)], 52)
    s.poly(br, [(118, 100 + b), (150, 140 + b), (140, 176 + b), (168, 196 + b), (150, 226 + b), (186, 240 + b), (190, 200 + b), (160, 130 + b)], it=1)
    # chest tuft
    s.poly(br, [(140, 232 + b), (172, 220 + b), (196, 250 + b), (176, 292 + b), (160, 320 + b), (146, 290 + b), (128, 262 + b)], it=1)
    # head
    s.ell(c, 90, 108 + b, 42, 36)
    s.ell(lt, 54, 126 + b, 34, 24)
    s.ell(c, 108, 78 + b, 12, 18)
    s.poly(br, [(70, 74 + b), (84, 62 + b), (96, 76 + b), (108, 62 + b), (120, 76 + b), (112, 90 + b), (80, 90 + b)], it=1)
    ex, ey = 86, 106 + b
    if a["blink"]:
        s.eye(ex, ey, 10, True)
    else:
        s.eye(ex, ey, 10, False, color="#4a2a1a")
        s.ell(c, ex, ey - 8, 14, 9, True)
    s.ell("#6a4020", 40, 122 + b, 5, 6, True)
    s.line("#6a4020", [(44, 142 + b), (66, 142 + b)], 4, True)


# ---------- mangas: fire ogre-imp (single stage) ----------
def mangas(s, a):  # Мангас — chunky horned ogre
    b = a["bob"]; sw = a["sway"]; fl = a["flick"] * 8
    red, dkred, bel, mane, gold = "#e8502a", "#a82a20", "#ffa860", "#ff9a20", "#ffd24a"
    # flame mane behind
    s.poly(mane, [(86, 190 + b), (60, 150 + b - fl), (92, 140 + b), (86, 96 + b - fl), (130, 110 + b), (150, 64 + b - fl), (184, 96 + b),
                  (214, 56 + b - fl), (240, 98 + b), (276, 70 + b - fl), (286, 116 + b), (326, 106 + b - fl), (316, 154 + b), (348, 160 + b - fl),
                  (314, 200 + b), (300, 260 + b), (100, 260 + b)])
    s.poly(gold, [(130, 190 + b), (112, 152 + b), (140, 150 + b), (150, 110 + b), (180, 140 + b), (200, 104 + b), (222, 140 + b),
                  (254, 110 + b), (262, 150 + b), (290, 152 + b), (272, 190 + b)], True, it=0)
    # legs / feet
    for sx in (-1, 1):
        s.ell(red, 200 + sx * 56, 336, 40, 22)
        for k in (-1, 0, 1):
            s.poly("#fff0d0", [(200 + sx * 56 + k * 18 - 6, 346), (200 + sx * 56 + k * 18, 356), (200 + sx * 56 + k * 18 + 6, 346)], True)
    s.ell(red, 200, 276 + b, 92, 76)
    s.ell(bel, 200, 286 + b, 58, 52)
    # belt
    s.poly(dkred, [(112, 282 + b), (288, 282 + b), (284, 316 + b), (116, 316 + b)], it=0)
    s.poly(gold, [(184, 280 + b), (216, 280 + b), (216, 318 + b), (184, 318 + b)], True)
    s.poly(dkred, [(194, 292 + b), (206, 292 + b), (206, 306 + b), (194, 306 + b)], True)
    # thick arms
    for sx in (-1, 1):
        s.line(red, [(200 + sx * 84, 236 + b), (200 + sx * 126, 286 + b + sx * sw * .3)], 46)
        s.ell(red, 200 + sx * 132, 300 + b + sx * sw * .3, 30, 28)
        s.ell("#fff0d0", 200 + sx * 142, 322 + b + sx * sw * .3, 7, 7, True)
    # head
    s.ell(red, 200, 168 + b, 88, 72)
    # big horn
    s.poly("#f4e8c0", [(184, 112 + b), (176, 56 + b), (206, 34 + b + fl * .2), (230, 58 + b), (220, 112 + b)], it=1)
    s.poly("#d8c090", [(204, 100 + b), (206, 52 + b), (222, 62 + b), (218, 106 + b)], True)
    for sx in (-1, 1):
        s.poly(red, [(200 + sx * 62, 120 + b), (200 + sx * 98, 84 + b), (200 + sx * 92, 138 + b)], it=1)
        s.eye(200 + sx * 36, 168 + b, 14, a["blink"], color="#3a1020", glow="#fff0a0")
        s.line(dkred, [(200 + sx * 60, 138 + b), (200 + sx * 20, 150 + b)], 9, True)
    s.ell("#3a1020", 200, 190 + b, 7, 5, True)
    s.ell("#6a1228", 200, 212 + b, 38, 22, True)
    for sx in (-1, 1):
        s.poly("#ffffff", [(200 + sx * 24 - 8, 196 + b), (200 + sx * 24, 222 + b), (200 + sx * 24 + 8, 196 + b)], True)


DRAW = {"shih": shih, "irves": irves, "golog": golog, "huhchono": huhchono, "botgo": botgo, "temee": temee, "mangas": mangas}
