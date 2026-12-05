import random
import re
from dataclasses import dataclass, replace

import petdata

SELL_RATE = 0.9  # дэлгүүрт буцааж зарахад үнийн 90%

KIND_EMOJI = {"house": "🏠", "food": "🍽️", "jewel": "💎", "metal": "⛏️", "tool": "🛡️",
              "digital": "📱", "clothes": "👕", "car": "🚗", "realty": "🏘️", "box": "🎁", "ball": "🔮"}


@dataclass(frozen=True)
class Item:
    key: str  # ID: qbuy <ID>
    name: str  # монгол нэр
    en: str
    price: int
    kind: str  # house | food | jewel | metal | tool
    emoji: str = "📦"
    desc: str = ""
    stock: int | None = None  # нөөцийн дээд хэмжээ (None = хязгааргүй)
    restock_days: int = 1  # нөөц хэдэн хоногт нэг шинэчлэгдэх (1 = өдөр бүр)
    placeable: bool = False  # байшинд байрлуулж болох эсэх
    stars: int = 0  # хоол: 1-5 од
    feeds_days: float = 0.0  # хоол: хэдэн хоногийн хоол
    strength: int = 0  # хоол: нэмэх хүч
    slot: str = ""  # хувцас: hat | top | bottom | shoes | acc
    color: str = ""  # хувцас: зурагт ашиглах өнгө (hex)
    bonus: float = 0.0  # машин: ажлын цалингийн нэмэгдэл (0.05 = 5%)
    style: str = ""  # хувцас: зурах хэв маяг (tee, jeans, cap ...)
    level: int = 0  # машин: 1-99 түвшин

    @property
    def sell_price(self) -> int:
        return int(self.price * SELL_RATE)


