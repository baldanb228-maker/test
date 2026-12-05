"""Casino тэнцвэр: ялсаар байгаа тоглогчийн хожлыг аажмаар бууруулж, админ тоглогч бүрт өөрчилж болох магадлал.

edge > 0  -> хожсон үр дүнг edge магадлалаар дахин сугална (хоёр дахь үр дүн заавал хүчинтэй) => хожих магадлал буурна
edge < 0  -> хожигдсон үр дүнг |edge| магадлалаар дахин сугална => хожих магадлал өснө (админ luck)
"""
import random

MAX_AUTO = 0.50         # автомат тэнцвэрийн дээд хэмжээ
MAX_LUCK = 90           # админы тохируулах хязгаар (±%)
N24_FREE, N24_FULL = 150_000, 1_500_000     # 24 цагийн цэвэр ашиг: энэ хүртэл нөлөөгүй, энд хүрвэл дээд хэмжээ
N7_FREE, N7_FULL = 500_000, 4_000_000       # 7 хоногийн цэвэр ашиг (сулхан)


def auto_heat(net24: int, net7: int) -> float:
    """Сүүлийн 24 цаг / 7 хоногт casino-оос олсон цэвэр ашгаас хамаарсан 0..MAX_AUTO."""
    a = (net24 - N24_FREE) / (N24_FULL - N24_FREE)
    b = (net7 - N7_FREE) / (N7_FULL - N7_FREE) * 0.8
    return round(max(0.0, min(1.0, max(a, b))) * MAX_AUTO, 4)


def edge_of(net24: int, net7: int, luck: int = 0) -> float:
    luck = max(-MAX_LUCK, min(MAX_LUCK, int(luck)))
    return max(-0.9, min(0.9, auto_heat(net24, net7) - luck / 100))


def reroll(edge: float, sample, is_win, rng=random):
    """Нэг удаа сугалж, edge-ийн дагуу нэг л удаа дахин сугалах боломжтой."""
    out = sample()
    if edge > 0 and is_win(out) and rng.random() < edge:
        out = sample()
    elif edge < 0 and not is_win(out) and rng.random() < -edge:
        out = sample()
    return out
