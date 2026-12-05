"""Тэжээвэр монстрын өгөгдөл ба тулааны тооцоо. 25 язгуур, язгуур бүр 1-3 хөгжлийн шаттай = 55 өөр дүр.
Зэрэглэл (rank) -F → +SSS, түвшин 1-99, амьтан бүр 5 чадвартай (түвшин ахихад чадал өснө).
Өөр модулиас импортлохгүй (давхар хамаарал үүсгэхгүй)."""
import math
import random

# язгуур: (id, эцсийн дүрийн суурь, төрөл, (1-3 нэр), (1-3 key), түвшин(үнийн коэф), (hp, atk, def, spd), онцлог [үндсэн, хоёрдогч])
# Шат тоо амьтнаас хамаарна: 3 шат (Lv30, Lv60-д хөгжинө), 2 шат (Lv40-д хөгжинө), 1 шат (хөгждөггүй, ганц дүр).
LINES = [
    ("spark", "sparkrat", "electric", ("Zaplet", "Voltris", "Thundrax"), ("tsahil", "tsahilaan", "ayngat"), 1.0, (45, 55, 40, 70), ("work", "crime")),
    ("flame", "drakon", "fire", ("Ignit", "Emberlisk", "Infernox"), ("dul", "dulgur", "luud"), 1.5, (50, 70, 50, 55), ("crime", "work")),
    ("fairy", "bunny", "fairy", ("Glimmy", "Luminel", "Starlune"), ("bumbug", "tuulin", "odot"), 0.9, (50, 45, 50, 55), ("daily", "crime")),
    ("water", "dusal", "water", ("Bubblo", "Streamel", "Tsunamar"), ("dusal", "nuurai", "dalai"), 0.7, (60, 45, 55, 40), ("daily", "work")),
    ("leaf", "navel", "grass", ("Sproutle", "Verdal", "Floralis"), ("nahia", "navch", "modot"), 0.7, (62, 52, 55, 42), ("mine", "daily")),
    ("frost", "frostfox", "ice", ("Chillet", "Rimelle", "Cryolith"), ("tsas", "mushun", "tsasat"), 1.2, (45, 60, 45, 65), ("cash", "mine")),
    ("rock", "golem", "rock", ("Pebblo", "Granitor", "Monolyth"), ("haiga", "chuluun", "hadat"), 1.1, (60, 60, 75, 25), ("mine", "work")),
    ("ghost", "ghost", "ghost", ("Wisplet", "Wraithen", "Spectrion"), ("suuder", "sunsen", "shulamt"), 1.1, (45, 60, 45, 65), ("crime", "cash")),
    ("wind", "windbird", "wind", ("Gustling", "Zephyra", "Tempestra"), ("degdee", "salhi", "shonhor"), 0.9, (52, 62, 46, 75), ("work", "daily")),
    ("spore", "shroom", "poison", ("Sporlet", "Mycelon", "Fungorath"), ("spor", "moogon", "huvd"), 0.6, (62, 56, 52, 40), ("cash", "mine")),
    ("bug", "flutter", "bug", ("Wriggli", "Prismara"), ("horhoi", "erveen"), 0.6, (45, 50, 40, 65), ("daily", "cash")),
    ("sea", "seasnake", "water", ("Ripplet", "Leviathar"), ("gorhi", "tenger"), 1.3, (55, 65, 50, 60), ("crime", "daily")),
    ("night", "darkcat", "dark", ("Gloamlet", "Noctyr"), ("harlag", "haranhui"), 1.3, (45, 70, 45, 70), ("crime", "cash")),
    ("earth", "mole", "ground", ("Terralet", "Geodrill"), ("shoroo", "tsult"), 0.8, (65, 55, 60, 30), ("mine", "work")),
    ("mind", "psyorb", "psychic", ("Optilet", "Psionis"), ("nud", "zunch"), 1.4, (50, 65, 50, 60), ("cash", "daily")),
    # ---- шинэ язгууруудын 2 шатт (бамбаруш -> эцсийн): Монгол нутгийн амьтад ----
    ("leopard", "irves", "ice", ("Flurrik", "Blizzaros"), ("shih", "irves"), 1.4, (50, 70, 45, 75), ("crime", "cash")),
    ("wolf", "huhchono", "wind", ("Galet", "Galeroth"), ("golog", "huhchono"), 1.3, (55, 70, 50, 65), ("work", "crime")),
    ("camel", "temee", "ground", ("Dunelet", "Sandstrider"), ("botgo", "temee"), 0.9, (70, 50, 60, 30), ("daily", "mine")),
    ("yak", "sarlag", "rock", ("Woolet", "Shaggorn"), ("tugal", "sarlag"), 1.0, (75, 60, 70, 25), ("mine", "work")),
    ("carp", "zagaslud", "water", ("Goldlet", "Auralisk"), ("zagashan", "zagaslud"), 1.2, (55, 60, 50, 60), ("cash", "daily")),
    # ---- ганц шатт (хөгждөггүй) ----
    ("mazaalai", "mazaalai", "dark", ("Sandtitan",), ("mazaalai",), 1.2, (80, 70, 70, 35), ("mine", "work")),
    ("tarvaga", "tarvaga", "grass", ("Steppix",), ("tarvaga",), 0.9, (62, 58, 58, 50), ("daily", "cash")),
    ("buga", "buga", "fairy", ("Glimmerhorn",), ("buga",), 1.3, (55, 60, 50, 70), ("daily", "crime")),
    ("tahi", "tahi", "electric", ("Voltmane",), ("tahi",), 1.5, (50, 70, 45, 85), ("work", "cash")),
    ("mangas", "mangas", "fire", ("Brutor",), ("mangas",), 1.6, (70, 80, 60, 45), ("crime", "work")),
    # ---- харь гарагийн (alien) язгуурууд: бүгд өвөрмөц чадвартай, Copycat нь дайсныг хуулж хувирна ----
    ("mimic", "doppelord", "alien", ("Morphlet", "Mimicron", "Doppelord"), ("morphlet", "mimicron", "doppelord"), 1.8, (60, 60, 55, 60), ("crime", "cash")),
    ("saucer", "galaxar", "alien", ("Discle", "Orbitron", "Galaxar"), ("discle", "orbitron", "galaxar"), 1.7, (55, 65, 55, 70), ("work", "daily")),
    ("jelly", "nebulord", "alien", ("Plasmite", "Nebulord"), ("plasmite", "nebulord"), 1.4, (75, 55, 50, 40), ("daily", "mine")),
    ("cyclops", "zorgoth", "alien", ("Zorbit", "Zorgoth"), ("zorbit", "zorgoth"), 1.5, (60, 75, 50, 55), ("crime", "work")),
    ("crystal", "prismarch", "alien", ("Prismite", "Prismarch"), ("prismite", "prismarch"), 1.5, (55, 60, 70, 45), ("mine", "cash")),
    ("orb", "singulon", "alien", ("Singulon",), ("singulon",), 2.0, (80, 70, 70, 30), ("cash", "mine")),
    ("chrono", "chronox", "alien", ("Chronox",), ("chronox",), 2.0, (50, 65, 45, 90), ("cash", "daily")),
]

