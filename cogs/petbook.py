"""Монстрын ном (book): аль амьтныг авч байсан, одоо хэдэн ширхэгтэй, хаанаас олдох, одоо байгаа ховор амьтан."""
import asyncio
import io
import logging
import time

import discord
from discord.ext import commands
from PIL import Image

import monsterart
import petdata
from ui import OwnerView, nav_button
from usage import send_usage
from utils import fmt_short, reply

log = logging.getLogger(__name__)

PER_PAGE = 8
GOLD = 0xF59E0B
ELEMS = list(petdata.ELEM_NAME)


def maps_of(line: str) -> list:
    return [m for m in petdata.MAPS if line in m[5] and m[0] != "peak"] or ([petdata.MAP_BY_KEY["peak"]] if line in petdata.MAP_BY_KEY["peak"][5] else [])


def where_text(line: str) -> str:
    sp = petdata.SPECIAL.get(line)
    if sp == "vip":
        return "👑 VIP alien: зөвхөн админ бэлэглэнэ (дэлгүүр, газар, ховор спаунд байхгүй)"
    if sp == "galaxy":
        return "🌌 Custom амьтан: зөвхөн админ бэлэглэнэ (дэлгүүр, газар, ховор спаунд байхгүй)"
    parts = [f"{m[2]} {m[1]} (Lv{m[3]}-{m[4]})" for m in maps_of(line)]
    out = ["🗺️ " + ", ".join(parts)] if parts else []
    out.append("🛒 Дэлгүүрт бамбарушийг нь зарна")
    out.append("🌍 12–72 цагийн ховор амьтнаар гарч болно")
    return "\n".join(out)


def entry_text(line: str, dex: dict, owned: dict) -> str:
    L = petdata.LINE_BY_ID[line]
    em = petdata.ELEM_EMOJI[L[2]]
    d = dex.get(line)
    if d is None:
        sp = petdata.SPECIAL.get(line)
        if sp:
            return f"❔ 🔒 ??? · {'VIP alien (админ өгнө)' if sp == 'vip' else 'Custom (админ өгнө)'}"
        ms = maps_of(line)
        hint = ", ".join(m[1] for m in ms[:2]) or "—"
        return f"❔ {em} ??? · {len(L[3])} шат · {hint}"
    ms = min(d["max_stage"], len(L[3]) - 1)
    parts = list(L[3][:ms + 1]) + ["❔"] * (len(L[3]) - ms - 1)
    cnt = owned.get(line, 0)
    return f"{'✅' if cnt else '📖'} {em} **{' → '.join(parts)}**" + (f" · ×{cnt}" if cnt else " · (одоо байхгүй)")


def lines_for(mode: str, dex: dict, owned: dict) -> list[str]:
    ids = [l[0] for l in petdata.ALL_LINES]
    normal = [i for i in ids if i not in petdata.SPECIAL]
    if mode == "all":
        return ids
    if mode == "owned":
        return [i for i in ids if owned.get(i)]
    if mode == "seen":
        return [i for i in ids if i in dex and not owned.get(i)]
    if mode == "missing":
        return [i for i in normal if i not in dex]
    if mode in ("vip", "galaxy"):
        return [i for i in ids if petdata.SPECIAL.get(i) == mode]
    if mode.startswith("el:"):
        el = mode[3:]
        return [i for i in ids if petdata.LINE_BY_ID[i][2] == el and (i not in petdata.SPECIAL or i in dex)]
    return ids


def silhouette(key: str) -> bytes:
    """Олоогүй амьтны харласан дүрс (PNG)."""
    im = monsterart.render_small(key, 0)
    flat = Image.new("RGBA", im.size, (24, 22, 40, 255))
    flat.putalpha(im.getchannel("A"))
    big = flat.resize((300, 300), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (36, 40, 68, 255))
    bg.alpha_composite(big)
    buf = io.BytesIO()
    bg.convert("RGB").save(buf, "PNG")
    return buf.getvalue()


