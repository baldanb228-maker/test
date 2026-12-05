import re
import time

import discord
from discord.ext import commands

import petdata
from items import find_items
from perms import is_admin
from admintools import AdminTools, age_days
from ui import OwnerView, nav_button
from utils import fmt, parse_amount, parse_qty, reply

# слайд бүр: (гарчиг, emoji, тайлбар, [(команд, тайлбар)])
SLIDES = [
    ("Танилцуулга", "🛠️",
     "Админ бол Minecraft-ийн creative/op шиг тусгай эрхтэй хүн. Ботын эзэн бүх админ эрхтэй.\n"
     "`<>` заавал, `[]` заавал биш. `@хүн` гэдэгт Discord-оор дурдсан хүн эсвэл ID бичнэ.\n\n"
     "◀ ▶ товчоор слайдуудыг эргүүлнэ, цэснээс шууд сонгож болно.",
     [("admin", "Энэ цэс"), ("admin list", "Админуудын жагсаалт")]),
    ("Мөнгө", "💰", "Хүний мөнгийг нэмэх, хураах, тохируулах.",
     [("admin give @хүн <дүн>", "Хэтэвчинд мөнгө өгөх"),
      ("admin take @хүн <дүн|all>", "Мөнгө хураах (хэтэвч, дараа нь банкнаас). Хураасан нь татварын санд орно"),
      ("admin set @хүн <дүн>", "Хэтэвчийн мөнгийг яг тэр дүн болгох")]),
    ("Бараа", "🎒", "Цүнхэнд бараа өгөх, авах. ID нь `shop` дээрх ID (жишээ нь `revive`, `gold`).",
     [("admin item @хүн <ID> [тоо]", "Бараа өгөх"),
      ("admin takeitem @хүн <ID> [тоо]", "Бараа хураах")]),
    ("Амьдрал", "💖", "Үхсэн дүрийг амилуулах, хоолны хугацааг шинэчлэх.",
     [("admin revive @хүн", "Revive Active-гүйгээр амилуулах"),
      ("admin kill @хүн", "Дүрийг үхүүлэх"),
      ("admin feed @хүн", "Бүрэн цатгах")]),
    ("Шорон", "⛓️", "Хүнийг шоронд хийх, суллах.",
     [("admin jail @хүн [цаг]", "Шоронд хийх (анхдагч 12 цаг)"),
      ("admin unjail @хүн", "Суллах")]),
    ("Сан, Giveaway", "🏛️", "Татвар (10%) болон хураасан мөнгө татварын санд хуримтлагдана.",
     [("pool", "Сангийн үлдэгдэл (бүгд харна)"),
      ("admin pool add <дүн>", "Санд мөнгө нэмэх"),
      ("admin pool take <дүн>", "Сангаас хасах"),
      ("giveaway <дүн|pool> <10m|2h|1d> [ялагч]", "Giveaway эхлүүлэх")]),
    ("Дэлгүүр", "🛍️", "Дэлгүүрийн өдрийн нөөцийг шинэчилж, дууссан бараануудыг дахин нээнэ.",
     [("admin shop restart", "Бүх барааны нөөцийг шинэчлэх (шинэ бараа гарна)"),
      ("admin shop restart <ID>", "Нэг барааны нөөцийг шинэчлэх"),
      ("admin shop", "Өнөөдөр хэдэн бараа зарагдсан/дууссан харах")]),
    ("Амьтан", "🐲",
     "VIP alien болон Custom (Galaxy) амьтныг зөвхөн админ өгнө. Амьтны ID-г `admin pets`-ээр харна.",
     [("admin pets", "Бүх VIP / Galaxy язгуурын ID, нэр"),
      ("admin pet @хүн <язгуур|нэр> [түвшин] [зэрэглэл]", "Амьтан өгөх (VIP/Custom: анхдагч Lv50, S; энгийн: Lv20, C)")]),
    ("Staff, Event", "🎖️", "Staff бол админаас доогуур эрхтэй. Тэд зөвхөн татварын сангаас giveaway, event зохион байгуулна (нэг удаад сангийн 50%).",
     [("staff add @хүн", "Staff томилох (админ)"), ("staff remove @хүн", "Staff эрх хасах"),
      ("event give <дүн|pool> @хүн ... [нэр]", "Тэнцүү хуваан шагнал өгөх"),
      ("event podium <дүн|pool> @1 @2 @3 [нэр]", "50/30/20 хуваалт"),
      ("event log", "Сүүлийн үйлдлүүд")]),
    ("Хяналт, хориг", "🕵️", "Тоглогчийг шалгах, анхааруулах, бүх серверт хориглох.",
     [("admin log @хүн", "Тоглогчийн лог: командын түүх, шилжүүлэг, casino, warn (цэсээр хуудас сонгоно)"),
      ("admin transfers [@хүн]", "Хэн хэнд мөнгө шилжүүлсэн + хамгийн их шилжсэн хосууд (alt шалгах)"),
      ("admin warn @хүн <шалтгаан>", "Анхааруулга өгөх (DM-ээр очно, бүртгэгдэнэ)"),
      ("admin warns @хүн / unwarn <№>", "Warn харах, устгах"),
      ("admin notice @хүн <текст>", "DM-ээр сануулга илгээх"),
      ("admin ban <ID|@хүн> [шалтгаан]", "ID-гаар БҮХ серверт хориглох (серверт байхгүй ч болно)"),
      ("admin unban <ID> · admin bans", "Хоригийг цуцлах, жагсаалт"),
      ("admin luck @хүн <-90..90|reset>", "Casino-д хожих магадлалыг нэмэх/хасах"),
      ("servers [ID]", "Бот байгаа серверүүд, ID-гаар дэлгэрэнгүй (зөвхөн эзэн)"),
      ("admin leave <ID> confirm [blacklist]", "Серверээс бот гаргах (зөвхөн эзэн)")]),
    ("Админ томилох", "👮", "Зөвхөн ботын эзэн.",
     [("admin op @хүн", "Админ болгох"), ("admin deop @хүн", "Админ эрхийг авах"),
      ("admin reset @хүн confirm", "Хүний бүх өгөгдлийг устгах (аюултай!)")]),
]