# ---------------- VIP alien (зөвхөн админ өгнө) ----------------
# Дэлгүүр, газрын зураг, ховор спаун, барих боломжгүй; зарж болохгүй. 10 дүр, бүгд ганц шатт.
VIP_LINES = [
    ("emperor", "vexar", "alien", ("Vexar",), ("vexar",), 4.0, (92, 90, 80, 80), ("cash", "work")),
    ("quasar", "quasarix", "alien", ("Quasarix",), ("quasarix",), 4.0, (80, 100, 70, 85), ("work", "crime")),
    ("voidknight", "nullion", "alien", ("Nullion",), ("nullion",), 4.0, (90, 85, 100, 60), ("mine", "cash")),
    ("solar", "solarix", "alien", ("Solarix",), ("solarix",), 4.0, (88, 98, 70, 80), ("daily", "cash")),
    ("sarcophagus", "cryptor", "alien", ("Cryptor",), ("cryptor",), 4.0, (100, 80, 95, 50), ("mine", "daily")),
    ("phantom", "phantasmo", "alien", ("Phantasmo",), ("phantasmo",), 4.0, (75, 90, 70, 100), ("crime", "cash")),
    ("hivemech", "biotron", "alien", ("Biotron",), ("biotron",), 4.0, (95, 85, 90, 55), ("work", "mine")),
    ("pulsar", "pulsarion", "alien", ("Pulsarion",), ("pulsarion",), 4.0, (80, 95, 65, 98), ("crime", "work")),
    ("rift", "riftwalker", "alien", ("Riftwalker",), ("riftwalker",), 4.0, (78, 90, 72, 100), ("cash", "crime")),
    ("overmind", "overmind", "alien", ("Overmind",), ("overmind",), 4.0, (90, 100, 80, 70), ("cash", "daily")),
]

# ---------------- custom / galaxy (зөвхөн админ өгнө) ----------------
GALAXY_LINES = [
    ("astral", "astraeon", "galaxy", ("Astraeon",), ("astraeon",), 5.0, (95, 95, 90, 85), ("cash", "daily")),
    ("comet", "cometra", "galaxy", ("Cometra",), ("cometra",), 5.0, (80, 95, 70, 100), ("work", "crime")),
    ("nova", "novaryn", "galaxy", ("Novaryn",), ("novaryn",), 5.0, (85, 100, 70, 90), ("crime", "cash")),
    ("eclipse", "eclipsor", "galaxy", ("Eclipsor",), ("eclipsor",), 5.0, (95, 90, 95, 70), ("mine", "cash")),
    ("constellation", "orionyx", "galaxy", ("Orionyx",), ("orionyx",), 5.0, (88, 92, 80, 92), ("daily", "work")),
    ("lunar", "lunavex", "galaxy", ("Lunavex",), ("lunavex",), 5.0, (92, 85, 85, 95), ("daily", "cash")),
    ("zodiac", "zodiarch", "galaxy", ("Zodiarch",), ("zodiarch",), 5.0, (90, 95, 90, 80), ("work", "mine")),
    ("spiral", "galaxion", "galaxy", ("Galaxion",), ("galaxion",), 5.0, (100, 90, 90, 75), ("cash", "mine")),
    ("meteor", "meteorix", "galaxy", ("Meteorix",), ("meteorix",), 5.0, (90, 100, 85, 75), ("crime", "mine")),
    ("aurora", "auroraeth", "galaxy", ("Auroraeth",), ("auroraeth",), 5.0, (92, 88, 85, 98), ("daily", "cash")),
    ("copycat", "mimic", "galaxy", ("Mimic",), ("mimic",), 5.0, (95, 90, 85, 90), ("cash", "crime")),   # copy хийдэг (ability: Perfect Copy)
]
ALL_LINES = LINES + VIP_LINES + GALAXY_LINES            # LINES = зөвхөн энгийн (шоп, газар, ховор спаун)
SPECIAL = {**{l[0]: "vip" for l in VIP_LINES}, **{l[0]: "galaxy" for l in GALAXY_LINES}}
SPECIAL_TXT = {"vip": "👑 VIP alien — зөвхөн админ өгнө", "galaxy": "🌌 Custom — зөвхөн админ өгнө"}
GALAXY_DROP = 0.0                                        # custom амьтан зэрлэгээр унахгүй: зөвхөн админ өгнө


def is_special(line_id: str) -> bool:
    return line_id in SPECIAL


def galaxy_roll(rng=random):
    """Маш ховор: GALAXY_DROP магадлалтай galaxy язгуурын id, эс бөгөөс None."""
    return rng.choice(GALAXY_LINES)[0] if rng.random() < GALAXY_DROP else None

ELEM_EMOJI = {"fire": "🔥", "water": "💧", "grass": "🌿", "electric": "⚡", "ice": "❄️", "rock": "🪨", "ghost": "👻", "wind": "🌪️",
              "poison": "☠️", "bug": "🐛", "dark": "🌙", "ground": "⛰️", "psychic": "🔮", "fairy": "✨", "alien": "👽", "galaxy": "🌌"}
ELEM_NAME = {"fire": "Гал", "water": "Ус", "grass": "Ургамал", "electric": "Цахилгаан", "ice": "Мөс", "rock": "Чулуу", "ghost": "Сүнс",
             "wind": "Салхи", "poison": "Хор", "bug": "Хорхой", "dark": "Харанхуй", "ground": "Шороо", "psychic": "Зөн", "fairy": "Шидэт",
             "alien": "Харь гараг", "galaxy": "Галакси"}
# давуу тал: халдагч -> {хамгаалагч}
BEATS = {
    "fire": {"grass", "ice", "bug"}, "water": {"fire", "rock", "ground"}, "grass": {"water", "rock", "ground"},
    "electric": {"water", "wind", "alien"}, "ice": {"grass", "ground", "wind"}, "rock": {"fire", "ice", "wind", "bug"},
    "ghost": {"ghost", "psychic"}, "wind": {"grass", "bug"}, "poison": {"grass", "fairy"}, "bug": {"grass", "psychic", "dark"},
    "dark": {"ghost", "psychic"}, "ground": {"fire", "electric", "poison", "rock"}, "psychic": {"poison", "alien", "galaxy"}, "fairy": {"dark", "galaxy"},
    "alien": {"ghost", "dark", "ground", "ice"}, "galaxy": {"alien", "ghost", "dark", "bug", "ice", "rock"},
}