def _slug(en: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", en.lower()).strip("_")


# ---------- гэр ахуйн бараа (хулгайгаар олдох, дэлгүүрт зарагдах) ----------
_HOUSE_RAW = [
    ("Хутга", "Knife", 8_000),
    ("Халбага", "Spoon", 1_500),
    ("Сэрээ", "Fork", 1_500),
    ("Таваг", "Plate", 3_000),
    ("Аяга", "Cup", 2_500),
    ("Төгнө", "Kettle", 25_000),
    ("Сандал", "Chair", 40_000),
    ("Ширээ", "Table", 90_000),
    ("Орон", "Bed", 250_000),
    ("Дэр", "Pillow", 12_000),
    ("Хөнжил", "Blanket", 45_000),
    ("Шүүгээ", "Cabinet", 180_000),
    ("Хувцасны шкаф", "Wardrobe", 250_000),
    ("Толь", "Mirror", 20_000),
    ("Хөшиг", "Curtain", 30_000),
    ("Хивс", "Carpet", 150_000),
    ("Цаг", "Wall clock", 18_000),
    ("Зураг", "Picture frame", 15_000),
    ("Ваар", "Vase", 35_000),
    ("Ламп", "Lamp", 28_000),
    ("Телевиз", "TV", 450_000),
    ("Компьютер", "Computer", 600_000),
    ("Утас", "Phone", 400_000),
    ("Хөргөгч", "Fridge", 500_000),
    ("Бичил долгионы зуух", "Microwave", 120_000),
    ("Плитк", "Stove", 90_000),
    ("Угаагуур", "Sink", 70_000),
    ("Саван", "Soap", 2_000),
    ("Султаа", "Towel", 8_000),
    ("Шүдний сойз", "Toothbrush", 2_500),
    ("Шүдний оо", "Toothpaste", 4_000),
    ("Сам", "Comb", 3_000),
    ("Үсний сэн", "Hairdryer", 55_000),
    ("Шанага", "Ladle", 6_000),
    ("Тогоо", "Pot", 60_000),
    ("Хайруулын таваг", "Frying pan", 35_000),
    ("Хогийн сав", "Trash can", 12_000),
    ("Түлхүүр", "Keys", 5_000),
    ("Түрийвч", "Wallet", 30_000),
    ("Ном", "Book", 15_000),
    ("Дэвтэр", "Notebook", 3_000),
    ("Үзэг", "Pen", 1_000),
    ("Харандаа", "Pencil", 800),
    ("Цүнх", "Bag", 60_000),
    ("Хувцас", "Clothes", 80_000),
    ("Гутал", "Shoes", 100_000),
    ("Оймс", "Socks", 5_000),
    ("Цэнэглэгч", "Charger", 20_000),
    ("Чихэвч", "Headphones", 90_000),
    ("Спикер", "Speaker", 110_000),
    ("Хайч", "Scissors", 6_000),
    ("Скоч", "Tape", 2_500),
    ("Эм", "Medicine", 15_000),
    ("Термос", "Thermos", 40_000),
    ("Усны сав", "Water bottle", 12_000),
    ("Сүрчиг", "Perfume", 120_000),
    ("Цаг (бугуйн)", "Wristwatch", 200_000),
    ("Нүдний шил", "Glasses", 75_000),
    ("Маск", "Mask", 1_500),
    ("Дэнлүү", "Flashlight", 18_000),
    ("Батерей", "Battery", 3_500),
    ("Шүүр", "Broom", 8_000),
    ("Шапк", "Cap", 22_000),
    ("Ханцуйвч", "Gloves", 25_000),
    ("Бүс", "Belt", 30_000),
    ("Тоглоом", "Toy", 25_000),
    ("Шатар", "Chess", 35_000),
    ("Хөзөр", "Playing cards", 5_000),
    ("Сэтгүүл", "Magazine", 4_000),
    ("Газар зүйн зураг", "Map", 12_000),
    ("Дуран", "Binoculars", 150_000),
    ("Оёдлын иж бүрдэл", "Sewing kit", 14_000),
    ("Индүү", "Clothes iron", 45_000),
    ("Тоос сорогч", "Vacuum cleaner", 220_000),
    ("Орон орны бүтээлэг", "Bedspread", 65_000),
    ("Салфетка", "Napkin", 1_000),
    ("Сав таваг угаагч", "Dish soap", 3_500),
    ("Порлон", "Sponge", 1_200),
    ("Картон хайрцаг", "Cardboard box", 4_000),
    ("Тэвш", "Tray", 15_000),
    ("Бортого", "Jar", 6_000),
    ("Лоонх", "Bottle", 3_000),
    ("Шилэн аяга", "Glass", 4_000),
    ("Бэлэгний хайрцаг", "Gift box", 10_000),
    ("Лаа", "Candle", 4_500),
    ("Шүдэнз", "Matches", 800),
    ("Асагуур", "Lighter", 5_000),
    ("Алх", "Hammer", 28_000),
    ("Дээс", "Rope", 8_000),
    ("Тэгш өнцөгт", "Ruler", 2_000),
    ("Тооны машин", "Calculator", 25_000),
    ("Ургамал", "Plant", 20_000),
    ("Цэцгийн ваар", "Flower pot", 18_000),
    ("Будаг", "Paint", 35_000),
    ("Сонин", "Newspaper", 1_500),
    ("Зургийн цомог", "Photo album", 22_000),
    ("Мөнгөний сав", "Piggy bank", 14_000),
    ("Шүхэр", "Umbrella", 30_000),
    ("Цоож", "Lock", 16_000),
    ("Тэмдэглэлийн дэвтэр", "Diary", 9_000),
    ("Зүү", "Needle", 1_000),
]

_PLACEABLE = {
    "Chair", "Table", "Bed", "Pillow", "Blanket", "Cabinet", "Wardrobe", "Mirror", "Curtain",
    "Carpet", "Wall clock", "Picture frame", "Vase", "Lamp", "TV", "Computer",
    "Fridge", "Microwave", "Stove", "Sink", "Kettle", "Vacuum cleaner", "Speaker",
    "Plant", "Flower pot", "Chess", "Bedspread", "Trash can", "Photo album",
    "Piggy bank", "Clothes iron", "Candle", "Hairdryer",
}

from itememoji import EMO as _NEW_EMOJI  # noqa: E402

_EMOJI = {
    "chair": "🪑", "table": "🍽️", "bed": "🛏️", "pillow": "🛌", "blanket": "🧣",
    "cabinet": "🗄️", "wardrobe": "🚪", "mirror": "🪞", "curtain": "🪟", "carpet": "🟫", "wall_clock": "🕰️",
    "picture_frame": "🖼️", "vase": "🏺", "lamp": "💡", "tv": "📺", "computer": "💻",
    "phone": "📱", "fridge": "🧊", "microwave": "📡", "stove": "🔥", "sink": "🚰",
    "kettle": "🫖", "knife": "🔪", "book": "📖", "keys": "🔑", "wallet": "👛",
    "bag": "👜", "shoes": "👟", "headphones": "🎧", "speaker": "🔊", "glasses": "👓",
    "umbrella": "☂️", "plant": "🪴", "candle": "🕯️", "lighter": "🪔", "hammer": "🔨",
    "lock": "🔒", "toy": "🧸", "chess": "♟️", "playing_cards": "🃏", "binoculars": "🔭",
    "perfume": "🧴", "wristwatch": "⌚", "medicine": "💊", "soap": "🧼", "toothbrush": "🪥",
    "scissors": "✂️", "calculator": "🧮", "battery": "🔋", "flashlight": "🔦",
    "rope": "🪢", "piggy_bank": "🐷", "mask": "😷", "map": "🗺️", "vacuum_cleaner": "🧹",
    "broom": "🧹", "needle": "🪡", "paint": "🎨", "gift_box": "🎁",
}

_DIGITAL_MOVED = {"TV", "Computer", "Phone", "Headphones", "Speaker", "Charger", "Battery", "Calculator"}

HOUSE_ITEMS: list[Item] = []
DIGITAL: list[Item] = []
for _mn, _en, _price in _HOUSE_RAW:
    _k = _slug(_en)
    if _en in _DIGITAL_MOVED:
        DIGITAL.append(
            Item(
                _k, _mn, _en, _price, "digital",
                emoji=_NEW_EMOJI.get(_k) or _EMOJI.get(_k, "📱"),
                desc="Дижитал бараа" + (" · байшинд байрлуулна" if _en in _PLACEABLE else ""),
                stock=5 if _price >= 400_000 else None,
                placeable=_en in _PLACEABLE,
            )
        )
        continue
    HOUSE_ITEMS.append(
        Item(
            _k, _mn, _en, _price, "house",
            emoji=_NEW_EMOJI.get(_k) or _EMOJI.get(_k, "🏠"),
            desc="Гэр ахуйн бараа" + (" · байшинд байрлуулна" if _en in _PLACEABLE else ""),
            stock=5 if _price >= 400_000 else None,
            placeable=_en in _PLACEABLE,
        )
    )

DIGITAL += [
    Item("laptop", "Зөөврийн компьютер", "Laptop", 900_000, "digital", "💻", "Дижитал бараа · байшинд байрлуулна", 5, True),
    Item("nokia", "Nokia (энгийн утас)", "Nokia", 60_000, "digital", "📞", "Энгийн товчлуурт утас · мессеж илгээнэ", 20),
    Item("tablet", "Таблет", "Tablet", 500_000, "digital", "📲", "Дижитал бараа", 5),
    Item("smartwatch", "Ухаалаг цаг", "Smartwatch", 350_000, "digital", "⌚", "Дижитал бараа"),
    Item("camera", "Камер", "Camera", 700_000, "digital", "📷", "Дижитал бараа", 5),
    Item("console", "Тоглоомын консол", "Game console", 800_000, "digital", "🎮", "Дижитал бараа · байшинд байрлуулна", 5, True),
    Item("drone", "Дрон", "Drone", 1_200_000, "digital", "🛸", "Дижитал бараа", 3),
    Item("router", "Роутер", "Router", 60_000, "digital", "📶", "Дижитал бараа"),
]
DIGITAL.sort(key=lambda i: i.price)

# ---------- үнэт эдлэл ----------
JEWELS: list[Item] = [
    Item("ring", "Бөгж", "Ring", 150_000, "jewel", "💍", "Алтан бөгж · Статус", stock=5),
    Item("watch", "Цаг", "Luxury watch", 200_000, "jewel", "🕐", "Үнэт цаг · Статус", stock=5),
    Item("necklace", "Зүүлт", "Necklace", 250_000, "jewel", "📿", "Алтан зүүлт · Статус", stock=5),
    Item("crystal", "Болор", "Crystal", 300_000, "jewel", "🔮", "Ховор болор · Ид шид", stock=5),
    Item("gem", "Эрдэнийн чулуу", "Gem", 500_000, "jewel", "💎", "Нандин эрдэнийн чулуу · Статус", stock=5),
    Item("gold_coin", "Алтан зоос", "Gold coin", 1_000_000, "jewel", "🪙", "Цэвэр алтан зоос · Хөрөнгө", stock=5),
]

# ---------- металл (үнэ нь металлаас хамаарна) ----------
METALS: list[Item] = [
    Item("iron", "Төмөр", "Iron", 5_000, "metal", "🔩", "Энгийн төмөр", stock=30),
    Item("copper", "Зэс", "Copper", 8_000, "metal", "🟠", "Улбар шар зэс", stock=30),
    Item("bronze", "Хүрэл", "Bronze", 12_000, "metal", "🥉", "Хүрэл", stock=25),
    Item("silver", "Мөнгө (silver)", "Silver", 60_000, "metal", "🥈", "Цэвэр мөнгөн металл", stock=15),
    Item("gold", "Алт", "Gold", 250_000, "metal", "🥇", "Цэвэр алт", stock=10),
    Item("platinum", "Цагаан алт", "Platinum", 400_000, "metal", "⬜", "Платина", stock=8),
    Item("diamond", "Алмаз", "Diamond", 800_000, "metal", "💠", "Алмаз", stock=5),
    Item("uranium", "Уран", "Uranium", 1_500_000, "metal", "☢️", "Туйлын ховор уран", stock=3),
]

# ---------- хоол: 1-5 од, од өндөр байх тусам үнэ, цатгах хугацаа нэмэгдэнэ ----------
# (ID, нэр, англи, үнэ, од, цатгах хоног, хүч, emoji)
_FOODS_RAW = [
    ("candy", "Чихэр", "Candy", 5_000, 1, 1, 0, "🍬"),
    ("cookie", "Жигнэмэг", "Cookie", 8_000, 1, 1, 0, "🍪"),
    ("chips", "Чипс", "Chips", 10_000, 1, 1, 0, "🍟"),
    ("milk_tea", "Сүүтэй цай", "Milk tea", 12_000, 1, 1, 0, "🍵"),
    ("bread", "Талх", "Bread", 18_000, 2, 2, 0, "🍞"),
    ("noodles", "Түргэн гоймон", "Instant noodles", 22_000, 2, 2, 0, "🍜"),
    ("bansh", "Банш", "Bansh", 30_000, 2, 3, 0, "🥟"),
    ("buuz", "Бууз", "Buuz", 45_000, 3, 4, 0, "🥟"),
    ("khuushuur", "Хуушуур", "Khuushuur", 50_000, 3, 4, 0, "🥮"),
    ("tsuivan", "Цуйван", "Tsuivan", 70_000, 3, 5, 0, "🍝"),
    ("soup", "Хонины шөл", "Mutton soup", 120_000, 4, 6, 1, "🍲"),
    ("khorkhog", "Хорхог", "Khorkhog", 200_000, 4, 7, 1, "🍖"),
    ("steak", "Стейк", "Steak", 300_000, 5, 7, 2, "🥩"),
    ("boodog", "Боодог", "Boodog", 400_000, 5, 7, 2, "🍖"),
    ("feast", "Баярын хоол", "Feast", 600_000, 5, 7, 3, "🍱"),
]

FOODS: list[Item] = [
    Item(k, mn, en, price, "food", emoji, "", None, False, stars, float(days), strength)
    for (k, mn, en, price, stars, days, strength, emoji) in _FOODS_RAW
]


# ---------- брэнд хувцас (slot бүр тусдаа жагсаалт, үнээр эрэмбэлсэн) ----------
SLOT_NAMES = {"hat": "Малгай", "top": "Цамц", "bottom": "Өмд", "shoes": "Гутал", "acc": "Гоёл чимэглэл"}
SLOT_EMOJI = {"hat": "🧢", "top": "👕", "bottom": "👖", "shoes": "👟", "acc": "🕶️"}

# (ID, нэр, англи, үнэ, slot, өнгө, emoji, хэв маяг)  — хуучин ID-нууд хэвээр
_LEGACY_CLOTHES = [
    ("zara_tee", "Zara футболк", "Zara T-shirt", 35_000, "top", "#e5e7eb", "👕", "tee"),
    ("hm_hoodie", "H&M цамц", "H&M Hoodie", 60_000, "top", "#6b7280", "🧥", "hoodie"),
    ("levis_jeans", "Levi's жийнс", "Levi's Jeans", 90_000, "bottom", "#2563eb", "👖", "jeans"),
    ("nike_cap", "Nike малгай", "Nike Cap", 80_000, "hat", "#111827", "🧢", "cap"),
    ("adidas_pants", "Adidas өмд", "Adidas Pants", 120_000, "bottom", "#111827", "👖", "pants"),
    ("puma_tee", "Puma футболк", "Puma T-shirt", 130_000, "top", "#dc2626", "👕", "tee"),
    ("converse", "Converse гутал", "Converse", 150_000, "shoes", "#f9fafb", "👟", "sneaker"),
    ("nike_air", "Nike Air гутал", "Nike Air", 280_000, "shoes", "#ef4444", "👟", "sneaker"),
    ("deel", "Монгол дээл", "Mongol Deel", 300_000, "top", "#1d4ed8", "🥋", "deel"),
    ("mongol_hat", "Монгол малгай", "Mongol Hat", 250_000, "hat", "#b91c1c", "🎩", "mongolhat"),
    ("mongol_boots", "Монгол гутал", "Mongol Boots", 350_000, "shoes", "#7c2d12", "🥾", "mongolboot"),
    ("adidas_jacket", "Adidas хүрэм", "Adidas Jacket", 400_000, "top", "#0f172a", "🧥", "jacket"),
    ("north_face", "North Face пуховик", "North Face Jacket", 650_000, "top", "#f59e0b", "🧥", "coat"),
    ("supreme_hoodie", "Supreme цамц", "Supreme Hoodie", 900_000, "top", "#b91c1c", "🧥", "hoodie"),
    ("ray_ban", "Ray-Ban шил", "Ray-Ban", 700_000, "acc", "#111827", "🕶️", "glasses"),
    ("gucci_belt", "Gucci бүс", "Gucci Belt", 1_100_000, "acc", "#16a34a", "🪢", "belt"),
    ("lv_bag", "Louis Vuitton цүнх", "Louis Vuitton Bag", 2_500_000, "acc", "#92400e", "👜", "bag"),
    ("balenciaga", "Balenciaga гутал", "Balenciaga Sneakers", 1_600_000, "shoes", "#e5e7eb", "👟", "sneaker"),
    ("gucci_suit", "Gucci костюм", "Gucci Suit", 3_500_000, "top", "#1f2937", "🤵", "suit"),
    ("dior_dress", "Dior даашинз", "Dior Dress", 4_500_000, "top", "#be185d", "👗", "dress"),
    ("armani_pants", "Armani өмд", "Armani Pants", 1_900_000, "bottom", "#1f2937", "👖", "pants"),
    ("hermes_hat", "Hermès малгай", "Hermes Hat", 2_000_000, "hat", "#ea580c", "🎩", "fedora"),
    ("prada_shoes", "Prada гутал", "Prada Shoes", 2_800_000, "shoes", "#0f172a", "👞", "dress"),
]
_BRANDS = [  # (нэр, үнийн үржвэр)
    ("Zara", 1.0), ("H&M", 0.9), ("Uniqlo", 1.0), ("Nike", 1.6), ("Adidas", 1.6), ("Puma", 1.4),
    ("Levi's", 1.5), ("Calvin Klein", 2.0), ("Tommy Hilfiger", 2.2), ("Lacoste", 2.4),
    ("The North Face", 3.0), ("Supreme", 4.0), ("Armani", 5.0), ("Versace", 7.0), ("Prada", 6.0),
    ("Gucci", 7.0), ("Balenciaga", 8.0), ("Dior", 8.0), ("Louis Vuitton", 9.0), ("Hermes", 12.0),
]
_COLORS = [
    ("Black", "#111827"), ("White", "#f3f4f6"), ("Gray", "#6b7280"), ("Red", "#dc2626"),
    ("Blue", "#2563eb"), ("Navy", "#1e3a8a"), ("Green", "#16a34a"), ("Yellow", "#facc15"),
    ("Pink", "#ec4899"), ("Purple", "#7c3aed"), ("Orange", "#ea580c"), ("Beige", "#d6c3a3"),
]
# slot: (хэв маяг жагсаалт [(нэр, mn, style, суурь үнэ)], шинэ хэдийг нэмэх)
_SLOT_TYPES = {
    "top": ([("T-shirt", "Футболк", "tee", 30_000), ("Hoodie", "Цамц", "hoodie", 60_000),
             ("Shirt", "Цамц", "shirt", 50_000), ("Jacket", "Хүрэм", "jacket", 120_000),
             ("Sweater", "Свитер", "sweater", 70_000), ("Coat", "Пальто", "coat", 200_000)], 27),
    "bottom": ([("Jeans", "Жийнс", "jeans", 60_000), ("Pants", "Өмд", "pants", 50_000),
                ("Shorts", "Шорт", "shorts", 35_000), ("Skirt", "Банзал", "skirt", 45_000),
                ("Joggers", "Жоггер", "pants", 45_000)], 21),
    "shoes": ([("Sneakers", "Пүүз", "sneaker", 90_000), ("Boots", "Гутал", "boot", 120_000),
               ("Loafers", "Албан гутал", "dress", 100_000), ("Slides", "Шаахай", "sandal", 40_000)], 19),
    "hat": ([("Cap", "Кепка", "cap", 40_000), ("Beanie", "Бүрэх малгай", "beanie", 35_000),
             ("Bucket hat", "Панам малгай", "bucket", 50_000), ("Fedora", "Федора", "fedora", 90_000),
             ("Top hat", "Өндөр малгай", "tophat", 150_000)], 9),
    "acc": ([("Glasses", "Шил", "glasses", 60_000), ("Necklace", "Зүүлт", "necklace", 80_000),
             ("Bag", "Цүнх", "bag", 100_000), ("Watch", "Цаг", "watch", 150_000),
             ("Scarf", "Ороолт", "scarf", 50_000), ("Belt", "Бүс", "belt", 60_000)], 27),
}
_SLOT_ICON = {"tee": "👕", "hoodie": "🧥", "shirt": "👔", "jacket": "🧥", "sweater": "🧶", "coat": "🧥",
              "jeans": "👖", "pants": "👖", "shorts": "🩳", "skirt": "👗", "sneaker": "👟", "boot": "🥾",
              "dress": "👞", "sandal": "🩴", "cap": "🧢", "beanie": "🧢", "bucket": "👒", "fedora": "🎩",
              "tophat": "🎩", "glasses": "🕶️", "necklace": "📿", "bag": "👜", "watch": "⌚",
              "scarf": "🧣", "belt": "🪢"}


def _build_clothes() -> list[Item]:
    out = [
        Item(k, mn, en, price, "clothes", emoji, f"{SLOT_NAMES[sl]}", 5 if price >= 1_500_000 else None,
             slot=sl, color=col, style=st)
        for (k, mn, en, price, sl, col, emoji, st) in _LEGACY_CLOTHES
    ]
    used = {i.key for i in out}
    for slot, (types, count) in _SLOT_TYPES.items():
        for i in range(count):
            brand, mult = _BRANDS[(i * 7 + i // len(_BRANDS)) % len(_BRANDS)]
            ten, tmn, style, base = types[(i * 3 + i // len(_BRANDS)) % len(types)]
            cname, chex = _COLORS[(i * 5 + i // 3) % len(_COLORS)]
            price = max(10_000, round(base * mult, -3))
            key = _slug(f"{slot} {brand} {ten} {cname}")
            n = 1
            while key in used:
                n += 1
                key = _slug(f"{slot} {brand} {ten} {cname} {n}")
            used.add(key)
            out.append(
                Item(key, f"{brand} {tmn} ({cname})", f"{brand} {ten} {cname}", price, "clothes",
                     _SLOT_ICON.get(style, "👕"), SLOT_NAMES[slot], 5 if price >= 1_500_000 else None,
                     slot=slot, color=chex, style=style)
            )
    return sorted(out, key=lambda i: (i.price, i.key))


CLOTHES: list[Item] = _build_clothes()
CLOTHES_BY_SLOT: dict[str, list[Item]] = {s_: [i for i in CLOTHES if i.slot == s_] for s_ in SLOT_NAMES}

# ---------- машин (1-99 түвшин) ----------
CAR_TIERS = [  # (доод түвшин, нэр, neon үгс)
    (1, "Beginner", ["Spark", "Glow", "Mint", "Ripple", "Dawn"]),
    (20, "Hard", ["Blaze", "Ember", "Volt", "Flare", "Pulse"]),
    (40, "Expert", ["Plasma", "Nova", "Prism", "Vortex", "Aurora"]),
    (60, "Legend", ["Inferno", "Phoenix", "Thunder", "Eclipse", "Titan"]),
    (80, "Impossible", ["Void", "Singularity", "Apex", "Omega", "Hyperion"]),
]


def car_tier(level: int) -> tuple[str, int]:
    """(түвшний нэр, tier index)"""
    idx = 0
    for n, (low, name, _) in enumerate(CAR_TIERS):
        if level >= low:
            idx = n
    return CAR_TIERS[idx][1], idx


_CAR_NAMES = [
    "Daewoo Matiz", "Hyundai i10", "Kia Picanto", "Suzuki Alto", "Toyota Vitz", "Nissan March",
    "Honda Fit", "Mazda 2", "Toyota Aqua", "Toyota Prius", "Honda Civic", "Toyota Corolla",
    "Hyundai Elantra", "Kia Rio", "Mazda 3", "Subaru Impreza", "VW Golf", "Ford Focus",
    "Nissan Qashqai", "Toyota RAV4", "Honda CR-V", "Hyundai Tucson", "Kia Sportage", "Mazda CX-5",
    "Subaru Forester", "Toyota Camry", "Honda Accord", "Hyundai Sonata", "Skoda Octavia",
    "Toyota Highlander", "Ford Explorer", "Land Cruiser Prado", "Mitsubishi Pajero", "Lexus RX",
    "Audi A4", "BMW 3 Series", "Mercedes C-Class", "Volvo XC60", "Tesla Model 3", "Land Cruiser 200",
    "Lexus LX 570", "Audi Q7", "BMW X5", "Mercedes E-Class", "Porsche Macan", "Range Rover Sport",
    "Tesla Model S", "BMW M5", "Audi RS6", "Mercedes G63", "Porsche 911", "Bentley Continental",
    "Rolls-Royce Ghost", "Ferrari 488", "Lamborghini Huracan", "McLaren 720S", "Aston Martin DB11",
    "Bugatti Chiron", "Koenigsegg Jesko",
]
_CAR_KEYS = {  # хуучин ID-нууд
    "Toyota Prius": "prius", "Land Cruiser 200": "landcruiser", "Lexus LX 570": "lexus",
    "BMW M5": "bmw", "Mercedes G63": "g63", "Lamborghini Huracan": "lambo",
}


def _build_cars() -> list[Item]:
    n = len(_CAR_NAMES)
    out = []
    for i, name in enumerate(_CAR_NAMES):
        level = 1 + round(98 * i / (n - 1))
        price = int(round(600_000 * (150 ** (i / (n - 1))), -4 if i < 40 else -5))
        tier, ti = car_tier(level)
        word = CAR_TIERS[ti][2][i % 5]
        stock = 1 if price >= 20_000_000 else 3 if price >= 5_000_000 else None
        out.append(
            Item(_CAR_KEYS.get(name) or _slug(name), name, name, price, "car",
                 "🏎️" if level >= 60 else "🚙" if level >= 30 else "🚗",
                 f"Lv {level} · {tier} · Neon {word}", stock,
                 bonus=round(0.10 * level / 99, 3), level=level)
        )
    return out


CARS: list[Item] = _build_cars()

# ---------- байшин (дэлгүүрт харагдах мөр; авахад qhouse buy-тай ижил) ----------
from houses import HOUSES as _HOUSES  # noqa: E402

REALTY: list[Item] = [
    Item(h.key, h.name, h.name, h.price, "realty", h.emoji,
         f"{h.rooms} өрөө · өрөө бүрт {h.slots} эд зүйл")
    for h in _HOUSES
]

# ---------- хайрцаг ----------
BOXES: list[Item] = [
    Item("box", "Хайрцаг (Box)", "Box", 50_000, "box", "📦", "Санамсаргүй бараа · нууц шагнал"),
    Item("case", "Big Cash Case", "Case", 100_000, "box", "💼", "Мөнгө хожих кейс · хоосон ч гарч болно", stock=25, restock_days=14),
    Item("chest", "Сан (Chest)", "Chest", 250_000, "box", "🧰", "Металл, үнэт эдлэл гарна"),
]

# ---------- хэрэгсэл ----------
TOOLS: list[Item] = [
    Item("shield", "Хамгаалалтын бамбай", "Shield", 120_000, "tool", "🛡️",
         "2.5 цаг дээрэм, хакердалтаас хамгаална · qblock"),
    Item("luck_potion", "Азын сав (Luck Poison)", "Luck potion", 80_000, "tool", "🍀",
         "1 цаг азын магадлал +10%"),
    Item("money_potion", "Мөнгөний сав (Money Poison)", "Money potion", 100_000, "tool", "💰",
         "1 цаг ажил, өдрийн цалин +10%"),
]
# дэлгүүрт зарагдахгүй, зөвхөн тоглоомоор / админаас олдоно
SPECIAL: list[Item] = [
    Item("revive", "Revive Active", "Revive Active", 2_000_000, "tool", "💖",
         "Үхсэн дүрийг амилуулна · qinv use revive"),
    Item("gold_ore", "Алтан хүдэр", "Gold ore", 40_000, "metal", "🪨", "Малтаж олсон алтан хүдэр"),
]

# ---------- нэмэлт металл (14) ----------
METALS += [
    Item("lead", "Хар тугалга", "Lead", 3_000, "metal", "⚫", "Хүнд хар тугалга", stock=30),
    Item("tin", "Цагаан тугалга", "Tin", 4_000, "metal", "🥫", "Цагаан тугалга", stock=30),
    Item("zinc", "Цайр", "Zinc", 6_000, "metal", "🔘", "Цайр", stock=30),
    Item("aluminium", "Хөнгөн цагаан", "Aluminium", 7_000, "metal", "🥄", "Хөнгөн цагаан", stock=30),
    Item("nickel", "Никель", "Nickel", 15_000, "metal", "🪙", "Никель", stock=25),
    Item("brass", "Гууль", "Brass", 18_000, "metal", "🎺", "Шар гууль", stock=25),
    Item("steel", "Ган", "Steel", 20_000, "metal", "⚙️", "Хатуу ган", stock=25),
    Item("chrome", "Хром", "Chrome", 30_000, "metal", "🪞", "Гялалзсан хром", stock=20),
    Item("cobalt", "Кобальт", "Cobalt", 45_000, "metal", "🔵", "Хөх кобальт", stock=15),
    Item("titanium", "Титан", "Titanium", 90_000, "metal", "🛡️", "Хөнгөн ба бат бөх титан", stock=12),
    Item("tungsten", "Вольфрам", "Tungsten", 120_000, "metal", "💡", "Хамгийн хэцүү металл", stock=10),
    Item("palladium", "Палладий", "Palladium", 350_000, "metal", "⚪", "Ховор палладий", stock=6),
    Item("rhodium", "Родий", "Rhodium", 1_100_000, "metal", "✨", "Дэлхийн хамгийн үнэтэй металлын нэг", stock=3),
    Item("iridium", "Иридий", "Iridium", 1_300_000, "metal", "🌟", "Туйлын ховор иридий", stock=3),
]
METALS.sort(key=lambda i: i.price)

# ---------- нэмэлт үнэт эдлэл (20) ----------
JEWELS += [
    Item("silver_ring", "Мөнгөн бөгж", "Silver ring", 80_000, "jewel", "💍", "Энгийн мөнгөн бөгж", stock=8),
    Item("earrings", "Год (энгэрийн)", "Earrings", 120_000, "jewel", "👂", "Гоёмсог год", stock=8),
    Item("bracelet", "Бугуйвч", "Bracelet", 180_000, "jewel", "📿", "Алтан бугуйвч", stock=8),
    Item("pearl", "Сувд", "Pearl", 220_000, "jewel", "⚪", "Далайн сувд", stock=6),
    Item("amber", "Хув", "Amber", 260_000, "jewel", "🟠", "Хув чулуу", stock=6),
    Item("coral", "Шүрэн", "Coral", 280_000, "jewel", "🪸", "Улаан шүрэн", stock=6),
    Item("turquoise", "Номин", "Turquoise", 320_000, "jewel", "🔷", "Номин чулуу", stock=6),
    Item("jade", "Хаш", "Jade", 380_000, "jewel", "🟢", "Ногоон хаш", stock=5),
    Item("amethyst", "Аметист", "Amethyst", 420_000, "jewel", "🟣", "Нил ягаан аметист", stock=5),
    Item("topaz", "Топаз", "Topaz", 450_000, "jewel", "🟡", "Шар топаз", stock=5),
    Item("opal", "Опал", "Opal", 520_000, "jewel", "🤍", "Солонгын өнгөт опал", stock=5),
    Item("gold_chain", "Алтан гинж", "Gold chain", 600_000, "jewel", "⛓️", "Зузаан алтан гинж", stock=5),
    Item("emerald", "Маргад", "Emerald", 700_000, "jewel", "🟩", "Ногоон маргад", stock=4),
    Item("sapphire", "Индранил", "Sapphire", 800_000, "jewel", "🟦", "Хөх индранил", stock=4),
    Item("ruby", "Лал", "Ruby", 900_000, "jewel", "🟥", "Улаан лал", stock=4),
    Item("brooch", "Эрдэнийн энгэрийн зүү", "Brooch", 1_100_000, "jewel", "🎖️", "Эрдэнэт зүү", stock=3),
    Item("diamond_ring", "Очир эрдэнийн бөгж", "Diamond ring", 1_800_000, "jewel", "💍", "Алмаазан бөгж", stock=3),
    Item("tiara", "Титэм (Tiara)", "Tiara", 2_500_000, "jewel", "👸", "Охидын титэм", stock=2),
    Item("crown", "Хааны титэм", "Crown", 4_000_000, "jewel", "👑", "Хааны титэм", stock=2),
    Item("scepter", "Хааны таяг", "Scepter", 6_000_000, "jewel", "🔱", "Хааны эрх мэдлийн таяг", stock=1),
]
JEWELS.sort(key=lambda i: i.price)

# ---------- нэмэлт хайрцаг (13) ----------
# mode: cash = мөнгө хожих кейс | loot/house/digital/food/clothes/metal/jewel/rare_hi = бараа гарна
BOX_SPEC = {
    "box": ("loot", (1, 3), 0.05, 0.02),
    "case": ("cash",),
    "chest": ("rare", (1, 2)),
    "coin_case": ("cash",), "silver_case": ("cash",), "gold_case": ("cash",), "diamond_case": ("cash",),
    "kitchen_box": ("house", (2, 4)),
    "tech_box": ("digital", (1, 2)),
    "food_box": ("food", (3, 6)),
    "style_box": ("clothes", (1, 2)),
    "lucky_box": ("loot", (3, 6), 0.20, 0.0),
    "metal_crate": ("metal", (2, 4)),
    "jewel_box": ("jewel", (1, 2)),
    "premium_box": ("loot", (6, 10), 0.50, 0.08),
    "royal_chest": ("rare_hi", (3, 5)),
}
BOXES += [
    Item("coin_case", "Mini Cash Case", "Mini case", 20_000, "box", "👛", "Жижиг мөнгөний кейс · 0-10×", stock=50, restock_days=14),
    Item("silver_case", "Silver Cash Case", "Silver case", 500_000, "box", "💼", "Мөнгөн кейс · 0-10×", stock=25, restock_days=14),
    Item("gold_case", "Gold Cash Case", "Gold case", 1_000_000, "box", "💰", "Алтан кейс · 0-10×", stock=15, restock_days=14),
    Item("diamond_case", "Diamond Cash Case", "Diamond case", 5_000_000, "box", "💎", "Очир кейс · 0-10×", stock=8, restock_days=14),
    Item("kitchen_box", "Гал тогооны хайрцаг", "Kitchen box", 40_000, "box", "🍳", "2-4 гэр ахуйн бараа"),
    Item("tech_box", "Технологийн хайрцаг", "Tech box", 200_000, "box", "🎮", "1-2 дижитал бараа"),
    Item("food_box", "Хоолны хайрцаг", "Food box", 40_000, "box", "🍱", "3-6 хоол"),
    Item("style_box", "Хувцасны хайрцаг", "Style box", 180_000, "box", "🎁", "1-2 хувцас"),
    Item("lucky_box", "Азын хайрцаг", "Lucky box", 90_000, "box", "🍀", "3-6 бараа · ховор олдвор гарч магадгүй"),
    Item("metal_crate", "Металлын ачаа", "Metal crate", 300_000, "box", "🧱", "2-4 металл"),
    Item("jewel_box", "Үнэт эдлэлийн хайрцаг", "Jewel box", 700_000, "box", "💍", "1-2 үнэт эдлэл"),
    Item("premium_box", "Premium Box", "Premium box", 250_000, "box", "🎊", "6-10 бараа · нууц шагнал"),
    Item("royal_chest", "Хааны сан", "Royal chest", 1_200_000, "box", "🏆", "3-5 ховор үнэт эдлэл, металл"),
]
BOXES.sort(key=lambda i: i.price)

# ---------- хайрцгийн үнэ ба зарах хориг ----------
# Хайрцгийг нээж, барааг нь дэлгүүрт (90%) зарахад дундажаар алдагдалтай байх ёстой, эс бөгөөс хайрцаг "мөнгө хэвлэнэ".
NO_SELL = {"revive"}        # дэлгүүрт зарагдахгүй (зөвхөн тоглогч хоорондын дуудлагаар солилцоно)
BOX_RTP = 0.85              # хайрцгийн хүлээгдэх үнэ цэн (зарсан үнээр) / үнэ — хамгийн азтай тоглогч дээр ч
BOX_LUCK = 60               # үнэ тогтооход ашиглах азын дээд түвшин
BOX_POWER = {"food_box": 1.7}   # жин ∝ үнэ^-power: их байх тусам хямд бараа түлхүүр гарна


def _wavg(pool, power: float) -> float:
    w = [1 / (it.price ** power) for it in pool]
    return sum(wi * it.sell_price for wi, it in zip(w, pool)) / sum(w)


def box_ev(key: str, luck: int = 0):
    """Хайрцгийн нэг нээлтийн хүлээгдэх үнэ цэн (бараагаа дэлгүүрт зарсан үнээр). Мөнгөний кейс/бөмбөгт None."""
    spec = BOX_SPEC.get(key)
    if not spec or spec[0] in ("cash", "balls") or len(spec) < 2:
        return None
    mode = spec[0]
    n = (spec[1][0] + spec[1][1]) / 2
    pw = BOX_POWER.get(key)
    empty = max(0.0, 0.15 - luck / 1000)
    if mode == "loot":
        rare, rev = spec[2], spec[3]
        r = min(1.0, rare + luck / 500)
        mix = r * _wavg(JEWELS + METALS, 1.0) + (1 - r) * _wavg(HOUSE_ITEMS + DIGITAL, 0.5)
        return (1 - rev) * (1 - (empty if key == "box" else 0.0)) * n * mix    # revive зарагдахгүй тул 0 гэж тооцно
    if mode == "rare":
        return (1 - empty) * n * _wavg(JEWELS + METALS, 0.4)
    pools = {"rare_hi": (JEWELS + METALS, 0.25), "house": (HOUSE_ITEMS, 0.5), "digital": (DIGITAL, 0.5), "food": (FOODS, 0.5),
             "clothes": (CLOTHES, 1.0), "metal": (METALS, 0.3), "jewel": (JEWELS, 0.5)}
    pool, power = pools[mode]
    return n * _wavg(pool, pw if pw is not None else power)


def _tune_box_prices():
    """Хүлээгдэх үнэ цэн үнийн BOX_RTP-ээс хэтэрсэн хайрцгийн үнийг өсгөнө (5,000-д бөөрөнхийлнө)."""
    for i, b in enumerate(BOXES):
        ev = box_ev(b.key, BOX_LUCK)
        if ev is None:
            continue
        need = int(-(-ev / BOX_RTP // 5000) * 5000)
        if need > b.price:
            BOXES[i] = replace(b, price=need)


_tune_box_prices()
BOXES.sort(key=lambda i: i.price)


def transfer_value(item, n: int = 1) -> int:
    """Бэлэг/дуудлагаар шилжих бараа мөнгө болгож болох үнэ цэн (шилжүүлгийн хязгаарт тооцно). Зарагдахгүй бараа 0."""
    if item.key in NO_SELL or item.kind == "ball":
        return 0
    return item.sell_price * n

# ---------- барих бөмбөг ба бөмбөгний хайрцаг (Монстр хэсэг) ----------
_BALL_STOCK = {  # бөмбөг: (нөөц, хэдэн хоногт нэг шинэчлэгдэх). Доод 5 нь хязгааргүй.
    "ball_crystal": (24, 14), "ball_diamond": (12, 14), "ball_star": (6, 14), "ball_sky": (3, 14), "ball_legend": (2, 14),
}
BALLS: list[Item] = []
for _k, _n, _lv, _pr, _bonus, _em in petdata.BALLS:
    _st, _rd = _BALL_STOCK.get(_k, (None, 1))
    BALLS.append(Item(_k, _n, _n, _pr, "ball", _em,
                      f"Lv {_lv} · барих коэф ×{_bonus:g} · өөрөөс нь доош түвшний амьтныг амархан барина",
                      stock=_st, restock_days=_rd, level=_lv))
BALL_KEYS = [b.key for b in BALLS]

# (key, нэр, англи, бөмбөгний эхний, сүүлийн индекс, тоо [min,max], нөөц)
_BALL_CASE_RAW = [
    ("bcase_1", "Эхлэгчийн бөмбөгний хайрцаг", "Starter ball case", 0, 2, (3, 4), 40),
    ("bcase_2", "Аяллын бөмбөгний хайрцаг", "Journey ball case", 1, 3, (3, 4), 30),
    ("bcase_3", "Анчны бөмбөгний хайрцаг", "Hunter ball case", 2, 4, (3, 4), 20),
    ("bcase_4", "Ахмад анчны хайрцаг", "Elder hunter case", 3, 5, (3, 4), 12),
    ("bcase_5", "Баатрын бөмбөгний хайрцаг", "Hero ball case", 4, 6, (3, 3), 8),
    ("bcase_6", "Хааны бөмбөгний хайрцаг", "Royal ball case", 5, 8, (2, 3), 4),
    ("bcase_7", "Домгийн бөмбөгний хайрцаг", "Legend ball case", 6, 9, (2, 2), 2),
]
BALL_CASE_SPEC: dict[str, tuple] = {}


def _ball_weights(lo: int, hi: int) -> list[float]:
    return [1 / (BALLS[i].price ** 0.6) for i in range(lo, hi + 1)]


def _build_ball_cases() -> list[Item]:
    out = []
    for key, name, en, lo, hi, n, stock in _BALL_CASE_RAW:
        w = _ball_weights(lo, hi)
        tot = sum(w)
        ev = sum(BALLS[lo + i].price * w[i] / tot for i in range(len(w))) * (n[0] + n[1]) / 2
        price = int(round(ev * 0.85, -3 if ev < 1_000_000 else -4))
        keys = [BALLS[i].key for i in range(lo, hi + 1)]
        BALL_CASE_SPEC[key] = ("balls", keys, w, n)
        out.append(Item(key, name, en, price, "box", "🧰",
                        f"{n[0]}-{n[1]} бөмбөг · Lv {BALLS[lo].level}-{BALLS[hi].level} · нээхэд санамсаргүй",
                        stock=stock, restock_days=14))
    return out


BALL_CASES: list[Item] = _build_ball_cases()
BOX_SPEC.update({k: ("balls",) for k in BALL_CASE_SPEC})
BOXES += BALL_CASES

# ---------- нэмэлт хэрэгсэл (11) ----------
TOOL_SPEC = {  # key -> (төрөл, утга)
    "shield": ("shield", 2.5 * 3600),
    "shield_lite": ("shield", 3600), "shield_pro": ("shield", 6 * 3600), "shield_max": ("shield", 12 * 3600),
    "luck_potion": ("luck", 3600), "luck_potion_x": ("luck", 3 * 3600),
    "money_potion": ("money", 3600), "money_potion_x": ("money", 3 * 3600),
    "protein": ("strength", 3), "energy_bar": ("strength", 1),
    "bail_pass": ("bail", 0), "meal_voucher": ("feed", 0),
    "scratch_card": ("scratch", 20_000), "lotto_ticket": ("scratch", 100_000),
}
SCRATCH_TABLE = [(0.0, 50), (0.5, 25), (1.0, 12), (2.0, 8), (5.0, 4), (20.0, 0.9), (100.0, 0.1)]
TOOLS += [
    Item("shield_lite", "Бамбай (1 цаг)", "Shield lite", 40_000, "tool", "🛡️", "1 цаг дээрэм, хакераас хамгаална"),
    Item("shield_pro", "Бамбай Pro (6 цаг)", "Shield pro", 450_000, "tool", "🛡️", "6 цаг хамгаална"),
    Item("shield_max", "Бамбай Max (12 цаг)", "Shield max", 800_000, "tool", "🛡️", "12 цаг хамгаална"),
    Item("luck_potion_x", "Азын сав X (3 цаг)", "Luck potion X", 200_000, "tool", "🍀", "3 цаг азын магадлал +10%"),
    Item("money_potion_x", "Мөнгөний сав X (3 цаг)", "Money potion X", 250_000, "tool", "💰", "3 цаг ажил, цалин +10%"),
    Item("protein", "Протейн", "Protein", 150_000, "tool", "🥤", "Хүч +3"),
    Item("energy_bar", "Энерги батончик", "Energy bar", 30_000, "tool", "🍫", "Хүч +1"),
    Item("bail_pass", "Шоронгоос гарах эрх", "Bail pass", 300_000, "tool", "🎫", "Шоронгоос шууд суллагдана"),
    Item("meal_voucher", "Хоолны купон", "Meal voucher", 90_000, "tool", "🎟️", "Нэг дор бүрэн цатгана"),
    Item("scratch_card", "Хусдаг тасалбар", "Scratch card", 20_000, "tool", "🎴", "0-100× мөнгөн шагнал"),
    Item("lotto_ticket", "Лотерейн тасалбар", "Lotto ticket", 100_000, "tool", "🎰", "0-100× мөнгөн шагнал"),
]
TOOLS.sort(key=lambda i: i.price)

ALL_ITEMS: list[Item] = (
    HOUSE_ITEMS + DIGITAL + JEWELS + METALS + FOODS + CLOTHES + CARS + REALTY + BOXES + BALLS + TOOLS + SPECIAL
)
ITEMS: dict[str, Item] = {it.key: it for it in ALL_ITEMS}
assert len(ITEMS) == len(ALL_ITEMS), "Барааны ID давхардсан байна"

# Дэлгүүрийн ангилал: (түлхүүр, emoji, нэр, бараанууд)
CATEGORIES = [
    ("food", "🍞", "Хүнс", FOODS),
    ("digital", "📱", "Дижитал", DIGITAL),
    ("home", "🏠", "Гэр ахуй", HOUSE_ITEMS),
    ("house", "🏘️", "Байшин", sorted(REALTY, key=lambda i: i.price)),
    ("car", "🚗", "Машин", sorted(CARS, key=lambda i: i.price)),
    ("top", "👕", "Цамц", CLOTHES_BY_SLOT["top"]),
    ("bottom", "👖", "Өмд", CLOTHES_BY_SLOT["bottom"]),
    ("shoes", "👟", "Гутал", CLOTHES_BY_SLOT["shoes"]),
    ("hat", "🧢", "Малгай", CLOTHES_BY_SLOT["hat"]),
    ("acc", "🕶️", "Гоёл чимэглэл", CLOTHES_BY_SLOT["acc"]),
    ("jewel", "💎", "Үнэт эдлэл", JEWELS),
    ("metal", "⛏️", "Металл", METALS),
    ("monster", "🐲", "Монстр", BALL_CASES + BALLS),
    ("tool", "🛡️", "Хэрэгсэл", TOOLS),
]
CATEGORY_BY_KEY = {c[0]: c for c in CATEGORIES}


def get_item(key: str) -> Item | None:
    return ITEMS.get(key)


def find_items(query: str, pool=None) -> list[Item]:
    """ID, монгол нэр, англи нэрээр бараа хайна (том жижиг үсэг ялгахгүй)."""
    pool = list(pool) if pool is not None else ALL_ITEMS
    q = query.strip().casefold()
    if not q:
        return []
    exact = [i for i in pool if q in (i.key.casefold(), i.name.casefold(), i.en.casefold())]
    if exact:
        return exact[:1]
    starts = [
        i for i in pool
        if i.name.casefold().startswith(q) or i.en.casefold().startswith(q)
        or i.key.casefold().startswith(q)
    ]
    if starts:
        return starts
    return [i for i in pool if q in i.name.casefold() or q in i.en.casefold()]


def stars(n: int) -> str:
    return "⭐" * n


LOOT_POOL = HOUSE_ITEMS + DIGITAL
_HOUSE_W = [1 / (it.price ** 0.5) for it in LOOT_POOL]
_RARE = JEWELS + METALS
_RARE_W = [1 / it.price for it in _RARE]


def random_loot(n: int, rare_chance: float = 0.0) -> list[Item]:
    """Хямд бараа олон, үнэтэй бараа ховор олдоно. rare_chance: металл/үнэт эдлэл олох магадлал."""
    out = []
    for _ in range(n):
        if rare_chance and random.random() < rare_chance:
            out.append(random.choices(_RARE, weights=_RARE_W)[0])
        else:
            out.append(random.choices(LOOT_POOL, weights=_HOUSE_W)[0])
    return out


# ---------- тэжээвэр амьтан ----------
@dataclass(frozen=True)
class Pet:
    key: str
    name: str
    emoji: str
    price: int
    perk: str
    work_bonus: float = 0.0  # ажлын цалин
    crime_bonus: int = 0  # хулгай, дээрэм, хакерт амжилт (пункт)
    cash_bonus: float = 0.0  # хулгайгаар олох мөнгө
    mine_bonus: int = 0  # алт малтах магадлал (пункт)
    daily_bonus: float = 0.0  # өдрийн цалин
    line: str = ""  # хөгжлийн язгуур
    stage: int = 0  # 0 бамбаруш, 1 дунд, 2 эцсийн
    element: str = ""
    shop_price: int = 0  # дэлгүүрийн үнэ (D зэрэглэл)


# Чадварын төрөл: хамгийн дээд утга (2.5М-ийн амьтанд)
_PERK_MAX = {"work": 0.25, "cash": 0.40, "daily": 0.25, "crime": 20, "mine": 12}
_PERK_TXT = {
    "work": "Ажлын цалин +{}%",
    "cash": "Хулгайгаар олох мөнгө +{}%",
    "daily": "Өдрийн цалин +{}%",
    "crime": "Хулгай, дээрэмд амжилт +{}%",
    "mine": "Алт малтах магадлал +{}%",
}
_PERK_FIELD = {"work": "work_bonus", "cash": "cash_bonus", "daily": "daily_bonus",
               "crime": "crime_bonus", "mine": "mine_bonus"}
_PET_TOP = 2_500_000


def _perk_value(kind: str, price: int, share: float):
    """Үнэтэй (хүчтэй) амьтан илүү хүчтэй чадвартай; хоёрдогч чадвар нь үндсэнийхээ хагас."""
    v = _PERK_MAX[kind] * (min(1.0, price / _PET_TOP) ** 0.55) * share
    if kind in ("crime", "mine"):
        return max(1, round(v))
    return max(0.01, round(v, 2))


def _build_pets() -> list[Pet]:
    out = []
    for key, f in petdata.FORMS.items():
        price = petdata.form_price(key)
        fields, texts = {}, []
        for kind, share in ((f["perks"][0], 1.0), (f["perks"][1], 0.5)):
            v = _perk_value(kind, price, share)
            fields[_PERK_FIELD[kind]] = v
            texts.append(_PERK_TXT[kind].format(int(round(v * 100)) if isinstance(v, float) else v))
        out.append(Pet(key, f["name"], petdata.ELEM_EMOJI[f["element"]], price, " · ".join(texts),
                       line=f["line"], stage=f["stage"], element=f["element"],
                       shop_price=petdata.shop_price(key), **fields))
    return sorted(out, key=lambda p: p.price)


PETS: list[Pet] = _build_pets()
PETS_BY_KEY: dict[str, Pet] = {p.key: p for p in PETS}
SHOP_PETS: list[Pet] = sorted((p for p in PETS if p.stage == 0 and not petdata.is_special(p.line)), key=lambda p: p.shop_price)  # дэлгүүрт зөвхөн бамбаруш зарагдана


def get_pet(key: str | None) -> Pet | None:
    return PETS_BY_KEY.get(key) if key else None