class AdminView(OwnerView):
    def __init__(self, owner_id: int, prefix: str):
        super().__init__(owner_id, timeout=180)
        self.prefix, self.page = prefix, 0
        self.select = discord.ui.Select(
            placeholder="Хэсэг сонгох",
            options=[discord.SelectOption(label=t, value=str(i), emoji=e) for i, (t, e, _, _) in enumerate(SLIDES)],
        )
        self.select.callback = self.on_select
        self.prev = nav_button("◀", self.on_prev)
        self.nxt = nav_button("▶", self.on_next)
        for c in (self.select, self.prev, self.nxt):
            self.add_item(c)
        self._sync()

    def _sync(self):
        self.prev.disabled = self.page <= 0
        self.nxt.disabled = self.page >= len(SLIDES) - 1

    def embed(self) -> discord.Embed:
        title, emoji, desc, cmds = SLIDES[self.page]
        embed = discord.Embed(title=f"{emoji} Админ: {title}", description=desc, color=0xEF4444)
        embed.add_field(
            name="Командууд",
            value="\n".join(f"`{self.prefix}{c}`\n> {d}" for c, d in cmds),
            inline=False,
        )
        embed.set_footer(text=f"Слайд {self.page + 1}/{len(SLIDES)}")
        return embed

    async def _show(self, interaction):
        self._sync()
        await interaction.response.edit_message(embed=self.embed(), view=self)

    async def on_select(self, interaction):
        self.page = int(self.select.values[0])
        await self._show(interaction)

    async def on_prev(self, interaction):
        self.page = max(0, self.page - 1)
        await self._show(interaction)

    async def on_next(self, interaction):
        self.page = min(len(SLIDES) - 1, self.page + 1)
        await self._show(interaction)


async def get_member(ctx, text: str):
    m = re.fullmatch(r"<@!?(\d+)>|(\d{15,25})", text.strip())
    if not m:
        return None
    uid = int(m.group(1) or m.group(2))
    member = ctx.guild.get_member(uid)
    if member is None:
        try:
            member = await ctx.guild.fetch_member(uid)
        except Exception:
            return None
    return member