STAGE_MULT = (1.0, 1.3, 1.7)          # статын үржвэр
SINGLE_MULT = 1.6                     # ганц шатт (хөгждөггүй) амьтны статын үржвэр: эцсийн хэлбэрээс бага зэрэг сул
PRICE_MULT = (1.0, 2.4, 5.5)          # хэлбэр бүрийн үнэ цэн
BASE_PRICE = 300_000                  # 1.0 түвшний 1-р шатны үнэ
EVOLVE_BY_N = {1: (1,), 2: (1, 40), 3: (1, 30, 60)}      # шатны тоо -> шат бүрт хүрэх түвшин
STAGE_EFF = {1: (1,), 2: (0, 2), 3: (0, 1, 2)}            # статс/үнийн хүснэгт дэх "хүчний шат" (ганц шатт = дунд зэрэг)
EVOLVE_AT = EVOLVE_BY_N[3]
MAX_LEVEL = 99
TEAM_SLOTS = 4
BOX_LIMIT = 60                        # нэг хүний нийт амьтны хязгаар
SELL_RATE = 0.12                      # зарахад үнэ цэнийн хэдэн хувь: барьж зараад мөнгө хэвлэх боломжгүй (бөмбөгний зардалтай ойролцоо)

# ---------------- зэрэглэл F → +SSS ----------------
RANKS = ["-F", "F", "E", "D", "C", "B", "A", "S", "+S", "SS", "+SS", "SSS", "+SSS"]
R = {n: i for i, n in enumerate(RANKS)}          # зэрэглэлийн нэр -> индекс (R["B"] ...)
RANK_EMOJI = ["⚫", "⚪", "🟤", "🟢", "🔵", "🟣", "🟠", "🔴", "🌟", "💎", "💠", "👑", "🏆"]
RANK_STAT = [0.72, 0.80, 0.88, 0.96, 1.05, 1.16, 1.28, 1.42, 1.58, 1.76, 1.96, 2.20, 2.50]
RANK_PRICE = [0.25, 0.4, 0.6, 0.85, 1.2, 1.8, 3.0, 5.0, 8.0, 12.0, 18.0, 26.0, 40.0]
RANK_CATCH = [0.95, 0.90, 0.80, 0.68, 0.55, 0.40, 0.28, 0.17, 0.10, 0.06, 0.035, 0.02, 0.01]
assert len(RANKS) == len(RANK_EMOJI) == len(RANK_STAT) == len(RANK_PRICE) == len(RANK_CATCH)
SHOP_RANK = R["D"]                    # хуучин амьтдыг шилжүүлэх үеийн анхны зэрэглэл


def rank_name(r: int) -> str:
    return RANKS[max(0, min(len(RANKS) - 1, r))]


def rank_tag(r: int) -> str:
    r = max(0, min(len(RANKS) - 1, r))
    return f"{RANK_EMOJI[r]} {RANKS[r]}"


def parse_rank(text: str) -> int | None:
    t = text.strip().upper().replace(" ", "")
    return RANKS.index(t) if t in RANKS else None


# ---------------- түвшин, туршлага ----------------
def xp_for(level: int) -> int:
    n = max(0, level - 1)
    return 20 * n * n + 10 * n


def level_of(xp: int) -> int:
    xp = max(0, int(xp))
    n = int((-10 + math.sqrt(100 + 80 * xp)) / 40)
    while xp_for(n + 2) <= xp:
        n += 1
    while n > 0 and xp_for(n + 1) > xp:
        n -= 1
    return max(1, min(MAX_LEVEL, n + 1))


def stage_of(level: int, line_id: str | None = None) -> int:
    """Тухайн язгуурын түвшний шат (0-ээс). line_id өгөхгүй бол 3 шатт язгуур гэж тооцно."""
    n = len(LINE_BY_ID[line_id][4]) if line_id else 3
    st = 0
    for i, lv in enumerate(EVOLVE_BY_N[n]):
        if level >= lv:
            st = i
    return st


def stage_count(line_id: str) -> int:
    return len(LINE_BY_ID[line_id][4])


def next_evolution(line_id: str, stage: int):
    """(дараагийн хэлбэрийн key, түвшин) эсвэл None (эцсийн хэлбэр)."""
    n = stage_count(line_id)
    if stage + 1 >= n:
        return None
    return LINE_BY_ID[line_id][4][stage + 1], EVOLVE_BY_N[n][stage + 1]


FORMS = {}      # form key -> dict(line, stage, name, base, element, ...)
LINE_BY_ID = {}
for _l in ALL_LINES:
    LINE_BY_ID[_l[0]] = _l
    _n = len(_l[4])
    assert _n == len(_l[3]) and 1 <= _n <= 3, _l[0]
    for _st in range(_n):
        FORMS[_l[4][_st]] = dict(line=_l[0], stage=_st, n=_n, stage_eff=STAGE_EFF[_n][_st], name=_l[3][_st], key=_l[4][_st],
                                 base=_l[1], element=_l[2], tier=_l[5], stats=_l[6], perks=_l[7])
assert len(FORMS) == sum(len(l[4]) for l in ALL_LINES)
# v13-д байсан, одоо устсан дунд шатны form key -> язгуур (хуучин хэрэглэгчийн амьтныг шилжүүлэхэд)
REMOVED_FORMS = {"ervee": "bug", "dalain": "sea", "shonot": "night", "elsen": "earth", "zun": "mind"}


def form_key(line_id: str, stage: int) -> str:
    keys = LINE_BY_ID[line_id][4]
    return keys[min(stage, len(keys) - 1)]


def form_of(line_id: str, level: int) -> str:
    """Тухайн түвшинд амьтны хэлбэрийн key."""
    return form_key(line_id, stage_of(level, line_id))


def form_price(key: str) -> int:
    f = FORMS[key]
    return int(round(BASE_PRICE * f["tier"] * PRICE_MULT[f["stage_eff"]] / 5000) * 5000)


def shop_price(key: str) -> int:
    """Дэлгүүрийн бамбарушийн үнэ (D зэрэглэл)."""
    return int(round(form_price(key) * RANK_PRICE[SHOP_RANK] / 5000) * 5000)


def stats(key: str, level: int, rank: int = SHOP_RANK) -> dict:
    f = FORMS[key]
    hp0, atk0, df0, sp0 = (50 + (v - 50) * 0.55 for v in f["stats"])
    m = (SINGLE_MULT if f["n"] == 1 else STAGE_MULT[f["stage_eff"]]) * (1 + level * 0.04) * RANK_STAT[rank]
    return dict(hp=int((hp0 * 3 + 50) * m), atk=int(atk0 * m), df=int(df0 * m), spd=int(sp0 * m))


def effectiveness(att: str | None, defn: str) -> float:
    if att is None:
        return 1.0
    if defn in BEATS.get(att, ()):
        return 1.5
    if att in BEATS.get(defn, ()):
        return 0.75
    return 1.0


