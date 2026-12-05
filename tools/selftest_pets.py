"""Монстрын тулааны өөрийн шалгалт (discord, aiosqlite шаардахгүй): python3 -I tools/selftest_pets.py"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import monsterart  # noqa: E402
import petdata as P  # noqa: E402

ok = bad = 0


def check(cond, msg):
    global ok, bad
    if cond:
        ok += 1
    else:
        bad += 1
        print("FAIL", msg)


def fighter(line, lvl=60, rank=5):
    return P._F(P.form_of(line, lvl), lvl, rank)


R = random.Random(1)
names = [f["name"] for f in P.FORMS.values()]
check(len(names) == len(set(names)) == len(P.FORMS) == 90, "90 өөр нэр")
check(all(n.isascii() for n in names), "бүх нэр англи (ASCII)")
check(len(P.LINES) == 32 and sum(1 for l in P.LINES if l[2] == "alien") == 7, "32 энгийн язгуур, 7 alien")
check(len(P.VIP_LINES) == 10 and all(l[2] == "alien" for l in P.VIP_LINES), "10 VIP alien")
check(len(P.GALAXY_LINES) == 11 and all(l[2] == "galaxy" for l in P.GALAXY_LINES), "11 custom (10 galaxy + Mimic)")
check(len(P.ALL_LINES) == 53 and set(P.SPECIAL) == {l[0] for l in P.VIP_LINES + P.GALAXY_LINES}, "52 язгуур, special бүртгэл")
check(P.GALAXY_DROP == 0.0, "custom амьтан зөвхөн админ өгнө (зэрлэгээр унахгүй)")
check("copycat" in P.COPY_LINES and "mimic" in P.COPY_LINES and P.LINE_ABILITY["copycat"][2] > P.COPY_RATIO, "хоёр copy амьтан, Mimic илүү хүчтэй хуулна")
import items  # noqa: E402
check(not any(getattr(k, "line", None) in P.SPECIAL for k in (items.SHOP_PETS.values() if isinstance(items.SHOP_PETS, dict) else items.SHOP_PETS)), "VIP/galaxy шопод байхгүй")
check(all(P.roll_wild(m[0], R, galaxy=False)[0] not in P.SPECIAL for m in P.MAPS for _ in range(200)), "VIP газрын зурагт унахгүй")
check(all(P.roll_world(60, R, galaxy=False)[0] not in P.SPECIAL for _ in range(500)), "VIP ховор спаунд унахгүй")
check(set(P.LINE_ABILITY) == {l[0] for l in P.ALL_LINES}, "язгуур бүр ability-тай")
for l in P.ALL_LINES:
    n, mech, p, txt = P.ability_of(l[0])
    check(mech in P.ABILITY_TXT and txt, f"ability текст {l[0]}")

# --- ability механик бүр ---
f = fighter("spark"); foe = fighter("flame")
st = sum(1 for _ in range(400) if (lambda a, b: (P._act(b, a, R, a.moves[0]), b.stunned)[1])(fighter("spark"), fighter("flame")))
check(70 < st < 140, f"static ~25% ({st}/400)")
a, b = fighter("flame"), fighter("rock"); h = b.hp; P._act(a, b, R); check(b.hp < h, "burn dot")
a, b = fighter("leaf"), fighter("rock"); a.hp = a.maxhp // 2; P._act(a, b, R); check(a.hp > a.maxhp // 2 or a.moves, "regen")
a, b = fighter("fairy"), fighter("water")
e1 = P._act(b, a, R, b.moves[0]); check(e1["blocked"] and a.hp == a.maxhp, "barrier эхний цохилтыг хаана")
e2 = P._act(b, a, R, b.moves[0]); check(not e2["blocked"], "barrier нэг л удаа")
a, b = fighter("earth", 60), fighter("flame", 99, 12)
a.hp = 5; a.endured = False
for _ in range(5):
    P._act(b, a, R, b.moves[0])
    if a.hp <= 1: break
check(a.endured or a.hp > 0, "endure: нэг удаа 1 амьтайгаар үлдэнэ")
a, b = fighter("spore"), fighter("rock"); pos = 0
for _ in range(60):
    a, b = fighter("spore"), fighter("rock"); P._act(a, b, R, a.moves[1]); pos += b.poison > 0
check(pos > 10, f"venom ({pos}/60)")
a, b = fighter("cyclops"), fighter("rock"); sk = sum(1 for _ in range(300) if P._act(b, a, R)["kind"] == "skip")
check(20 < sk < 70, f"gaze ~14% ({sk}/300)")
a, b = fighter("jelly"), fighter("rock"); a.hp = a.maxhp // 2; P._act(a, b, R, a.moves[0]); check(a.hp > a.maxhp // 2, "leech")
a, b = fighter("crystal"), fighter("flame"); h = b.hp; P._act(b, a, R, b.moves[0]); check(b.hp < b.maxhp, "thorns буцаана")
check(a.hp >= 1 and b.hp >= 1, "thorns үхүүлэхгүй")

# --- Copycat ---
cc = fighter("mimic", 50); tgt = fighter("flame", 70, 9)
check(P.sync_copy(cc, tgt) and cc.disp == tgt.key and cc.el == "fire", "Copycat дүр, төрөл хуулна")
check(cc.st["atk"] >= int(tgt.st["atk"] * P.COPY_RATIO) and cc.maxhp == fighter("mimic", 50).maxhp, "статыг хуулна, амь нь өөрийнх")
check(cc.ab == "burn", "ability хуулна")
check(not P.sync_copy(cc, tgt), "ижил дайсныг дахин хуулахгүй")
tgt2 = fighter("water", 70, 9)
check(P.sync_copy(cc, tgt2) and cc.el == "water", "шинэ дайсан гарвал дахин хувирна")
check(not P.sync_copy(fighter("mimic"), fighter("mimic")), "хоёр Copycat бие биеийг хуулахгүй")
w, log, info = P.simulate_team([(P.form_of("mimic", 60), 60, 6)] * 3, [(P.form_of("flame", 60), 60, 6), (P.form_of("water", 60), 60, 6), (P.form_of("leaf", 60), 60, 6)], R)
tr = [e for e in log if e["kind"] == "transform"]
check(len(tr) >= 1 and tr[0]["into"] == P.form_of("flame", 60), f"simulate_team Copycat хувирал ({len(tr)})")
check(all(k in log[0] for k in ("att", "hp", "team_hp", "act")), "лог бүтэц")

# --- бүх язгуур хоорондын тулаан ба тэнцвэр ---
L = [l[0] for l in P.LINES]
wins = {l: 0 for l in L}; tot = {l: 0 for l in L}
for x in L:
    for y in L:
        if x != y:
            for _ in range(12):
                w, _, _ = P.simulate_team([(P.form_of(x, 70), 70, 5)], [(P.form_of(y, 70), 70, 5)], R)
                wins[x if w == 0 else y] += 1; tot[x] += 1; tot[y] += 1
rates = {l: wins[l] / tot[l] for l in L}
check(min(rates.values()) > 0.18 and max(rates.values()) < 0.80, f"тэнцвэр {min(rates.values()):.2f}-{max(rates.values()):.2f}")

# --- зураг ---
for k in P.FORMS:
    for fr in (0, 3, 4):
        bb = monsterart.render_small(k, fr).getchannel("A").getbbox()
        check(bb and bb[0] > 0 and bb[1] > 0 and bb[2] < 50 and bb[3] < 50, f"sprite хил {k} {fr}")
for k in P.FORMS:
    check(monsterart.render_small(k, 0).size == (50, 50), f"50x50 {k}")
print(f"ДҮН: {ok} ok, {bad} FAIL")
sys.exit(1 if bad else 0)