class BookView(OwnerView):
    def __init__(self, cog, user, dex, owned, counts, world_line, total_mons, prefix):
        super().__init__(user.id, timeout=180)
        self.cog, self.user, self.dex, self.owned, self.counts = cog, user, dex, owned, counts
        self.world_line, self.total_mons, self.prefix = world_line, total_mons, prefix
        self.mode, self.page = "sum", 0
        opts = [("sum", "📊 Нэгтгэл"), ("all", "📖 Бүгд"), ("owned", "✅ Одоо байгаа"), ("seen", "📖 Авч байсан (одоо байхгүй)"),
                ("missing", "❔ Олоогүй"), ("vip", "👑 VIP alien"), ("galaxy", "🌌 Galaxy")]
        opts += [(f"el:{e}", f"{petdata.ELEM_EMOJI[e]} {petdata.ELEM_NAME[e]}") for e in ELEMS]
        self.sel = discord.ui.Select(placeholder="Шүүлтүүр сонгох…", row=0,
                                     options=[discord.SelectOption(label=l[:100], value=v) for v, l in opts[:25]])
        self.sel.callback = self.on_select
        self.add_item(self.sel)
        self.prev = nav_button("◀", self.on_prev, row=1)
        self.next = nav_button("▶", self.on_next, row=1)
        self.add_item(self.prev)
        self.add_item(self.next)
        self._buttons()

    # ---- агуулга ----
    def pages(self) -> int:
        return max(1, -(-len(lines_for(self.mode, self.dex, self.owned)) // PER_PAGE))

    def _buttons(self):
        n = self.pages() if self.mode != "sum" else 1
        self.prev.disabled = self.mode == "sum" or self.page <= 0
        self.next.disabled = self.mode == "sum" or self.page >= n - 1

    def summary(self) -> discord.Embed:
        normal = [l[0] for l in petdata.LINES]
        found = sum(1 for i in normal if i in self.dex)
        forms_total = sum(len(petdata.LINE_BY_ID[i][4]) for i in normal)
        forms_found = sum(min(self.dex[i]["max_stage"] + 1, len(petdata.LINE_BY_ID[i][4])) for i in normal if i in self.dex)
        now_have = sum(1 for i in normal if self.owned.get(i))
        vip = sum(1 for l in petdata.VIP_LINES if l[0] in self.dex)
        gal = sum(1 for l in petdata.GALAXY_LINES if l[0] in self.dex)
        frac = found / max(1, len(normal))
        bar = "█" * int(round(frac * 14)) + "░" * (14 - int(round(frac * 14)))
        e = discord.Embed(title=f"📖 Монстрын ном — {self.user.display_name}", color=GOLD)
        e.description = (f"`{bar}` **{found}/{len(normal)}** язгуур нээсэн ({frac * 100:.0f}%)\n"
                         f"🧬 Хөгжлийн хэлбэр: **{forms_found}/{forms_total}**\n"
                         f"✅ Одоо байгаа язгуур: **{now_have}** · 📦 Нийт монстр: **{self.total_mons}/{petdata.BOX_LIMIT}**\n"
                         f"👑 VIP: **{vip}/{len(petdata.VIP_LINES)}** · 🌌 Galaxy: **{gal}/{len(petdata.GALAXY_LINES)}**")
        per = []
        for el in ELEMS:
            ids = [i for i in normal if petdata.LINE_BY_ID[i][2] == el]
            if ids:
                per.append(f"{petdata.ELEM_EMOJI[el]} {sum(1 for i in ids if i in self.dex)}/{len(ids)}")
        e.add_field(name="Төрөл тус бүр", value="  ".join(per), inline=False)
        if self.world_line:
            sp = self.world_line
            f = petdata.FORMS[petdata.form_of(sp["line"], sp["level"])]
            e.add_field(name="🌍 Одоо байгаа ховор амьтан",
                        value=f"{petdata.ELEM_EMOJI[f['element']]} **{f['name']}** Lv{sp['level']} {petdata.rank_tag(sp['rnk'])} · "
                              f"**{fmt_short(sp['expires'] - time.time())}** үлдсэн (`{self.prefix}rare`)", inline=False)
        else:
            e.add_field(name="🌍 Одоо байгаа ховор амьтан", value="Одоогоор алга. 12–72 цаг тутамд шинээр гарна.", inline=False)
        e.add_field(name="🛒 Дэлгүүр", value=f"{len(petdata.LINES)} язгуурын бамбарушийг зарна (`{self.prefix}shop`). Дэлгэрэнгүй: `{self.prefix}book <нэр>`", inline=False)
        e.set_footer(text="✅ одоо байгаа · 📖 авч байсан · ❔ олоогүй. Доорх цэснээс шүүнэ.")
        return e

    def listing(self) -> discord.Embed:
        ids = lines_for(self.mode, self.dex, self.owned)
        n = self.pages()
        self.page = max(0, min(self.page, n - 1))
        chunk = ids[self.page * PER_PAGE:(self.page + 1) * PER_PAGE]
        title = dict(all="Бүгд", owned="Одоо байгаа", seen="Авч байсан", missing="Олоогүй", vip="VIP alien", galaxy="Galaxy").get(
            self.mode, petdata.ELEM_NAME.get(self.mode[3:], "") if self.mode.startswith("el:") else "")
        e = discord.Embed(title=f"📖 Ном · {title} ({len(ids)})", color=GOLD)
        e.description = "\n".join(entry_text(i, self.dex, self.owned) for i in chunk) or "Энд юу ч алга."
        e.set_footer(text=f"Хуудас {self.page + 1}/{n} · {self.prefix}book <нэр> — дэлгэрэнгүй")
        return e

    def embed(self) -> discord.Embed:
        self._buttons()
        return self.summary() if self.mode == "sum" else self.listing()

    # ---- товчнууд ----
    async def on_select(self, interaction):
        self.mode, self.page = self.sel.values[0], 0
        await interaction.response.edit_message(embed=self.embed(), view=self)

    async def on_prev(self, interaction):
        self.page -= 1
        await interaction.response.edit_message(embed=self.embed(), view=self)

    async def on_next(self, interaction):
        self.page += 1
        await interaction.response.edit_message(embed=self.embed(), view=self)


class PetBook(commands.Cog):
    """Монстрын ном."""

    def __init__(self, bot):
        self.bot = bot

    async def cog_check(self, ctx):
        return ctx.guild is not None

    # ---------- book ----------
    @commands.command(name="book", aliases=["dex", "monbook", "ном"])
    async def book(self, ctx: commands.Context, *, name: str = ""):
        """Монстрын ном: book | book <нэр>"""
        db = self.bot.db
        uid = ctx.author.id
        dex = await db.dex_rows(uid)
        owned = await db.mon_owned_counts(uid)
        if name.strip():
            await self.detail(ctx, name, dex, owned)
            return
        world = await db.world_current(time.time())
        total = await db.mon_count(uid)
        view = BookView(self, ctx.author, dex, owned, None, world, total, ctx.clean_prefix)
        view.message = await reply(ctx, embed=view.embed(), view=view)

    async def detail(self, ctx, query: str, dex: dict, owned: dict):
        line = petdata.find_line(query)
        if line is None:
            await reply(ctx, f"❓ Ийм амьтан олдсонгүй. `{ctx.clean_prefix}book` гэж жагсаалтыг хараарай.")
            return
        L = petdata.LINE_BY_ID[line]
        d = dex.get(line)
        sp = petdata.SPECIAL.get(line)
        counts = await self.bot.db.dex_owner_counts()
        if d is None:
            if sp:
                await reply(ctx, f"❔ **???** — {petdata.SPECIAL_TXT[sp]}\n{where_text(line)}")
                return
            e = discord.Embed(title=f"❔ ??? · {petdata.ELEM_EMOJI[L[2]]} {petdata.ELEM_NAME[L[2]]}", color=0x4B5563)
            e.description = f"Та энэ амьтныг хараахан олоогүй байна. {len(L[3])} шаттай.\n\n{where_text(line)}"
            e.add_field(name="Серверт", value=f"{counts.get(line, 0)} хүн цуглуулсан", inline=True)
            png = await asyncio.to_thread(silhouette, L[4][0])
            e.set_image(url="attachment://silhouette.png")
            await reply(ctx, embed=e, file=discord.File(io.BytesIO(png), filename="silhouette.png"))
            return
        ms = min(d["max_stage"], len(L[3]) - 1)
        key = L[4][ms]
        f = petdata.FORMS[key]
        names = [L[3][i] if i <= ms else "❔" for i in range(len(L[3]))]
        evo = petdata.EVOLVE_BY_N[len(L[3])]
        chain = " → ".join(f"**{n}**" + (f" (Lv{evo[i]})" if i else "") for i, n in enumerate(names))
        e = discord.Embed(title=f"{petdata.ELEM_EMOJI[L[2]]} {L[3][ms]}", color=GOLD)
        e.description = (f"{chain}\n{petdata.ELEM_EMOJI[L[2]]} **{petdata.ELEM_NAME[L[2]]}** · {len(L[3])} шат"
                         + (f"\n{petdata.SPECIAL_TXT[sp]}" if sp else ""))
        ab_name, _, _, ab_txt = petdata.ability_of(line)
        e.add_field(name=f"✨ Ability: {ab_name}", value=ab_txt, inline=False)
        st = petdata.stats(key, 50, petdata.R["B"])
        e.add_field(name="Статс (Lv50, B)", value=f"❤️ {st['hp']}  ⚔️ {st['atk']}  🛡️ {st['df']}  💨 {st['spd']}", inline=False)
        e.add_field(name="Хаанаас олох", value=where_text(line), inline=False)
        have = owned.get(line, 0)
        mine = f"✅ Одоо **×{have}**" if have else "📖 Одоо байхгүй"
        if d["first_ts"]:
            mine += f"\nАнх олсон: <t:{int(d['first_ts'])}:D>"
        e.add_field(name="Таны", value=mine, inline=True)
        e.add_field(name="Серверт", value=f"{counts.get(line, 0)} хүн цуглуулсан", inline=True)
        e.set_image(url="attachment://pet.gif")
        gif = await asyncio.to_thread(monsterart.gif, key)
        await reply(ctx, embed=e, file=discord.File(io.BytesIO(gif), filename="pet.gif"))


async def setup(bot):
    await bot.add_cog(PetBook(bot))