def pet_value(key: str, level: int, rank: int = SHOP_RANK) -> int:
    """Үнэ цэн: хэлбэрийн үнэ x зэрэглэлийн коэф x (0.7 + түвшин x 0.02)."""
    return int(form_price(key) * RANK_PRICE[rank] * (0.7 + level * 0.02))


def sell_value(key: str, level: int, rank: int = SHOP_RANK) -> int:
    return int(pet_value(key, level, rank) * SELL_RATE)


def train_gain(level: int, rng=random) -> int:
    return rng.randint(50 + 6 * level, 80 + 8 * level)


def train_cost(level: int, stage: int) -> int:
    """Сургалтын төлбөр: түвшин, хөгжлийн шатаар өсөнө."""
    return int(round((8_000 + 700 * level) * (stage + 1) / 1000) * 1000)


def battle_xp(my_level: int, foe_level: int, won: bool) -> int:
    if won:
        return 40 + foe_level * 8
    return 15 + max(my_level, foe_level) * 2


# ---------------- чадвар (5 ширхэг, түвшнээр хүчирхэгжинэ) ----------------
# slot: (нээгдэх түвшин, үндсэн хүч, cooldown, төрөл). Монстр бүр эхнээсээ 4 чадвартай, Lv30-д 5-р чадвар нээгдэнэ.
# Чадвар бүр нээгдсэн түвшингээсээ 8 түвшин тутамд +7% хүчирхэгжинэ (дээд талдаа 10 шат).
SLOT_SPEC = [
    (1, 45, 0, "basic"),
    (1, 60, 0, "elem"),
    (1, 0, 4, "util"),
    (1, 80, 2, "elem"),
    (30, 135, 3, "elem"),
]
BASIC_NAME = "Цохилт"
# төрөл -> (эхний дайралт, хэрэгсэл чадвар, хүчтэй дайралт, эцсийн дайралт), хэрэгслийн нөлөө
KITS = {
    "fire": (("Дөлийн цохилт", "Халуун ааш", "Галт шуурга", "Лууны гал"), "boost"),
    "water": (("Усан тийрэлт", "Эдгээх дусал", "Давалгаа", "Далайн уур"), "heal"),
    "grass": (("Навчин хурц", "Нарны тэжээл", "Шугуйн хөвч", "Ойн уур"), "drain"),
    "electric": (("Цахилгаан доргилт", "Цахилгаан тор", "Аянга цохилт", "Тэнгэрийн цахилгаан"), "stun"),
    "ice": (("Цасан сэр", "Мөсөн хуяг", "Цасан шуурга", "Мөстсөн цаг"), "guard"),
    "rock": (("Чулуун шидэлт", "Хадан хуяг", "Хөрсний ан цав", "Уулын уналт"), "guard"),
    "ghost": (("Сүүдрийн хумс", "Сүнсний шимэлт", "Харанхуй дуу", "Сүнслэг хөөлт"), "drain"),
    "wind": (("Салхин зүсэлт", "Хурдны эрч", "Хуй салхи", "Тэнгэрийн жигүүр"), "boost"),
    "poison": (("Хорт тоос", "Хорын шимэлт", "Хөнөөх спор", "Хорт үүл"), "drain"),
    "bug": (("Хатгалт", "Торон хуяг", "Бөөнөөр дайрах", "Хааны бөөгнөрөл"), "guard"),
    "dark": (("Харанхуй сарвуу", "Сүүдэрт хүч", "Шөнийн зүсэлт", "Хар сар"), "boost"),
    "ground": (("Шороон цохилт", "Шороон хана", "Газар хөдлөлт", "Дэлхийн дуудлага"), "guard"),
    "psychic": (("Зөнгийн цохилт", "Сэтгэл татах", "Оюуны долгион", "Од унах"), "stun"),
    "fairy": (("Одот гялбаа", "Шидэт эдгээлт", "Сарны гэрэл", "Тэнгэрийн ерөөл"), "heal"),
    "alien": (("Ion Burst", "Warp Field", "Gravity Crush", "Cosmic Annihilation"), "stun"),
    "galaxy": (("Star Shard", "Nebula Veil", "Black Hole Crush", "Supernova"), "boost"),
}
EFFECT_TXT = {"heal": "эдгээнэ", "guard": "хамгаалалт", "boost": "хүч нэмнэ", "stun": "дайсныг ухаан алдуулна", "drain": "амь сорно"}
BOOST_MULT = 1.3
CRIT_RATE = 0.10
STAB = 1.25


