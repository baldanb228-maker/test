"""Эдийн засгийн шалгалт (v17): хайрцгийн үнэ цэн, revive зарах хориг, casino тэнцвэр. Ажиллуулах: python3 -I tools/selftest_econ.py"""
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import balance  # noqa: E402
import items as I  # noqa: E402
import utils  # noqa: E402

ok = fail = 0


def check(cond, name, extra=""):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print("FAIL:", name, extra)


# ---- хайрцаг: хүлээгдэх үнэ цэн (хамгийн азтай тоглогч дээр ч) үнээсээ бага
boxes = [b for b in I.BOXES if I.box_ev(b.key) is not None]
check(len(boxes) >= 11, "11+ энгийн хайрцаг", len(boxes))
for b in boxes:
    for luck in (0, 30, I.BOX_LUCK):
        ev = I.box_ev(b.key, luck)
        check(ev <= b.price * (I.BOX_RTP + 0.005), f"EV {b.key} luck={luck}", f"{ev:,.0f} / {b.price:,}")
check(I.ITEMS["food_box"].price >= 40_000 and I.box_ev("food_box", 0) < I.ITEMS["food_box"].price, "food_box +EV биш")
check(all(I.ITEMS[b.key].price == b.price for b in I.BOXES), "ITEMS дахь хайрцгийн үнэ тааралдана")
# ---- Монте-Карло: premium_box болон box бодитоор алдагдалтай (revive-гүй)
def mc(key, n=20000):
    spec = I.BOX_SPEC[key]
    tot = 0
    for _ in range(n):
        if spec[0] != "loot":
            continue
        rev = spec[3]
        if rev and random.random() < rev:
            continue                                   # revive: дэлгүүрт зарагдахгүй
        if key == "box" and random.random() < 0.15:
            continue
        k = random.randint(*spec[1])
        tot += sum(it.sell_price for it in I.random_loot(k, spec[2]))
    return tot / n
for key in ("box", "premium_box", "lucky_box"):
    check(mc(key) < I.ITEMS[key].price, f"MC {key} алдагдалтай", f"{mc(key):,.0f} vs {I.ITEMS[key].price:,}")
# ---- revive
check("revive" in I.NO_SELL, "revive зарагдахгүй")
check(I.transfer_value(I.ITEMS["revive"], 3) == 0, "revive бэлэгт 0 үнэ цэн")
check(I.transfer_value(I.ITEMS[I.JEWELS[-1].key], 2) == I.JEWELS[-1].sell_price * 2, "үнэт эдлэл бэлэгт үнэ цэнтэй")
check(all(I.transfer_value(b, 5) == 0 for b in I.BALLS), "бөмбөг бэлэгт 0 үнэ цэн")
check("%" not in I.ITEMS["premium_box"].desc and "Revive" not in I.ITEMS["premium_box"].desc, "premium_box тайлбарт магадлал гарахгүй")
check("%" not in I.ITEMS["box"].desc and "%" not in I.ITEMS["lucky_box"].desc, "box, lucky_box тайлбарт магадлал гарахгүй")
# ---- casino
check(utils.MAX_BET == 500_000, "дээд бооцоо 500,000", utils.MAX_BET)
check(utils.TRANSFER_LIMIT == 1_000_000 and utils.TRANSFER_WINDOW == 7 * 86400, "шилжүүлгийн хязгаар")
check(balance.auto_heat(0, 0) == 0 and balance.auto_heat(150_000, 0) == 0, "бага ашигт тэнцвэр хэрэггүй")
check(balance.auto_heat(10**9, 10**9) == balance.MAX_AUTO, "дээд хэмжээ")
hs = [balance.auto_heat(n, 0) for n in range(0, 3_000_000, 100_000)]
check(hs == sorted(hs), "ашиг өсөх тусам heat буурахгүй")
check(balance.edge_of(0, 0, 40) == -0.4 and balance.edge_of(0, 0, -40) == 0.4, "админ luck чиглэл")
check(balance.edge_of(10**9, 10**9, 90) == balance.MAX_AUTO - 0.9, "luck ба heat нийлнэ")
check(abs(balance.edge_of(0, 0, 500) + 0.9) < 1e-9, "luck хязгаартай")


def rate(edge, n=60000, p=0.49):
    rng = random.Random(7)
    return sum(balance.reroll(edge, lambda: rng.random() < p, bool, rng) for _ in range(n)) / n


r0, rh, rl = rate(0.0), rate(0.5), rate(-0.5)
check(abs(r0 - 0.49) < 0.01, "edge=0 өөрчлөлтгүй", r0)
check(0.34 < rh < 0.40, "edge=+0.5 хожих магадлал буурна", rh)
check(0.60 < rl < 0.66, "edge=-0.5 хожих магадлал өснө", rl)
# хэт ашигтай тоглогч: coinflip-ийн хүлээгдэх ашиг (payout x2) heat-ээр сөрөг болно
for edge, bound in ((0.25, -0.10), (0.5, -0.20)):
    ev = rate(edge) * 2 - 1
    check(ev < bound, f"heat={edge} дээр coinflip EV {bound}-аас бага", ev)
print(f"ДҮН: {ok} ok, {fail} FAIL")
sys.exit(1 if fail else 0)