class Admin(AdminTools, commands.Cog):
    """Админы тусгай эрх (Minecraft-ийн op шиг)."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def cog_check(self, ctx: commands.Context) -> bool:
        return ctx.guild is not None

    async def _deny(self, ctx):
        await reply(ctx, "🚫 Энэ командыг зөвхөн админ ашиглана.")

    @commands.command(name="admin", aliases=["adm"])
    async def admin(self, ctx: commands.Context, *args: str):
        """Админы цэс ба командууд: admin [give | take | set | item | revive | ...]"""
        if not await is_admin(self.bot, ctx.author):
            await self._deny(ctx)
            return
        if not args:
            view = AdminView(ctx.author.id, ctx.clean_prefix)
            view.message = await reply(ctx, embed=view.embed(), view=view)
            return
        sub, rest = args[0].lower(), list(args[1:])
        handler = getattr(self, f"_do_{sub}", None)
        if handler is None:
            await reply(ctx, f"❓ Ийм админ команд алга. `{ctx.clean_prefix}admin` гэж цэсийг хараарай.")
            return
        await handler(ctx, rest)

    # ---- туслах ----
    async def _target(self, ctx, rest, need: int):
        if len(rest) < need or not rest:
            await reply(ctx, f"❌ Дутуу байна. `{ctx.clean_prefix}admin` цэснээс хэрэглээг хараарай.")
            return None
        member = await get_member(ctx, rest[0])
        if member is None:
            await reply(ctx, "❌ Хүн олдсонгүй. @дурдаж эсвэл ID бичнэ үү.")
            return None
        return member

    # ---- мөнгө ----
    async def _do_give(self, ctx, rest):
        m = await self._target(ctx, rest, 2)
        if m is None:
            return
        amt = parse_amount(rest[1], 0)
        if not amt:
            await reply(ctx, "❌ Дүн буруу.")
            return
        await self.bot.db.add_balance(m.id, amt)
        await reply(ctx, f"✅ {m.mention}-д **{fmt(amt)}** өглөө.")

    async def _do_take(self, ctx, rest):
        m = await self._target(ctx, rest, 2)
        if m is None:
            return
        amt = parse_amount(rest[1], 10**15)
        if not amt:
            await reply(ctx, "❌ Дүн буруу.")
            return
        taken = await self.bot.db.confiscate(m.id, amt)
        await reply(ctx, f"🧾 {m.mention}-аас **{fmt(taken)}** хураалаа (татварын санд орлоо).")

    async def _do_set(self, ctx, rest):
        m = await self._target(ctx, rest, 2)
        if m is None:
            return
        raw = rest[1].strip().lower()
        amt = 0 if raw in ("0", "zero") else parse_amount(raw, 0)
        if amt is None:
            await reply(ctx, "❌ Дүн буруу.")
            return
        await self.bot.db.set_balance(m.id, amt)
        await reply(ctx, f"✅ {m.mention}-ийн хэтэвч **{fmt(amt)}** боллоо.")

    # ---- бараа ----
    async def _item(self, ctx, rest):
        m = await self._target(ctx, rest, 2)
        if m is None:
            return None
        found = find_items(rest[1])
        if len(found) != 1:
            await reply(ctx, "❌ Бараа олдсонгүй эсвэл олон байна. Яг ID бичнэ үү.")
            return None
        qty = parse_qty(rest[2] if len(rest) > 2 else None, 1, 10000)
        if qty is None:
            await reply(ctx, "❌ Тоо буруу.")
            return None
        return m, found[0], qty

    async def _do_item(self, ctx, rest):
        res = await self._item(ctx, rest)
        if res is None:
            return
        m, it, qty = res
        await self.bot.db.add_item(m.id, it.key, qty)
        await reply(ctx, f"🎁 {m.mention}-д {it.emoji} **{it.name} × {qty}** өглөө.")

    async def _do_takeitem(self, ctx, rest):
        res = await self._item(ctx, rest)
        if res is None:
            return
        m, it, qty = res
        if not await self.bot.db.remove_item(m.id, it.key, qty):
            await reply(ctx, "❌ Тэр хүнд хангалттай бараа алга.")
            return
        await reply(ctx, f"🧾 {m.mention}-аас {it.emoji} **{it.name} × {qty}** хураалаа.")

    # ---- амьдрал ----
    async def _do_revive(self, ctx, rest):
        m = await self._target(ctx, rest, 1)
        if m is None:
            return
        await self.bot.db.set_dead(m.id, False, time.time())
        await reply(ctx, f"💖 {m.mention}-г амилууллаа.")

    async def _do_kill(self, ctx, rest):
        m = await self._target(ctx, rest, 1)
        if m is None:
            return
        await self.bot.db.set_dead(m.id, True, time.time())
        await reply(ctx, f"💀 {m.mention}-ийн дүр үхлээ.")

    async def _do_feed(self, ctx, rest):
        m = await self._target(ctx, rest, 1)
        if m is None:
            return
        await self.bot.db.set_last_fed(m.id, time.time())
        await reply(ctx, f"🍞 {m.mention} бүрэн цатгалаа.")

    # ---- шорон ----
    async def _do_jail(self, ctx, rest):
        m = await self._target(ctx, rest, 1)
        if m is None:
            return
        hours = int(rest[1]) if len(rest) > 1 and rest[1].isdigit() else 12
        await self.bot.db.jail(m.id, time.time() + hours * 3600, 0)
        await reply(ctx, f"⛓️ {m.mention}-г **{hours} цаг** шоронд хийлээ.")

    async def _do_unjail(self, ctx, rest):
        m = await self._target(ctx, rest, 1)
        if m is None:
            return
        await self.bot.db.jail(m.id, 0, 0)
        await reply(ctx, f"🔓 {m.mention}-г суллалаа.")

    # ---- сан ----
    async def _do_pool(self, ctx, rest):
        db = self.bot.db
        if len(rest) >= 2 and rest[0].lower() in ("add", "take"):
            amt = parse_amount(rest[1], 0)
            if not amt:
                await reply(ctx, "❌ Дүн буруу.")
                return
            if rest[0].lower() == "add":
                await db.add_setting("pool", amt)
            elif not await db.take_pool(amt):
                await reply(ctx, "❌ Санд хангалттай мөнгө алга.")
                return
        await reply(ctx, f"🏛️ Татварын сан: **{fmt(await db.get_setting('pool'))}**")

    # ---- дэлгүүр ----
    async def _do_shop(self, ctx, rest):
        from utils import shop_day
        from items import find_items
        db = self.bot.db
        if rest and rest[0].lower() in ("restart", "reset", "restock", "шинэчлэх"):
            key = None
            if len(rest) > 1:
                found = find_items(rest[1])
                if len(found) != 1:
                    await reply(ctx, "❌ Бараа олдсонгүй эсвэл олон байна. Яг ID бичнэ үү.")
                    return
                key = found[0].key
            n = await db.reset_shop_stock(key)
            what = f"**{key}**" if key else "бүх бараа"
            await reply(ctx, f"🔄 Дэлгүүр шинэчлэгдлээ: {what} (нөөц сэргэсэн бараа: {n}). Шинэ бараа дахин худалдаанд гарлаа!")
            return
        from utils import stock_period
        sold = {**await db.shop_sold(shop_day()), **await db.shop_sold(stock_period(14))}
        out = [f"{find_items(k)[0].emoji if find_items(k) else ''} `{k}` — {v} зарагдсан" for k, v in sold.items()]
        embed = discord.Embed(
            title="🛍️ Өнөөдрийн дэлгүүр",
            description="\n".join(out[:40]) or "Өнөөдөр хязгаартай бараа зарагдаагүй байна.",
            color=0xF59E0B,
        )
        embed.set_footer(text=f"{ctx.clean_prefix}admin shop restart — нөөц шинэчлэх")
        await reply(ctx, embed=embed)

    # ---- админ томилгоо (зөвхөн эзэн) ----
    async def _owner_only(self, ctx) -> bool:
        if not await self.bot.is_owner(ctx.author):
            await reply(ctx, "🚫 Зөвхөн ботын эзэн админ томилно.")
            return False
        return True

    # ---- амьтан ----
    @staticmethod
    def _pet_args(tokens: list[str]):
        """['astraeon', '60', 'SS'] -> (язгуур|None, түвшин|None, зэрэглэл|None)"""
        line = petdata.find_line(tokens[0]) if tokens else None
        level = rank = None
        for t in tokens[1:]:
            if t.isdigit():
                level = int(t)
            elif petdata.parse_rank(t) is not None:
                rank = petdata.parse_rank(t)
        return line, level, rank

    async def _grant_pet(self, ctx, member, tokens: list[str]):
        """Амьтныг гишүүнд өгнө. Амжилттай бол (line, level, rank, id), үгүй бол None (тайлбарыг өөрөө илгээнэ)."""
        line, level, rank = self._pet_args(tokens)
        if line is None:
            await reply(ctx, f"❌ Амьтан олдсонгүй. `{ctx.clean_prefix}admin pets` дээр ID, нэрийг харна уу.")
            return None
        special = petdata.is_special(line)
        level = (50 if special else 20) if level is None else level
        rank = (petdata.R["S"] if special else petdata.R["C"]) if rank is None else rank
        if not 1 <= level <= petdata.MAX_LEVEL:
            await reply(ctx, f"❌ Түвшин 1–{petdata.MAX_LEVEL} байна.")
            return None
        if await self.bot.db.mon_count(member.id) >= petdata.BOX_LIMIT:
            await reply(ctx, f"📦 {member.mention}-ийн агуулах дүүрсэн ({petdata.BOX_LIMIT}).")
            return None
        mid = await self.bot.db.mon_add(member.id, line, petdata.xp_for(level), rank)
        await self.bot.db.log_staff(ctx.author.id, "pet", 0, f"{member.id} {line} Lv{level} {petdata.rank_name(rank)}")
        return line, level, rank, mid

    def _pet_label(self, line, level, rank):
        f = petdata.FORMS[petdata.form_of(line, level)]
        return f"{petdata.ELEM_EMOJI[f['element']]} **{f['name']}** Lv{level} {petdata.rank_tag(rank)}"

    async def _do_pets(self, ctx, rest):
        def row(l):
            return f"`{l[0]}` — {petdata.ELEM_EMOJI[l[2]]} {l[3][0]}"
        e = discord.Embed(title="🐲 VIP / Custom амьтад", color=0xF59E0B)
        e.add_field(name=f"👑 VIP alien ({len(petdata.VIP_LINES)})", value="\n".join(row(l) for l in petdata.VIP_LINES), inline=True)
        e.add_field(name=f"🌌 Custom ({len(petdata.GALAXY_LINES)})", value="\n".join(row(l) for l in petdata.GALAXY_LINES), inline=True)
        e.set_footer(text=f"{ctx.clean_prefix}admin pet @хүн <язгуур|нэр> [түвшин] [зэрэглэл] — энгийн амьтныг ч өгч болно")
        await reply(ctx, embed=e)

    async def _do_pet(self, ctx, rest):
        m = await self._target(ctx, rest, 2)
        if m is None:
            return
        res = await self._grant_pet(ctx, m, rest[1:])
        if res is None:
            return
        line, level, rank, mid = res
        await reply(ctx, f"🎁 {m.mention}-д {self._pet_label(line, level, rank)} өглөө (`#{mid}`).")

    # ---- админ томилох ----
    async def _do_op(self, ctx, rest):
        if not await self._owner_only(ctx):
            return
        m = await self._target(ctx, rest, 1)
        if m is None:
            return
        await self.bot.db.add_admin(m.id)
        await reply(ctx, f"👮 {m.mention} админ боллоо.")

    async def _do_deop(self, ctx, rest):
        if not await self._owner_only(ctx):
            return
        m = await self._target(ctx, rest, 1)
        if m is None:
            return
        ok = await self.bot.db.remove_admin(m.id)
        await reply(ctx, f"✅ {m.mention}-ийн админ эрх хасагдлаа." if ok else "ℹ️ Энэ хүн админ биш байна.")

    async def _do_list(self, ctx, rest):
        ids = await self.bot.db.list_admins()
        text = "\n".join(f"<@{i}>" for i in ids) or "*Томилогдсон админ алга. Ботын эзэн бүх эрхтэй.*"
        await reply(ctx, embed=discord.Embed(title="👮 Админууд", description=text, color=0xEF4444))

    async def _do_reset(self, ctx, rest):
        if not await self._owner_only(ctx):
            return
        m = await self._target(ctx, rest, 2)
        if m is None:
            return
        if rest[1].lower() != "confirm":
            await reply(ctx, f"⚠️ Баталгаажуулахдаа `{ctx.clean_prefix}admin reset @хүн confirm` гэж бичнэ.")
            return
        await self.bot.db.reset_user(m.id)
        await reply(ctx, f"🗑️ {m.mention}-ийн өгөгдлийг устгалаа.")


    @commands.command(name="servers", aliases=["server", "guilds", "servers_list"])
    async def servers(self, ctx: commands.Context, guild_id: str = None):
        """Ботын эзэн: бот аль серверүүдэд байгааг харуулна. servers <ID> — нэг серверийн дэлгэрэнгүй"""
        if not await self.bot.is_owner(ctx.author):
            await self._deny(ctx)
            return
        if guild_id is not None:
            if not guild_id.isdigit() or self.bot.get_guild(int(guild_id)) is None:
                await reply(ctx, f"❌ Бот тэр серверт алга. ID-г `{ctx.clean_prefix}servers`-ээс хараарай.")
                return
            await self._server_detail(ctx, self.bot.get_guild(int(guild_id)))
            return
        guilds = sorted(self.bot.guilds, key=lambda g: g.member_count or 0, reverse=True)
        total = sum(g.member_count or 0 for g in guilds)
        lines = []
        for i, g in enumerate(guilds, 1):
            players = await self.bot.db.guild_players(g.id, 14)
            young = sum(1 for r in players if age_days(r["user_id"]) < 30)
            flag = " ⚠️" if len(players) >= 5 and young / len(players) >= 0.5 else ""
            lines.append(f"**{i}.** {g.name} — 👥 {g.member_count or '?'} · 🎮 {len(players)} тоглогч · 🆕 {young} шинэ акаунт{flag} · `{g.id}`")
        chunks, cur = [], ""
        for ln in lines:
            if len(cur) + len(ln) + 1 > 3900:
                chunks.append(cur)
                cur = ""
            cur += ln + "\n"
        if cur:
            chunks.append(cur)
        for k, ch in enumerate(chunks or ["Сервер алга."]):
            e = discord.Embed(title=f"🌐 Бот {len(guilds)} серверт байна · нийт {total:,} гишүүн" if k == 0 else None,
                              description=ch, color=0x6366F1)
            if k == 0:
                e.set_footer(text=f"🎮 сүүлийн 14 хоногт бот ашигласан хүн · 🆕 акаунт нь 30 хоногоос залуу · ⚠️ шинэ акаунт олонх (alt байж магадгүй) · {ctx.clean_prefix}servers <ID> дэлгэрэнгүй")
            await ctx.send(embed=e)

    async def _server_detail(self, ctx, g: discord.Guild):
        db = self.bot.db
        players = await db.guild_players(g.id, 14)
        ages = [age_days(r["user_id"]) for r in players]
        n = len(players)
        buckets = [("< 7 хоног", sum(a < 7 for a in ages)), ("7–30 хоног", sum(7 <= a < 30 for a in ages)),
                   ("30–90 хоног", sum(30 <= a < 90 for a in ages)), ("90+ хоног", sum(a >= 90 for a in ages))]
        banned = sum(1 for r in players if r["user_id"] in self.bot.banned)
        e = discord.Embed(title=f"🌐 {g.name}", color=0x6366F1)
        e.add_field(name="Үндсэн", value=f"ID `{g.id}`\nЭзэн: <@{g.owner_id}>\nГишүүн: **{g.member_count}**\nҮүссэн: <t:{int(g.created_at.timestamp())}:D>\nБот орсон: <t:{int(g.me.joined_at.timestamp())}:R>" if g.me and g.me.joined_at else f"ID `{g.id}`\nГишүүн: **{g.member_count}**", inline=True)
        e.add_field(name="🎮 Бот ашигласан (14 хоног)", value=f"**{n}** хүн\nХоригтой: {banned}", inline=True)
        e.add_field(name="🆕 Тоглогчдын акаунтын нас", value="\n".join(f"{lbl}: **{c}**" for lbl, c in buckets) if n else "Мэдээлэл алга", inline=False)
        if n:
            top = players[:8]
            e.add_field(name="🔝 Хамгийн идэвхтэй", value="\n".join(f"<@{r['user_id']}> · {r['n']} команд · акаунт {age_days(r['user_id'])} хоногийн" for r in top), inline=False)
            young = buckets[0][1] + buckets[1][1]
            if n >= 5 and young / n >= 0.5:
                e.add_field(name="⚠️", value=f"Тоглогчдын {young / n * 100:.0f}% нь 30 хоногоос залуу акаунт. Alt account олонтой байж магадгүй. Гаргах бол: `{ctx.clean_prefix}admin leave {g.id} confirm blacklist`", inline=False)
        await reply(ctx, embed=e)


async def setup(bot: commands.Bot):
    await bot.add_cog(Admin(bot))