def skill_level(level: int, unlock: int) -> int:
    return min(10, 1 + max(0, level - unlock) // 8)


def moves_of(element: str, level: int) -> list[dict]:
    """Тухайн түвшинд нээгдсэн чадварууд (түвшин ахихад хүч нь нэмэгдэнэ)."""
    names, util = KITS[element]
    out = []
    for i, (unlock, power, cd, kind) in enumerate(SLOT_SPEC):
        if level < unlock:
            continue
        sl = skill_level(level, unlock)
        mult = 1 + 0.07 * (sl - 1)
        if kind == "basic":
            m = dict(name=BASIC_NAME, elem=None, effect=None, kind="atk", power=int(power * mult), cd=cd, acc=100)
        elif kind == "util":
            p = 35 if util in ("stun", "drain") else 0
            m = dict(name=names[1], elem=element if p else None, effect=util, kind="util", power=int(p * mult), cd=cd, acc=100)
        else:
            m = dict(name=names[0] if i == 1 else names[2] if i == 3 else names[3], elem=element, effect=None, kind="atk",
                     power=int(power * mult), cd=cd, acc=100 if i < 4 else 90)
        m["unlock"], m["lvl"] = unlock, sl
        out.append(m)
    return out


def all_moves(element: str) -> list[dict]:
    return moves_of(element, MAX_LEVEL)


def move_text(m: dict) -> str:
    base = f"{m['name']} · хүч {m['power']}" if m["power"] else f"{m['name']} · {EFFECT_TXT[m['effect']]}"
    if m["effect"] and m["power"]:
        base += f" ({EFFECT_TXT[m['effect']]})"
    return base


# ---------------- өвөрмөц чадвар (ability): язгуур бүрт нэг ----------------
# механик -> тайлбар ({p} = хувь). Тулааны логик нь доорх _hit / _act / simulate_team-д.
ABILITY_TXT = {
    "static": "Түүнийг цохисон дайсан {p}% магадлалтай ухаан алдана",
    "burn": "Үйлдэл бүрийн дараа дайсныг шатааж дайсны амийн {p}%-ийг хасна",
    "regen": "Үйлдэл бүрийн дараа амийнхаа {p}%-ийг сэргээнэ",
    "hide": "Авах хохирол {p}%-иар буурна",
    "dodge": "{p}% магадлалтай дайралтаас мултарна",
    "crit": "Эгзэгтэй цохилтын магадлал +{p}%",
    "leech": "Өгсөн хохирлынхоо {p}%-ийг амь болгон авна",
    "thorns": "Авсан хохирлынхоо {p}%-ийг дайсанд буцаана (үхүүлэхгүй)",
    "rage": "Амь 40%-иас доош орвол хүч +{p}%",
    "venom": "Цохилт бүр {p}% магадлалтай дайсанд хор хийнэ (3 үйлдэл)",
    "barrier": "Тулаан бүрийн эхний цохилтыг бүрэн хаана",
    "foresight": "{p}% магадлалтай цохилтыг урьдчилан мэдэж мултарч, хариу цохино",
    "haste": "Тулааны эхний үйлдлийг үргэлж түрүүлж хийнэ",
    "slow": "Дайсны хурдыг {p}%-иар сааруулна",
    "warp": "{p}% магадлалтай нэг дор хоёр үйлдэл хийнэ",
    "freeze": "Цохилт бүр {p}% магадлалтай дайсныг хөлдөөнө",
    "gaze": "Дайсан {p}% магадлалтай үйлдлээ алдана",
    "endure": "Үхмээр цохилтыг нэг удаа 1 амьтайгаар даван туулна",
    "pierce": "Дайсны хамгаалалтын {p}%-ийг үл тоон цохино",
    "execute": "Амь нь 35%-иас доош орсон дайсанд +{p}% хохирол",
    "revive": "Нэг удаа үхэхдээ амийнхаа {p}%-тай амилна",
    "reflect": "{p}% магадлалтай цохилтыг бүхэлд нь дайсан руу буцаана (үхүүлэхгүй)",
    "copy": "Дайсны дүр, төрөл, хүч чадал, ур чадварыг хуулж хувирна. Тоглогчтой тулбал ТЭР ХҮНИЙ ДҮР болж хувирна",
}
# язгуур -> (чадварын нэр, механик, параметр)
LINE_ABILITY = {
    "spark": ("Static Shock", "static", 0.25), "flame": ("Ember Aura", "burn", 0.04), "fairy": ("Glimmer Ward", "barrier", 0),
    "water": ("Slippery Flow", "dodge", 0.12), "leaf": ("Verdant Bloom", "regen", 0.07), "frost": ("Frostbite", "freeze", 0.18),
    "rock": ("Jagged Armor", "thorns", 0.12), "ghost": ("Phase Shift", "dodge", 0.18), "wind": ("Tailwind", "haste", 0),
    "spore": ("Toxic Spores", "venom", 0.50), "bug": ("Sticky Web", "slow", 0.35), "sea": ("Abyssal Drain", "leech", 0.18),
    "night": ("Predator Eyes", "crit", 0.15), "earth": ("Stubborn Core", "endure", 0), "mind": ("Foresight", "foresight", 0.16),
    "leopard": ("Silent Pounce", "haste", 0), "wolf": ("Lunar Howl", "rage", 0.35), "camel": ("Oasis Reserve", "regen", 0.04),
    "yak": ("Shaggy Fortress", "hide", 0.15), "carp": ("Lucky Ripple", "warp", 0.12), "mazaalai": ("Last Stand", "endure", 0),
    "tarvaga": ("Burrow Dive", "dodge", 0.22), "buga": ("Antler Glow", "regen", 0.04), "tahi": ("Thunder Gallop", "warp", 0.10),
    "mangas": ("Berserk Flame", "rage", 0.40),
    # харь гараг
    "mimic": ("Copycat", "copy", 0), "copycat": ("Perfect Copy", "copy", 1.05), "saucer": ("Tractor Beam", "slow", 0.25), "jelly": ("Plasma Absorb", "leech", 0.35),
    "cyclops": ("Hypnotic Gaze", "gaze", 0.12), "crystal": ("Prism Mirror", "thorns", 0.15), "orb": ("Event Horizon", "hide", 0.15),
    "chrono": ("Time Warp", "warp", 0.28),
    # VIP alien
    "emperor": ("Royal Decree", "gaze", 0.22), "quasar": ("Quasar Lance", "pierce", 0.35), "voidknight": ("Null Mirror", "reflect", 0.30),
    "solar": ("Solar Corona", "burn", 0.07), "sarcophagus": ("Eternal Guard", "revive", 0.40), "phantom": ("Mind Phantom", "foresight", 0.30),
    "hivemech": ("Hive Repair", "regen", 0.08), "pulsar": ("Pulse Frenzy", "crit", 0.30), "rift": ("Rift Step", "warp", 0.35),
    "overmind": ("Mind Crush", "execute", 0.50),
    # galaxy
    "astral": ("Starlight Aegis", "hide", 0.30), "comet": ("Comet Rush", "haste", 0), "nova": ("Supernova", "rage", 0.60),
    "eclipse": ("Total Eclipse", "gaze", 0.25), "constellation": ("Star Chart", "crit", 0.30), "lunar": ("Moon Veil", "dodge", 0.25),
    "zodiac": ("Zodiac Turn", "warp", 0.30), "spiral": ("Gravity Siphon", "leech", 0.40), "meteor": ("Meteor Shell", "thorns", 0.30),
    "aurora": ("Aurora Rebirth", "revive", 0.50),
}
assert set(LINE_ABILITY) == {l[0] for l in ALL_LINES}, "ability дутуу"


def ability_of(line_id: str):
    """(нэр, механик, параметр, тайлбар)"""
    name, mech, p = LINE_ABILITY[line_id]
    txt = ABILITY_TXT[mech].format(p=int(round(p * 100)))
    if mech == "copy" and p:
        txt += f". Хуулсан статыг {int(round(p * 100))}%-иар авна"
    return name, mech, p, txt


COPY_LINES = tuple(l for l, v in LINE_ABILITY.items() if v[1] == "copy")      # copy хийдэг язгуурууд
COPY_RATIO = 0.92          # Copycat дайсны статын хэдэн хувийг хуулах (өөрийнхөөс илүү бол)
POISON_PCT = 0.04          # хорын хохирол (дайсны дээд амийн хувь) / үйлдэл


# ---------------- баг тулаан ----------------
class _F:
    __slots__ = ("key", "level", "rank", "st", "base_st", "hp", "maxhp", "el", "moves", "cd", "boost", "guard", "stunned",
                 "line", "disp", "ab", "abp", "abname", "copycat", "copied", "shield", "endured", "poison", "ab0", "ratio")

    def __init__(self, key, level, rank):
        self.key, self.level, self.rank = key, level, rank
        self.st = self.base_st = stats(key, level, rank)
        self.hp = self.maxhp = self.st["hp"]
        self.el = FORMS[key]["element"]
        self.moves = moves_of(self.el, level)
        self.cd = {}
        self.boost = 0
        self.guard = 0
        self.stunned = False
        self.line = FORMS[key]["line"]
        self.disp = key                      # дэлгэцэнд харагдах хэлбэр (Copycat хувирахад солигдоно)
        self.abname, self.ab, self.abp = LINE_ABILITY[self.line]
        self.copycat = self.ab == "copy"
        self.ab0 = (self.abname, self.ab, self.abp)          # Copycat-ийн өөрийн чадвар (хувирахаас өмнөх)
        self.ratio = self.abp or COPY_RATIO if self.copycat else 0.0   # дайсны статыг хуулах хувь
        self.copied = None                   # Copycat одоо хэнийг хуулж байгаа
        self.shield = self.ab == "barrier"
        self.endured = False
        self.poison = 0


def transform(me: "_F", foe: "_F"):
    """Copycat: дайсны дүр, төрөл, ур чадвар, чадварыг хуулна. Статыг (өөрийнхөөс илүү бол) COPY_RATIO-оор хуулна. Амь нь өөрийнх хэвээр."""
    me.copied = foe
    me.disp = foe.disp
    me.el = foe.el
    me.moves = moves_of(foe.el, me.level)
    me.cd = {}
    b = me.base_st
    r = me.ratio
    me.st = dict(hp=b["hp"], atk=max(b["atk"], int(foe.st["atk"] * r)), df=max(b["df"], int(foe.st["df"] * r)),
                 spd=max(b["spd"], int(foe.st["spd"] * r)))
    if foe.ab not in (None, "copy"):
        me.abname, me.ab, me.abp = foe.abname, foe.ab, foe.abp
    else:
        me.abname, me.ab, me.abp = me.ab0
    me.shield = me.ab == "barrier"
    me.endured = False


def sync_copy(f: "_F", foe: "_F") -> bool:
    """Copycat шинэ дайсантай тулгарсан бол хувирна. Хувирсан бол True."""
    if f.copycat and f.hp > 0 and foe.hp > 0 and not foe.copycat and f.copied is not foe:
        transform(f, foe)
        return True
    return False


def _choose(f: _F, foe: _F, rng) -> dict:
    avail = [m for m in f.moves if f.cd.get(m["name"], 0) <= 0]
    for m in avail:
        if m["effect"] == "heal" and f.hp / f.maxhp < 0.45:
            return m
    for m in avail:
        e = m["effect"]
        if e == "guard" and f.guard == 0 and rng.random() < 0.45:
            return m
        if e == "boost" and f.boost == 0 and rng.random() < 0.5:
            return m
        if e in ("stun", "drain") and rng.random() < 0.4:
            return m
    atk = [m for m in avail if m["kind"] == "atk"] or [f.moves[0]]
    best = max(atk, key=lambda m: m["power"] * effectiveness(m["elem"], foe.el))
    return best if rng.random() < 0.7 else rng.choice(atk)


def _hit(att: _F, tgt: _F, power: int, elem, rng):
    eff = effectiveness(elem, tgt.el)
    atk = att.st["atk"] * (BOOST_MULT if att.boost > 0 else 1.0)
    if att.ab == "rage" and att.hp / att.maxhp < 0.4:
        atk *= 1 + att.abp
    stab = STAB if elem and elem == att.el else 1.0
    crit = rng.random() < CRIT_RATE + (att.abp if att.ab == "crit" else 0.0)
    df = tgt.st["df"] * (1 - att.abp if att.ab == "pierce" else 1.0)
    dmg = power / 100 * atk / max(1.0, df) * tgt.maxhp * 0.22 * eff * stab * rng.uniform(0.8, 1.1) * (1.5 if crit else 1.0)
    if att.ab == "execute" and tgt.hp / tgt.maxhp < 0.35:
        dmg *= 1 + att.abp
    if tgt.ab == "hide":
        dmg *= 1 - tgt.abp
    if tgt.guard > 0:
        dmg *= 0.5
        tgt.guard -= 1
    return max(1, int(dmg)), eff, crit


def _act(me: "_F", foe: "_F", rng, m: dict | None = None, floor: int = 0) -> dict:
    """Нэг үйлдэл. m өгөөгүй бол автоматаар сонгоно. floor>0 бол дайсны HP энэ утгаас доош буухгүй (барих боломжтой байлгана).
    Буцаах: ev {move, kind, dmg, heal, eff, crit, miss, blocked, counter, dot, regen, note, ko, over}"""
    for k in list(me.cd):
        me.cd[k] = max(0, me.cd[k] - 1)
    ev = dict(move="", kind="atk", dmg=0, heal=0, eff=1.0, crit=False, miss=False, blocked=False, counter=0, dot=0, regen=0,
              note="", ko=False, over=False)
    if me.stunned:
        me.stunned = False
        ev.update(move="Ухаан алдсан", kind="skip")
        return ev
    if foe.ab == "gaze" and rng.random() < foe.abp:
        ev.update(move=foe.abname, kind="skip", note="gaze")
        return ev
    if m is None:
        m = _choose(me, foe, rng)
    ev["move"] = m["name"]
    me.cd[m["name"]] = m["cd"] + 1 if m["cd"] else 0
    if m["effect"] == "heal":
        amt = int(me.maxhp * (0.25 + 0.02 * (m["lvl"] - 1)))
        gain = min(amt, me.maxhp - me.hp)
        me.hp += gain
        ev.update(kind="heal", heal=gain)
    elif m["effect"] == "guard":
        me.guard = 2
        ev.update(kind="guard")
    elif m["effect"] == "boost":
        me.boost = 3
        ev.update(kind="boost")
    else:
        if rng.random() * 100 >= m["acc"]:
            ev.update(miss=True)
        elif foe.ab == "barrier" and foe.shield:
            foe.shield = False
            ev.update(miss=True, blocked=True, note="barrier")
        elif foe.ab in ("dodge", "foresight") and rng.random() < foe.abp:
            ev.update(miss=True, note=foe.ab)
            if foe.ab == "foresight":                      # хариу цохилт: үхүүлэхгүй
                c = _hit(foe, me, 40, foe.el, rng)[0]
                c = min(c, me.hp - 1) if me.hp > 1 else 0
                me.hp -= c
                ev["counter"] = c
        elif foe.ab == "reflect" and rng.random() < foe.abp:
            back = min(_hit(me, foe, m["power"], m["elem"], rng)[0], max(0, me.hp - 1))
            me.hp -= back
            ev.update(miss=True, note="reflect", counter=back)
        else:
            dmg, eff, crit = _hit(me, foe, m["power"], m["elem"], rng)
            if foe.ab == "endure" and not foe.endured and not floor and foe.hp - dmg <= 0:
                dmg = max(0, foe.hp - 1)
                foe.endured = True
                ev["note"] = "endure"
            if foe.hp - dmg <= floor - 1 + (0 if floor else 1):
                ev["over"] = True
            foe.hp = max(floor, foe.hp - dmg)
            ev.update(dmg=dmg, eff=eff, crit=crit)
            if m["effect"] == "drain":
                g = min(int(dmg * 0.4), me.maxhp - me.hp)
                me.hp += g
                ev.update(kind="drain", heal=g)
            elif m["effect"] == "stun":
                if rng.random() < 0.5:
                    foe.stunned = True
                ev.update(kind="stun")
            # ---- чадварын нөлөө ----
            if foe.ab == "thorns" and dmg > 1:
                back = min(int(dmg * foe.abp), me.hp - 1)
                me.hp -= max(0, back)
                ev["counter"] = max(0, back)
            if foe.ab == "static" and rng.random() < foe.abp:
                me.stunned = True
            if me.ab == "freeze" and rng.random() < me.abp:
                foe.stunned = True
            if me.ab == "venom" and rng.random() < me.abp:
                foe.poison = 3
            if me.ab == "leech":
                g = min(int(dmg * me.abp), me.maxhp - me.hp)
                if g > 0:
                    me.hp += g
                    ev["heal"] += g
    if me.boost > 0 and m["kind"] == "atk":
        me.boost -= 1
    # ---- үйлдлийн төгсгөл: шатаалт, хор, сэргэлт ----
    if foe.hp > 0:
        dot = 0
        if me.ab == "burn":
            dot += max(1, int(foe.maxhp * me.abp))
        if me.ab == "venom" and foe.poison > 0:
            dot += max(1, int(foe.maxhp * POISON_PCT))
            foe.poison -= 1
        if dot:
            foe.hp = max(floor, foe.hp - dot)
            ev["dot"] = dot
    if me.ab == "regen" and 0 < me.hp < me.maxhp:
        g = min(max(1, int(me.maxhp * me.abp)), me.maxhp - me.hp)
        me.hp += g
        ev["regen"] = g
    if foe.hp <= 0 and foe.ab == "revive" and not foe.endured and not floor:
        foe.endured = True
        foe.hp = max(1, int(foe.maxhp * foe.abp))
        ev["note"] = "revive"
    ev["ko"] = foe.hp <= 0
    return ev


def simulate_team(team_a, team_b, rng=random, max_rounds=120):
    """team_*: [(form_key, level, rank), ...]. Амьд үлдсэн тал ялна.
    Буцаах: (ялагч 0|1, лог, info). Лог бүр: att, ai, di, move, kind, dmg, heal, eff, crit, miss, blocked, ko, act=[ia,ib],
    hp=[идэвхтэй A, идэвхтэй B], team_hp=[[..],[..]]. kind="transform" бол Copycat хувирсан (into = шинэ дүрийн key)."""
    sides = [[_F(*t) for t in team_a], [_F(*t) for t in team_b]]
    act = [0, 0]
    log = []
    info = dict(maxhp=[[f.maxhp for f in s] for s in sides], keys=[[f.key for f in s] for s in sides],
                levels=[[f.level for f in s] for s in sides], ranks=[[f.rank for f in s] for s in sides],
                abilities=[[f.abname for f in s] for s in sides])

    def snapshot():
        return [[f.hp for f in s] for s in sides]

    def alive(s):
        return any(f.hp > 0 for f in sides[s])

    def advance(s):
        for i, f in enumerate(sides[s]):
            if f.hp > 0:
                act[s] = i
                return True
        return False

    def push(ev, s):
        ev.update(att=s, ai=act[s], di=act[1 - s])
        ev["hp"] = [sides[0][act[0]].hp, sides[1][act[1]].hp]
        ev["team_hp"] = snapshot()
        ev["act"] = [act[0], act[1]]
        log.append(ev)

    def sync():
        """Copycat-ууд шинэ дайсныг хуулна (тулаан эхлэхэд ба дайсан солигдоход)."""
        for s in (0, 1):
            me, foe = sides[s][act[s]], sides[1 - s][act[1 - s]]
            if sync_copy(me, foe):
                ev = dict(move="Transform", kind="transform", dmg=0, heal=0, eff=1.0, crit=False, miss=False, blocked=False,
                          counter=0, dot=0, regen=0, note="", ko=False, over=False, into=foe.disp, foe_side=1 - s)
                push(ev, s)

    def speed(s, rnd):
        me, foe = sides[s][act[s]], sides[1 - s][act[1 - s]]
        v = me.st["spd"] + rng.random()
        if foe.ab == "slow":
            v *= 1 - foe.abp
        if rnd == 0 and me.ab == "haste":
            v += 100000
        return v

    sync()
    for rnd in range(max_rounds):
        order = [0, 1] if speed(0, rnd) >= speed(1, rnd) else [1, 0]
        for s in order:
            if not (alive(0) and alive(1)):
                break
            for extra in (0, 1):
                me, foe = sides[s][act[s]], sides[1 - s][act[1 - s]]
                if me.hp <= 0 or foe.hp <= 0:
                    break
                ev = _act(me, foe, rng)
                if extra:
                    ev["note"] = ev["note"] or "warp"
                if foe.hp <= 0:
                    ev["ko"] = True
                push(ev, s)
                if foe.hp <= 0:
                    advance(1 - s)
                    sync()
                    break
                if extra or me.ab != "warp" or rng.random() >= me.abp:
                    break
        if not (alive(0) and alive(1)):
            break
    if alive(0) != alive(1):
        winner = 0 if alive(0) else 1
    else:
        fr = [sum(f.hp for f in s) / max(1, sum(f.maxhp for f in s)) for s in sides]
        winner = 0 if fr[0] >= fr[1] else 1
    return winner, log, info


def simulate(key_a, lvl_a, key_b, lvl_b, rank_a=SHOP_RANK, rank_b=SHOP_RANK, rng=random):
    """1-1 тулаан (баг тулааны хялбар хувилбар). Буцаах: (ялагч, лог, [статс A, статс B])."""
    w, log, info = simulate_team([(key_a, lvl_a, rank_a)], [(key_b, lvl_b, rank_b)], rng)
    return w, log, [stats(key_a, lvl_a, rank_a), stats(key_b, lvl_b, rank_b)]


# ---------------- барих бөмбөг ----------------
# (key, нэр, түвшин, үнэ, барих нэмэлт коэф, emoji)
BALLS = [
    ("ball_stone", "Чулуун бөмбөг", 1, 10_000, 1.00, "⚪"),
    ("ball_bronze", "Хүрэл бөмбөг", 10, 30_000, 1.00, "🟤"),
    ("ball_iron", "Төмөр бөмбөг", 20, 80_000, 1.02, "⚫"),
    ("ball_silver", "Мөнгөн бөмбөг", 30, 180_000, 1.05, "🔘"),
    ("ball_gold", "Алтан бөмбөг", 45, 400_000, 1.08, "🟡"),
    ("ball_crystal", "Болор бөмбөг", 60, 900_000, 1.12, "🔷"),
    ("ball_diamond", "Очир бөмбөг", 75, 2_000_000, 1.18, "💠"),
    ("ball_star", "Одот бөмбөг", 85, 4_500_000, 1.25, "🌟"),
    ("ball_sky", "Тэнгэр бөмбөг", 95, 9_000_000, 1.35, "🔮"),
    ("ball_legend", "Домог бөмбөг", 99, 20_000_000, 1.50, "👑"),
]
BALL_BY_KEY = {b[0]: b for b in BALLS}


def hp_catch_factor(hp_frac: float) -> float:
    """Бүрэн эрүүл амьтан маш бага (4%), шархадсан нь өндөр магадлалтай баригдана."""
    hp_frac = max(0.0, min(1.0, hp_frac))
    return 0.04 + 1.5 * (1 - hp_frac) ** 2


def catch_chance(ball_key: str, wild_level: int, rank: int, hp_frac: float = 1.0) -> float:
    """Бөмбөгний түвшин амьтнаас өндөр, зэрэглэл нам, амьтан шархадсан байх тусам амархан баригдана."""
    _, _, blv, _, bonus, _ = BALL_BY_KEY[ball_key]
    diff = blv - wild_level
    f = min(1.6, 1 + diff / 60) if diff >= 0 else max(0.05, 1 + diff / 25)
    return max(0.002, min(0.95, RANK_CATCH[rank] * f * bonus * hp_catch_factor(hp_frac)))


def tame_chance(rank: int) -> float:
    """Тулалдаж ялсны дараа ноён болгох маш бага магадлал."""
    return 0.03 * RANK_CATCH[rank] / RANK_CATCH[0]


# ---------------- газрын зураг (түвшнээр эрэмбэлсэн) ----------------
# (key, нэр, emoji, доод түвшин, дээд түвшин, язгуурууд)
MAPS = [
    ("meadow", "Ногоон хөндий", "🌾", 1, 10, ("leaf", "bug", "fairy", "wind", "tarvaga")),
    ("lake", "Тунгалаг нуур", "🏞️", 10, 20, ("water", "sea", "leaf", "bug", "carp", "jelly")),
    ("cliff", "Хөндлөн хад", "⛰️", 20, 30, ("rock", "earth", "spark", "spore", "tarvaga", "crystal")),
    ("snow", "Цасан нуруу", "❄️", 30, 40, ("frost", "wind", "rock", "mind", "leopard", "yak", "saucer")),
    ("forest", "Харанхуй ой", "🌲", 40, 50, ("night", "ghost", "spore", "bug", "buga", "wolf", "mimic", "cyclops")),
    ("desert", "Цөлийн хаалга", "🏜️", 50, 60, ("earth", "flame", "spark", "wind", "camel", "tahi", "mazaalai", "mimic", "saucer")),
    ("volcano", "Галт уул", "🌋", 60, 70, ("flame", "rock", "earth", "night", "mangas", "crystal")),
    ("abyss", "Далайн гүн", "🌊", 70, 80, ("sea", "water", "frost", "mind", "carp", "jelly", "orb")),
    ("grave", "Сүнсний хөндий", "🪦", 80, 90, ("ghost", "night", "mind", "spore", "wolf", "cyclops", "chrono", "orb")),
    ("peak", "Домгийн оргил", "🌌", 90, 99, tuple(l[0] for l in LINES)),
]
MAP_BY_KEY = {m[0]: m for m in MAPS}


def map_req(m) -> int:
    """Газрын зурагт орох багийн тэргүүн амьтны хамгийн бага түвшин."""
    return max(1, m[3] - 5)


def rank_weights(map_idx: int) -> list[float]:
    c = 1.4 + map_idx * 0.55            # -F нь хамгийн нам (индекс 0), F-ээс эхлээд голлоно
    w = [math.exp(-((r - c) ** 2) / (2 * 1.3 ** 2)) for r in range(len(RANKS))]
    # ховор өндөр зэрэглэл: зөвхөн ахисан газрын зурагт маш бага
    for r in range(R["SS"], len(RANKS)):
        w[r] *= 0.25 * (map_idx / (len(MAPS) - 1)) ** 2
    return w


def roll_wild(map_key: str, rng=random, galaxy: bool = True):
    """Газрын зураг дээрх зэрлэг амьтан: (line_id, level, rank). galaxy=True бол GALAXY_DROP магадлалтай galaxy язгуур унаж болно."""
    mi = [m[0] for m in MAPS].index(map_key)
    m = MAPS[mi]
    line = (galaxy_roll(rng) if galaxy else None) or rng.choice(m[5])
    level = rng.randint(m[3], m[4])
    rank = rng.choices(range(len(RANKS)), weights=rank_weights(mi))[0]
    if rng.random() < 0.008 * (mi / (len(MAPS) - 1)) ** 3:   # домог олдвор: SS ... +SSS (зөвхөн хамгийн ахисан газарт)
        rank = rng.choices((R["SS"], R["+SS"], R["SSS"], R["+SSS"]), weights=(60, 28, 10, 2))[0]
    return line, level, rank


# ---------------- 12-72 цагийн ховор амьтан ----------------
WORLD_MIN_H, WORLD_MAX_H = 12, 72
WORLD_LIFETIME = 3 * 3600


def world_rank_for_wait(hours: float) -> int:
    """Хүлээсэн хугацаа урт байх тусам зэрэглэл өндөр: 12-30ц B, 30-48ц A, 48-66ц S, 66-72ц +S."""
    return R["B"] if hours < 30 else R["A"] if hours < 48 else R["S"] if hours < 66 else R["+S"]


def world_level_for_rank(rank: int, rng=random) -> int:
    lo, hi = {R["B"]: (25, 45), R["A"]: (45, 65), R["S"]: (65, 85), R["+S"]: (85, 99)}[rank]
    return rng.randint(lo, hi)


def roll_world(wait_hours: float, rng=random, galaxy: bool = True):
    rank = world_rank_for_wait(wait_hours)
    return (galaxy_roll(rng) if galaxy else None) or rng.choice(LINES)[0], world_level_for_rank(rank, rng), rank


def find_line(text: str) -> str | None:
    """Язгуурын id эсвэл хэлбэрийн нэрээр (том жижиг ялгахгүй) язгуур олно. Давхцвал/олдохгүй бол None."""
    t = text.strip().lower()
    if not t:
        return None
    exact = {f["line"] for f in FORMS.values() if f["name"].lower() == t or f["key"] == t}
    if len(exact) == 1:
        return exact.pop()
    if t in LINE_BY_ID:
        return t
    part = {f["line"] for f in FORMS.values() if f["name"].lower().startswith(t)} | {l for l in LINE_BY_ID if l.startswith(t)}
    return part.pop() if len(part) == 1 else None


def world_hp_frac(tries: int) -> float:
    """Ховор амьтныг олон хүн дайрах тусам ядарч, барихад амар болно."""
    return max(0.25, 1 - tries / 60)


# ---------------- эхлэгчийн багц ----------------
STARTERS = ("spark", "flame", "water", "leaf", "earth")
STARTER_LEVEL = 5
STARTER_RANK = R["E"]
STARTER_BALLS = ("ball_stone", 5)
