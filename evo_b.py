"""Evolution stages 1-2 for lines: frost, rock, ghost, wind, spore (original pixel-art creatures)."""
import math

from monsterart import Scene, feet, hx, mix


# ---------- frost: tsas -> mushun -> frostfox ----------
def tsas(s, a):  # Цас — snowball kit
    b = a["bob"]; c = "#a8dcff"
    s.ell("#e8f6ff", 322, 300 + b, 30 + a["flick"] * 2, 28, True)
    s.ell("#a8dcff", 322, 300 + b, 36, 34)
    s.ell("#e8f6ff", 328, 296 + b, 20, 18, True)
    for sx in (-1, 1):
        s.ell(c, 200 + sx * 62, 340, 34, 18)
        s.poly(c, [(200 + sx * 48, 150 + b), (200 + sx * 72, 100 + b - sx * a["sway"] * .3), (200 + sx * 98, 164 + b)], it=1)
    s.ell(c, 200, 236 + b, 132, 112)
    s.ell("#f0fbff", 200, 276 + b, 80, 62)
    s.poly("#7fd0ff", [(200, 128 + b), (212, 152 + b), (200, 176 + b), (188, 152 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 56, 232 + b, 17, a["blink"], color="#244a8a")
        s.ell("#ffb8d8", 200 + sx * 94, 270 + b, 15, 10, True)
    s.ell("#244a8a", 200, 262 + b, 9, 7, True); s.mouth(200, 274 + b, 12)


def mushun(s, a):  # Мөсөн — fox cub with ice-spike ears
    b = a["bob"]; c = "#a8dcff"; ice = "#7fd0ff"
    s.poly("#e8f6ff", [(262, 320 + b), (340, 300 + b + a["sway"] * .8), (372, 250 + b + a["sway"]), (322, 262 + b), (280, 266 + b)], it=2)
    s.ell(c, 200, 282 + b, 66, 62); s.ell("#f0fbff", 200, 296 + b, 38, 40)
    feet(s, c, 200, 340, 70)
    for sx in (-1, 1):
        s.poly(ice, [(200 + sx * 24, 134 + b), (200 + sx * 64, 24 + b), (200 + sx * 88, 140 + b)])
        s.poly("#e8f6ff", [(200 + sx * 44, 130 + b), (200 + sx * 64, 66 + b), (200 + sx * 72, 132 + b)], True)
    s.ell(c, 200, 190 + b, 94, 68); s.ell("#f0fbff", 200, 216 + b, 48, 34)
    s.poly(ice, [(200, 120 + b), (210, 140 + b), (200, 158 + b), (190, 140 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 44, 190 + b, 13, a["blink"], color="#244a8a")
    s.ell("#244a8a", 200, 208 + b, 9, 7, True); s.mouth(200, 222 + b, 12)


# ---------- rock: haiga -> chuluun -> golem ----------
def haiga(s, a):  # Хайрга — pebble baby
    b = a["bob"]; c = "#8c7b6a"
    for sx in (-1, 1):
        s.ell("#a08e7c", 200 + sx * 62, 342, 34, 18)
        s.ell(c, 200 + sx * 138, 282 + b + sx * a["sway"] * .5, 24, 28)
    s.poly(c, [(86, 300 + b), (100, 210 + b), (160, 150 + b), (250, 152 + b), (306, 212 + b), (316, 300 + b), (280, 346), (120, 346)], it=2)
    s.poly("#a08e7c", [(130, 196 + b), (170, 166 + b), (206, 170 + b), (170, 200 + b)], it=2)
    s.poly("#6aa84f", [(236, 318), (290, 296), (296, 332), (256, 344)], it=2)
    s.poly("#7fd8ff", [(206, 156 + b), (216, 112 + b), (232, 156 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 50, 240 + b, 17, a["blink"], color="#3a2a1a")
    s.mouth(200, 282 + b, 12, "flat")


def chuluun(s, a):  # Чулуун — rock buddy
    b = a["bob"]; c = "#8c7b6a"
    for sx in (-1, 1):
        s.ell(c, 200 + sx * 62, 340, 34, 20)
        s.line(c, [(200 + sx * 76, 250 + b), (200 + sx * 118, 280 + b + sx * a["sway"] * .5)], 34)
        s.ell("#a08e7c", 200 + sx * 124, 292 + b + sx * a["sway"] * .5, 32, 30)
    s.poly(c, [(130, 340), (126, 250 + b), (150, 210 + b), (250, 210 + b), (274, 250 + b), (270, 340)], it=1)
    s.poly("#6aa84f", [(206, 300), (260, 290), (264, 336), (222, 340)], it=2)
    s.poly(c, [(96, 190 + b), (112, 112 + b), (170, 90 + b), (240, 96 + b), (296, 130 + b), (306, 196 + b), (260, 236 + b), (140, 236 + b)], it=1)
    s.poly("#6aa84f", [(118, 120 + b), (160, 106 + b), (170, 132 + b), (130, 148 + b)], it=2)
    s.poly("#7fd8ff", [(220, 96 + b), (236, 36 + b), (254, 100 + b)], True)
    s.poly("#bfeeff", [(210, 98 + b), (198, 62 + b), (224, 94 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 50, 172 + b, 14, a["blink"], color="#3a2a1a")
    s.mouth(200, 212 + b, 16, "flat")


# ---------- ghost: suuder -> sunsen -> ghost ----------
def suuder(s, a):  # Сүүдэр — shadow wisp baby
    b = a["bob"]; c = "#8d6bd6"
    s.ell("#4a3a7a", 200, 352, 110 - abs(b) * 2, 14, True)
    tail = [(150, 300 + b), (110 + a["sway"] * 1.5, 330 + b), (70 + a["sway"] * 2, 318 + b), (110 + a["sway"], 276 + b)]
    s.poly(c, [(130, 250 + b), (270, 250 + b), (290, 300 + b), (250 + a["sway"], 346 + b), (200, 318 + b),
               (150 - a["sway"], 346 + b), (110, 300 + b)], it=2)
    s.poly(c, [(250, 290 + b), (330 + a["sway"] * 2, 300 + b), (360 + a["sway"] * 3, 250 + b), (320 + a["sway"] * 2, 262 + b)], it=2)
    s.ell(c, 200, 214 + b, 124, 116)
    s.ell("#bba6f0", 200, 262 + b, 62, 48)
    for sx in (-1, 1):
        s.eye(200 + sx * 50, 214 + b, 20, a["blink"], color="#ffe060", glow="#2a1a4a")
    s.mouth(200, 276 + b, 10, "open")
    s.poly("#7ee0ff", [(200, 74 + b - a["flick"] * 4), (216, 108 + b), (200, 122 + b), (184, 108 + b)], True)


def sunsen(s, a):  # Сүнсэн — teen ghost with curling tail
    b = a["bob"]; c = "#8d6bd6"
    tx = a["sway"]
    s.poly("#7a58c8", [(230, 290 + b), (290 + tx, 330 + b), (340 + tx * 2, 322 + b), (356 + tx * 2, 270 + b), (322 + tx * 2, 286 + b), (300 + tx, 300 + b), (262, 276 + b)], it=2)
    s.poly(c, [(110, 250 + b), (104, 190 + b), (140, 140 + b), (200, 124 + b), (260, 140 + b), (296, 190 + b), (290, 250 + b),
               (270, 300 + b), (230, 342 + b), (200, 348 + b), (170, 336 + b), (150, 300 + b)], it=2)
    s.ell("#bba6f0", 196, 268 + b, 48, 54)
    for sx in (-1, 1):
        s.ell(c, 200 + sx * 108, 270 + b - sx * a["sway"] * .5, 20, 30)
        s.eye(200 + sx * 40, 196 + b, 16, a["blink"], color="#ffe060", glow="#2a1a4a")
    s.mouth(200, 244 + b, 14, "open")
    s.poly("#7ee0ff", [(200, 56 + b - a["flick"] * 6), (220, 96 + b), (200, 114 + b), (180, 96 + b)], True)


# ---------- wind: degdee -> salhi -> windbird ----------
def degdee(s, a):  # Дэгдээ — fluffy chick puff
    b = a["bob"]; c = "#3cc4b4"
    for sx in (-1, 1):
        s.line("#f0a030", [(200 + sx * 40, 336), (200 + sx * 42, 358)], 10, True)
        s.ell("#2a9a9a", 200 + sx * 128, 250 + b - sx * a["sway"] * .8, 30, 40)
    for k in range(10):
        ang = k / 10 * 2 * math.pi
        s.ell(c, 200 + math.cos(ang) * 112, 240 + b + math.sin(ang) * 100, 34, 34)
    s.ell(c, 200, 240 + b, 124, 108)
    s.ell("#d8fff4", 200, 282 + b, 76, 56)
    s.poly("#ffd24a", [(190, 140 + b), (178 + a["sway"] * .8, 80 + b), (214, 138 + b)], True)
    s.poly("#f0a030", [(180, 244 + b), (220, 244 + b), (200, 276 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 56, 214 + b, 17, a["blink"], color="#16405a")
        s.ell("#ffb3b3", 200 + sx * 84, 256 + b, 12, 8, True)


def salhi(s, a):  # Салхи — young bird with first crest feather
    b = a["bob"]; c = "#3cc4b4"
    sw = a["sway"] * 1.6
    for sx in (-1, 1):
        s.poly("#2a9a9a", [(200 + sx * 60, 220 + b), (200 + sx * 150, 250 + b - sw), (200 + sx * 164, 316 + b - sw * 1.4), (200 + sx * 100, 290 + b), (200 + sx * 56, 290 + b)], it=2)
    s.poly("#2a9a9a", [(170, 310 + b), (150, 354), (186, 340), (200, 358), (214, 340), (250, 354), (230, 310 + b)], it=1)
    s.ell(c, 200, 266 + b, 62, 70); s.ell("#d8fff4", 200, 280 + b, 38, 48)
    for sx in (-1, 1):
        s.line("#f0a030", [(200 + sx * 24, 328), (200 + sx * 28, 350)], 8, True)
    s.ell(c, 200, 168 + b, 74, 62)
    s.poly("#ffd24a", [(190, 116 + b), (186 + sw * .6, 40 + b), (232 + sw * .6, 62 + b), (218, 120 + b)], True)
    s.poly("#f0a030", [(180, 184 + b), (220, 184 + b), (200, 218 + b)], True)
    for sx in (-1, 1):
        s.eye(200 + sx * 38, 160 + b, 13, a["blink"], color="#16405a")


# ---------- spore: spor -> moogon -> shroom ----------
def spor(s, a):  # Спор — sprout baby with a small cap
    b = a["bob"]
    feet(s, "#e8d8b0", 200, 342, 80)
    s.ell("#f4e8cc", 200, 268 + b, 104, 82)
    s.ell("#e0452e", 200, 168 + b, 112, 70)
    for x, y, r in ((148, 160, 18), (232, 140, 20), (258, 186, 12)):
        s.ell("#fff4e0", x, y + b, r, r * .8, True)
    s.line("#4aa046", [(200, 110 + b), (200 + a["sway"] * .4, 70 + b)], 12, True)
    s.ell("#62c45a", 226 + a["sway"] * .8, 62 + b, 32, 16, True)
    s.ell("#62c45a", 172 + a["sway"] * .4, 72 + b, 26, 13, True)
    for sx in (-1, 1):
        s.eye(200 + sx * 40, 262 + b, 17, a["blink"], color="#3a2a1a")
        s.ell("#ffb3b3", 200 + sx * 74, 292 + b, 12, 8, True)
    s.mouth(200, 292 + b, 10)


def moogon(s, a):  # Мөөгөн — walking mushroom teen
    b = a["bob"]
    for sx in (-1, 1):
        s.ell("#f4e8cc", 200 + sx * 92, 280 + b + sx * a["sway"] * .5, 20, 28)
    s.poly("#f4e8cc", [(150, 340), (146, 220 + b), (254, 220 + b), (250, 340)], it=2)
    feet(s, "#e8d8b0", 200, 342, 80)
    s.ell("#e0452e", 200, 146 + b, 122, 92)
    for x, y, r in ((144, 126, 20), (228, 96, 18), (250, 150, 14)):
        s.ell("#fff4e0", x, y + b, r, r * .8, True)
    s.poly("#f4e8cc", [(90, 196 + b), (310, 196 + b), (282, 222 + b), (118, 222 + b)], it=1)
    for sx in (-1, 1):
        s.eye(200 + sx * 34, 270 + b, 14, a["blink"], color="#3a2a1a")
        s.ell("#ffb3b3", 200 + sx * 62, 296 + b, 12, 8, True)
    s.mouth(200, 296 + b, 11)


DRAW = {"tsas": tsas, "mushun": mushun, "haiga": haiga, "chuluun": chuluun, "suuder": suuder, "sunsen": sunsen,
        "degdee": degdee, "salhi": salhi, "spor": spor, "moogon": moogon}
