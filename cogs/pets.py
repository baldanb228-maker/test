"""Монстр: цуглуулга, 4 слотын баг, газрын зураг, бөмбөгөөр барих, ховор монстр (12-72 цаг), дуэль, зарах.
Тоглогч бүр олон монстртой. Баг (1-4 слот) дуэль, талбайд тулна; 1-р слотын монстрын онцлог (ажил, хулгай ...) үйлчилнэ."""
import asyncio
import io
import logging
import random
import time
import typing

import discord
from discord.ext import commands, tasks

import battleart
import mapart
import monsterart
import petdata
from items import BALLS, PETS_BY_KEY
from legacy_pets import LEGACY_PET_PRICES
from ui import OwnerView, nav_button, safe_edit
from usage import send_usage
from utils import fmt, fmt_short, jailed, parse_amount, reply

log = logging.getLogger(__name__)

EXPLORE_CD = 45
TRAIN_CD = 20 * 60
DUEL_CD = 10 * 60
ARENA_CD = 15 * 60
ARENA_DAILY = 10
MAX_BET = 200_000
BET_FEE = 0.05
TRANSFER_LIMIT = 1_000_000          # cogs/economy.py-тай ижил
TRANSFER_WINDOW = 7 * 86400
DUEL_MIN = 3                        # дуэлд хамгийн багадаа 3 монстр
WORLD_HIT_CD = 30
WORLD_BALL_CD = 20
BALL_KEYS = [b[0] for b in petdata.BALLS]
BALL_NAME = {b[0]: b[1] for b in petdata.BALLS}
BALL_EMOJI = {b[0]: b[5] for b in petdata.BALLS}


def bar(frac: float, n: int = 12) -> str:
    k = max(0, min(n, int(round(frac * n))))
    return "█" * k + "░" * (n - k)


def rank_color(rank: int) -> int:
    r, g, b = battleart.RANK_COL[max(0, min(len(battleart.RANK_COL) - 1, rank))]
    return (r << 16) | (g << 8) | b


def mon_info(row) -> dict:
    lvl = petdata.level_of(row["xp"])
    key = petdata.form_of(row["line"], lvl)
    f = petdata.FORMS[key]
    pet = PETS_BY_KEY[key]
    return dict(id=row["id"], line=row["line"], xp=row["xp"], rank=row["rnk"], slot=row["slot"], level=lvl, key=key,
                name=f["name"], element=f["element"], stage=f["stage"], nstages=f["n"], emoji=pet.emoji, perk=pet.perk)


def label(m: dict) -> str:
    return f"{m['emoji']} **{m['name']}** Lv{m['level']} {petdata.rank_tag(m['rank'])}"


def pct(p: float) -> str:
    return f"{p * 100:.1f}%" if p < 0.1 else f"{p * 100:.0f}%"


def pct_ball(ball_key: str, level: int, rank: int, hp_frac: float) -> str:
    return pct(petdata.catch_chance(ball_key, level, rank, hp_frac))


def card_embed(m: dict, prefix: str) -> discord.Embed:
    st = petdata.stats(m["key"], m["level"], m["rank"])
    lvl = m["level"]
    cur, nxt = petdata.xp_for(lvl), petdata.xp_for(lvl + 1)
    frac = 1.0 if lvl >= petdata.MAX_LEVEL else (m["xp"] - cur) / max(1, nxt - cur)
    e = discord.Embed(title=f"{m['emoji']} {m['name']} · {petdata.rank_tag(m['rank'])} · Lv{lvl}", color=rank_color(m["rank"]))
    slot = f"👥 Баг: **{m['slot']}-р слот**" + (" (тэргүүн: онцлог үйлчилнэ)" if m["slot"] == 1 else "") if m["slot"] else "📦 Агуулахад"
    xp_line = "MAX" if lvl >= petdata.MAX_LEVEL else f"{m['xp'] - cur}/{nxt - cur} XP"
    nxt_evo = petdata.next_evolution(m["line"], m["stage"])
    if nxt_evo:
        evo = f"{petdata.FORMS[nxt_evo[0]]['name']} — Lv{nxt_evo[1]}-д"
    elif m["nstages"] == 1:
        evo = "Хөгждөггүй (ганц хэлбэртэй) ⭐"
    else:
        evo = "Эцсийн хэлбэр 👑"
    sp = petdata.SPECIAL.get(m["line"])
    e.description = (f"{petdata.ELEM_EMOJI[m['element']]} **{petdata.ELEM_NAME[m['element']]}** · шат {m['stage'] + 1}/{m['nstages']} · `#{m['id']}`\n"
                     f"{slot}\n`{bar(frac)}` {xp_line}" + (f"\n{petdata.SPECIAL_TXT[sp]}" if sp else ""))
    e.add_field(name="Статс", value=f"❤️ {st['hp']}  ⚔️ {st['atk']}  🛡️ {st['df']}  💨 {st['spd']}", inline=False)
    moves = petdata.moves_of(m["element"], lvl)
    lines = [f"• {petdata.move_text(mv)} · Lv{mv['lvl']}" for mv in moves]
    locked = [u for u, _, _, _ in petdata.SLOT_SPEC if u > lvl]
    if locked:
        lines.append(f"🔒 Lv{locked[0]}-д шинэ чадвар нээгдэнэ")
    e.add_field(name=f"Чадвар ({len(moves)}/{len(petdata.SLOT_SPEC)})", value="\n".join(lines), inline=False)
    ab_name, _, _, ab_txt = petdata.ability_of(m["line"])
    e.add_field(name=f"✨ Ability: {ab_name}", value=ab_txt, inline=False)
    e.add_field(name="Онцлог (тэргүүн слотод)", value=m["perk"], inline=False)
    e.add_field(name="Хөгжил", value=evo, inline=True)
    e.add_field(name="Үнэ цэнэ", value=f"{fmt(petdata.pet_value(m['key'], lvl, m['rank']))}\nЗарвал {fmt(petdata.sell_value(m['key'], lvl, m['rank']))}", inline=True)
    e.set_footer(text=f"{prefix}team · {prefix}pettrain [#] · {prefix}explore · {prefix}duel @хүн · {prefix}petshop (зарах)")
    return e


def fighter_of(m: dict) -> petdata._F:
    return petdata._F(m["key"], m["level"], m["rank"])


def side_of(f: petdata._F) -> dict:
    return dict(key=f.disp, level=f.level, rank=f.rank, hp=f.hp, maxhp=f.maxhp)


async def build_gif_file(key: str, name: str = "pet.gif") -> discord.File:
    data = await asyncio.to_thread(monsterart.gif, key)
    return discord.File(io.BytesIO(data), filename=name)


class Pets(commands.Cog):
    """Монстр: цуглуулга, баг, газрын зураг, барих, ховор амьтан, дуэль."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self._world_cd: dict[tuple, float] = {}
        self._mimic_cd: dict[int, float] = {}

    async def cog_load(self):
        self.bot.add_view(WorldView(self))
        self.world_loop.start()
        asyncio.create_task(self._migrate_legacy())

    async def cog_unload(self):
        self.world_loop.cancel()

    async def _migrate_legacy(self):
        """Хуучин амьтдыг (өмнөх хувилбар) шинэ монстр руу шилжүүлэх: үнийг нь буцаан олгоно."""
        try:
            await self.bot.wait_until_ready()
            db = self.bot.db
            for uid, key in await db.legacy_pet_users(set(PETS_BY_KEY)):
                refund = LEGACY_PET_PRICES.get(key, 0)
                async with db.lock:
                    await db.conn.execute("UPDATE users SET pet = NULL, pet_xp = 0, balance = balance + ? WHERE user_id = ? AND pet = ?",
                                          (refund, uid, key))
                    await db.conn.commit()
        except Exception:
            log.exception("Хуучин амьтан шилжүүлэхэд алдаа")

    async def cog_check(self, ctx: commands.Context) -> bool:
        return ctx.guild is not None

    # ---------- туслах ----------
    async def my_mons(self, uid: int) -> list[dict]:
        return [mon_info(r) for r in await self.bot.db.mon_list(uid)]

    async def my_team(self, uid: int) -> list[dict]:
        return [mon_info(r) for r in await self.bot.db.mon_team(uid)]

    async def balls_of(self, uid: int) -> dict[str, int]:
        inv = {r["item_key"]: r["qty"] for r in await self.bot.db.get_inventory(uid)}
        return {k: inv[k] for k in BALL_KEYS if inv.get(k, 0) > 0}

    async def give_xp(self, mid: int, gain: int) -> list[str]:
        """Монстрт XP нэмж, түвшин ахих, хөгжил, шинэ чадварын мэдэгдлийг буцаана."""
        db = self.bot.db
        row = await db.mon_get(mid)
        if row is None:
            return []
        before = mon_info(row)
        xp = await db.mon_add_xp(mid, gain)
        if xp is None:
            return []
        lvl = petdata.level_of(xp)
        notes = []
        if lvl > before["level"]:
            notes.append(f"⬆️ **{before['name']}** Lv**{lvl}** боллоо!")
            for u, _, _, _ in petdata.SLOT_SPEC:
                if before["level"] < u <= lvl and u > 1:
                    notes.append("📚 Шинэ чадвар нээгдлээ!")
        if petdata.stage_of(lvl, before["line"]) > before["stage"]:
            new = petdata.FORMS[petdata.form_of(before["line"], lvl)]
            notes.append(f"🧬 **{before['name']}** хөгжиж **{new['name']}** боллоо!")
        return notes

    async def add_monster(self, uid: int, line: str, level: int, rank: int) -> tuple[int, int]:
        """Шинэ монстр өгнө. (id, slot) буцаана."""
        mid = await self.bot.db.mon_add(uid, line, petdata.xp_for(level), rank)
        row = await self.bot.db.mon_get(mid)
        return mid, row["slot"]

    async def find_mon(self, ctx, arg: str | None):
        mons = await self.my_mons(ctx.author.id)
        if not mons:
            await reply(ctx, f"🐲 Танд монстр алга. `{ctx.clean_prefix}start` (эхлэгчийн багц) эсвэл `{ctx.clean_prefix}explore` дээр бөмбөгөөр барина.")
            return None, mons
        if arg is None:
            return next((m for m in mons if m["slot"] == 1), mons[0]), mons
        a = arg.lstrip("#")
        if a.isdigit():
            m = next((m for m in mons if m["id"] == int(a)), None)
            if m:
                return m, mons
        await reply(ctx, f"❌ `{arg}` дугаартай монстр танд алга. `{ctx.clean_prefix}pet` дээр `#ID`-г хараарай.")
        return None, mons

    # ---------- эхлэгчийн багц ----------
    @commands.command(name="start", aliases=["starter"])
    async def start(self, ctx: commands.Context):
        """Эхлэгчийн багц: Lv5 монстр + 5 Чулуун бөмбөг (нэг удаа)"""
        db = self.bot.db
        uid = ctx.author.id
        if await db.mon_count(uid) or await db.get_setting(f"starter:{uid}"):
            await reply(ctx, "🐲 Та эхлэгчийн багцаа аль хэдийн авсан. Газрын зураг: `" + ctx.clean_prefix + "map`")
            return
        lines = petdata.STARTERS
        keys = [petdata.form_key(l, 0) for l in lines]

        def sheet():
            from PIL import Image
            im = Image.new("RGB", (1000, 240), (36, 40, 68))
            for i, k in enumerate(keys):
                s = monsterart.render_small(k, 0).resize((200, 200), Image.NEAREST)
                im.paste(s, (i * 200, 20), s)
            buf = io.BytesIO()
            im.save(buf, "PNG")
            return buf.getvalue()
        data = await asyncio.to_thread(sheet)
        e = discord.Embed(title="🐲 Анхны монстраа сонго", color=0xF97316,
                          description="Lv5, **E** зэрэглэл + 5 Чулуун бөмбөг. Сонголтоо дараад товчийг дар.\n" +
                                      "\n".join(f"{i + 1}. {petdata.ELEM_EMOJI[petdata.FORMS[k]['element']]} **{petdata.FORMS[k]['name']}** — {petdata.ELEM_NAME[petdata.FORMS[k]['element']]}" for i, k in enumerate(keys)))
        e.set_image(url="attachment://starters.png")
        view = StarterView(self, ctx.author.id, lines)
        view.message = await reply(ctx, embed=e, file=discord.File(io.BytesIO(data), filename="starters.png"), view=view)

    # ---------- цуглуулга ----------
    @commands.command(name="pet", aliases=["pets", "mypet", "monster", "mon", "zoo"])
    async def pet_info(self, ctx: commands.Context, which: str = None):
        """Миний монструуд: pet [#ID] — статс, чадвар, баг, сургах, зарах"""
        m, mons = await self.find_mon(ctx, which)
        if m is None:
            return
        view = BoxView(self, ctx, mons, mons.index(m))
        embed, file = await view.build()
        view.message = await reply(ctx, embed=embed, file=file, view=view)

    @commands.command(name="team", aliases=["squad", "party"])
    async def team(self, ctx: commands.Context, action: str = None, slot: int = 0, mon_id: str = None):
        """Баг (4 слот): team | team set <слот> <#ID> | team clear <слот>"""
        db = self.bot.db
        uid = ctx.author.id
        p = ctx.clean_prefix
        if action in ("set", "clear") and 1 <= slot <= petdata.TEAM_SLOTS:
            if action == "clear":
                cur = next((m for m in await self.my_team(uid) if m["slot"] == slot), None)
                if cur is None:
                    await reply(ctx, f"❌ {slot}-р слот хоосон байна.")
                    return
                await db.mon_set_slot(uid, cur["id"], 0)
            else:
                if mon_id is None or not mon_id.lstrip("#").isdigit():
                    await send_usage(ctx, "team")
                    return
                if not await db.mon_set_slot(uid, int(mon_id.lstrip("#")), slot):
                    await reply(ctx, "❌ Тийм дугаартай монстр танд алга.")
                    return
        elif action is not None:
            await send_usage(ctx, "team")
            return
        team = await self.my_team(uid)
        e = discord.Embed(title="👥 Миний баг", color=0xF97316)
        rows = []
        for s in range(1, petdata.TEAM_SLOTS + 1):
            m = next((x for x in team if x["slot"] == s), None)
            rows.append(f"**{s}.** " + (f"{label(m)} · `#{m['id']}`" if m else "— хоосон —"))
        e.description = "\n".join(rows)
        e.set_footer(text=f"{p}team set <слот> <#ID> · {p}team clear <слот> · {p}pet (бүх монстр) · дуэльд {DUEL_MIN}+ монстр хэрэгтэй")
        await reply(ctx, embed=e)

    # ---------- сургалт ----------
    async def train_core(self, uid: int, m: dict, user) -> tuple[bool, str]:
        db = self.bot.db
        if m["level"] >= petdata.MAX_LEVEL:
            return False, "👑 Энэ монстр хамгийн дээд түвшинд хүрсэн."
        cost = petdata.train_cost(m["level"], m["stage"])
        if not await db.start_cooldown(uid, "pet_train", time.time(), TRAIN_CD):
            left = TRAIN_CD - (time.time() - user["pet_train"])
            return False, f"⏳ Амарч байна. **{fmt_short(left)}**-ийн дараа дахин сургана."
        if not await db.spend_to_pool(uid, cost):
            await db.set_cooldown(uid, "pet_train", 0)
            return False, f"❌ Сургалтын төлбөр {fmt(cost)} хэрэгтэй."
        gain = petdata.train_gain(m["level"])
        notes = await self.give_xp(m["id"], gain)
        return True, f"🏋️ {label(m)} сургагдлаа: **+{gain} XP** (төлбөр {fmt(cost)})\n" + "\n".join(notes)

    @commands.command(name="pettrain", aliases=["train"])
    async def pet_train(self, ctx: commands.Context, which: str = None):
        """Монстр сургах (20 мин тутам, төлбөртэй): pettrain [#ID]"""
        m, _ = await self.find_mon(ctx, which)
        if m is None:
            return
        user = await self.bot.db.get_user(ctx.author.id)
        if await jailed(ctx, user):
            return
        ok, text = await self.train_core(ctx.author.id, m, user)
        await reply(ctx, text)

    # ---------- газрын зураг ----------
    @commands.command(name="map", aliases=["worldmap", "gazar"])
    async def world_map(self, ctx: commands.Context):
        """Монстрын газрын зураг (10 бүс, Lv 1-99)"""
        data = await asyncio.to_thread(mapart.png)
        p = ctx.clean_prefix
        lines = []
        for i, m in enumerate(petdata.MAPS, 1):
            lines.append(f"**{i}.** {m[2]} **{m[1]}** — Lv {m[3]}–{m[4]} · тэргүүн Lv{petdata.map_req(m)}+")
        e = discord.Embed(title="🗺️ Домог ертөнцийн газрын зураг", color=0x22C55E, description="\n".join(lines))
        e.set_image(url="attachment://map.png")
        e.set_footer(text=f"{p}explore <дугаар> — зэрлэг монстр хайх · бөмбөг: {p}shop monster · {p}start · {p}balls")
        await reply(ctx, embed=e, file=discord.File(io.BytesIO(data), filename="map.png"))

    @commands.command(name="balls", aliases=["ball", "bumbug"])
    async def balls(self, ctx: commands.Context):
        """Миний барих бөмбөгүүд"""
        have = await self.balls_of(ctx.author.id)
        e = discord.Embed(title="🔮 Барих бөмбөг", color=0x8B5CF6)
        lines = []
        for k, name, lv, price, bonus, em in petdata.BALLS:
            lines.append(f"{em} **{name}** · Lv{lv} · ×{bonus:g} · **{have.get(k, 0)}** ширхэг")
        e.description = "\n".join(lines)
        e.set_footer(text=f"Худалдаж авах: {ctx.clean_prefix}shop monster · хайрцаг: {ctx.clean_prefix}inv use bcase_1")
        await reply(ctx, embed=e)

    @commands.command(name="explore", aliases=["hunt", "ang", "haih"])
    async def explore(self, ctx: commands.Context, zone: str = None):
        """Газрын зураг дээр зэрлэг монстр хайх: explore <бүсийн дугаар> (бөмбөгөөр барина)"""
        if zone is None:
            await send_usage(ctx, "explore")
            return
        mi = None
        z = zone.lower()
        if z.isdigit() and 1 <= int(z) <= len(petdata.MAPS):
            mi = int(z) - 1
        else:
            for i, m in enumerate(petdata.MAPS):
                if z == m[0] or z in m[1].lower():
                    mi = i
                    break
        if mi is None:
            await reply(ctx, f"❌ Ийм бүс алга. `{ctx.clean_prefix}map` дээр дугаарыг хараарай.")
            return
        db = self.bot.db
        uid = ctx.author.id
        user = await db.get_user(uid)
        if await jailed(ctx, user):
            return
        team = await self.my_team(uid)
        if not team:
            await reply(ctx, f"🐲 Танд баг алга. `{ctx.clean_prefix}start` эсвэл `{ctx.clean_prefix}pet` дээр монстраа багт оруулна уу.")
            return
        zmap = petdata.MAPS[mi]
        if team[0]["level"] < petdata.map_req(zmap):
            await reply(ctx, f"🔒 **{zmap[1]}**-д орохын тулд тэргүүн монстр Lv**{petdata.map_req(zmap)}** байх ёстой (одоо Lv{team[0]['level']}).")
            return
        if await db.mon_count(uid) >= petdata.BOX_LIMIT:
            await reply(ctx, f"📦 Агуулах дүүрсэн ({petdata.BOX_LIMIT}). `{ctx.clean_prefix}petshop` дээр зарна уу.")
            return
        if not await db.start_cooldown(uid, "pet_explore", time.time(), EXPLORE_CD):
            left = EXPLORE_CD - (time.time() - user["pet_explore"])
            await reply(ctx, f"⏳ Дахин хайхын тулд **{fmt_short(left)}** хүлээнэ үү.")
            return
        line, level, rank = petdata.roll_wild(zmap[0])
        if petdata.SPECIAL.get(line) == "galaxy" and await db.dex_line_exists(line):   # galaxy амьтан ганц удаа л унана
            line, level, rank = petdata.roll_wild(zmap[0], galaxy=False)
        view = EncounterView(self, ctx, zmap, team, line, level, rank)
        embed, file = await view.build()
        view.message = await reply(ctx, embed=embed, file=file, view=view)

    # ---------- талбай (NPC баг) ----------
    @commands.command(name="petarena", aliases=["arena"])
    async def pet_arena(self, ctx: commands.Context):
        """Талбайд зэрлэг багтай тулах (15 мин, өдөрт 10) — шагналтай"""
        user = await self.bot.db.get_user(ctx.author.id)
        team = await self.my_team(ctx.author.id)
        if not team:
            await reply(ctx, f"🐲 Танд баг алга. `{ctx.clean_prefix}start`")
            return
        if await jailed(ctx, user):
            return
        db = self.bot.db
        now = time.time()
        day = int((now + 8 * 3600) // 86400)
        r = await db.arena_claim(ctx.author.id, now, ARENA_CD, day, ARENA_DAILY)
        if r == "cooldown":
            await reply(ctx, f"⏳ Талбай шинэчлэгдэж байна. **{fmt_short(ARENA_CD - (now - user['pet_arena']))}**.")
            return
        if r == "cap":
            await reply(ctx, f"🏟️ Өнөөдрийн {ARENA_DAILY} тулаан дууссан. Шөнө дундаас дахин.")
            return
        avg = sum(m["level"] for m in team) / len(team)
        mi = min(len(petdata.MAPS) - 1, int(avg // 10))
        foes = []
        for _ in team:
            lvl = max(1, min(petdata.MAX_LEVEL, int(avg) + random.randint(-2, 2)))
            rk = random.choices(range(len(petdata.RANKS)), weights=petdata.rank_weights(mi))[0]
            foes.append((petdata.form_of(random.choice(petdata.LINES)[0], lvl), lvl, rk))
        mine = [(m["key"], m["level"], m["rank"]) for m in team]
        winner, log_, info = petdata.simulate_team(mine, foes)
        data = await asyncio.to_thread(battleart.battle_gif, info, log_, winner)
        if winner == 0:
            want = int(6_000 + avg * 600) * len(team)
            paid = want if await db.take_pool(want) else 0
            if paid:
                await db.add_balance(ctx.author.id, paid)
            notes = []
            for m in team:
                notes += await self.give_xp(m["id"], 40 + int(avg) * 3)
            text = f"🏆 **Ялалт!** Зэрлэг баг ялагдлаа. Багийн монстр бүр +{40 + int(avg) * 3} XP"
            text += f" · 💰 шагнал **{fmt(paid)}**" if paid else " · (татварын сан хоосон тул шагналгүй)"
        else:
            notes = []
            for m in team:
                notes += await self.give_xp(m["id"], 12 + int(avg))
            text = f"💔 Зэрлэг баг илүү хүчтэй байлаа. Монстр бүр +{12 + int(avg)} XP"
        e = discord.Embed(title="🏟️ Талбайн тулаан", description=text + ("\n" + "\n".join(notes[:6]) if notes else ""),
                          color=0x22C55E if winner == 0 else 0xEF4444)
        e.set_image(url="attachment://arena.gif")
        await reply(ctx, embed=e, file=discord.File(io.BytesIO(data), filename="arena.gif"))

    # ---------- Copycat: хүнийг хуулж, тэр хүн болж хувирах ----------
    async def human_of(self, member):
        """Тоглогчийн профайл дүрийг тулааны спрайт болгож өгнө (бүртгүүлээгүй бол None)."""
        try:
            from cogs.profile import SKIN_HEX
            user = await self.bot.db.get_user(member.id)
            if not user["registered"]:
                return None
            prof = self.bot.get_cog("Profile")
            colors = (await prof.outfit_colors(member.id))[0] if prof else {}
            return await asyncio.to_thread(battleart.human_frames, user["gender"], SKIN_HEX.get(user["skin"], "#e8be98"), colors)
        except Exception:
            log.exception("Хүний дүр бэлдэхэд алдаа")
            return None

    @commands.command(name="mimic", aliases=["copycat", "huulah"])
    async def mimic(self, ctx: commands.Context, member: discord.Member = None):
        """Copycat монстр хүнийг хуулж, тэр хүн болж хувирна: mimic @хүн"""
        if member is None or member.bot:
            await send_usage(ctx, "mimic")
            return
        mons = await self.my_mons(ctx.author.id)
        team = [m for m in mons if m["slot"]]
        cc = next((m for m in team if m["line"] in petdata.COPY_LINES), None) or next((m for m in mons if m["line"] in petdata.COPY_LINES), None)
        if cc is None:
            await reply(ctx, f"🎭 Танд хуулдаг амьтан алга: харь гарагийн **Morphlet → Mimicron → Doppelord** (ой, цөлд олдоно: `{ctx.clean_prefix}explore`) эсвэл Custom **Mimic** (зөвхөн админ өгнө).")
            return
        now = time.time()
        if now - self._mimic_cd.get(ctx.author.id, 0) < 20:
            await reply(ctx, "⏳ Хувирахад бага зэрэг амрах хэрэгтэй (20 сек).")
            return
        self._mimic_cd[ctx.author.id] = now
        human = await self.human_of(member)
        if human is None:
            await reply(ctx, f"❌ **{member.display_name}** дүрээ бүртгүүлээгүй тул хуулах дүр алга.")
            return
        theirs = await self.my_team(member.id)
        lines = []
        if theirs:
            lead = theirs[0]
            ab_name, _, _, ab_txt = petdata.ability_of(lead["line"])
            lines.append(f"📚 Хуулсан ур чадвар: {petdata.ELEM_EMOJI[lead['element']]} **{petdata.ELEM_NAME[lead['element']]}** төрлийн чадвар")
            lines += [f"• {petdata.move_text(mv)}" for mv in petdata.moves_of(lead["element"], cc["level"])[:5]]
            if lead["line"] not in petdata.COPY_LINES:
                lines.append(f"✨ Ability: **{ab_name}** — {ab_txt}")
        else:
            lines.append(f"{member.display_name}-д монстр алга тул зөвхөн дүрийг нь хуулав.")
        gif = await asyncio.to_thread(battleart.morph_gif, cc["key"], human)
        e = discord.Embed(title=f"🎭 {cc['name']} → {member.display_name} болж хувирлаа!", description="\n".join(lines), color=0x7DFFB0)
        e.set_image(url="attachment://mimic.gif")
        e.set_footer(text=f"Дуэлд Copycat дайсны монстрын дүр, төрөл, ур чадварыг хуулж, тоглогчийн дүр болно · {ctx.clean_prefix}duel @хүн")
        await reply(ctx, embed=e, file=discord.File(io.BytesIO(gif), filename="mimic.gif"))

    # ---------- хүнтэй дуэль (3-4 слотын баг) ----------
    @commands.command(name="duel", aliases=["petbattle", "pb", "battle"])
    async def duel(self, ctx: commands.Context, member: discord.Member = None, amount: str = None):
        """Амьтны дуэль (3-4 слотын баг): duel @хүн [бооцоо ≤200,000]"""
        if member is None:
            await send_usage(ctx, "duel")
            return
        if member.bot or member.id == ctx.author.id:
            await reply(ctx, "❌ Өөрөөсөө өөр хүн сонгоно уу.")
            return
        bet = 0
        if amount is not None:
            bet = parse_amount(amount, MAX_BET)
            if bet is None:
                await send_usage(ctx, "duel")
                return
        db = self.bot.db
        me, other = await db.get_user(ctx.author.id), await db.get_user(member.id)
        if await jailed(ctx, me):
            return
        ta, tb = await self.my_team(ctx.author.id), await self.my_team(member.id)
        for who, t in ((ctx.author.display_name, ta), (member.display_name, tb)):
            if len(t) < DUEL_MIN:
                await reply(ctx, f"❌ **{who}**-ийн багт {DUEL_MIN}-4 монстр байх ёстой (одоо {len(t)}). `{ctx.clean_prefix}team`")
                return
        now = time.time()
        for u, who in ((me, "Таны"), (other, f"{member.display_name}-ийн")):
            left = DUEL_CD - (now - u["pet_battle"])
            if left > 0:
                await reply(ctx, f"⏳ {who} баг амарч байна ({fmt_short(left)}).")
                return
        if bet < 0 or bet > MAX_BET:
            await reply(ctx, f"❌ Бооцоо 0–{fmt(MAX_BET)} байна.")
            return
        if bet:
            for uid in (ctx.author.id, member.id):
                u = await db.get_user(uid)
                if u["balance"] < bet:
                    await reply(ctx, f"❌ <@{uid}>-ийн хэтэвчинд {fmt(bet)} алга.")
                    return
                sent, recv = await db.transfer_used(uid, TRANSFER_WINDOW)
                if sent + bet > TRANSFER_LIMIT or recv + bet > TRANSFER_LIMIT:
                    await reply(ctx, f"❌ <@{uid}> 7 хоногийн мөнгө шилжүүлэх хязгаарт ойртсон тул энэ бооцоо боломжгүй.")
                    return

        def line(t):
            return "\n".join(f"{m['slot']}. {label(m)}" for m in t)
        e = discord.Embed(title="⚔️ Амьтны дуэл!", color=0xF97316)
        e.add_field(name=f"{ctx.author.display_name} ({len(ta)} слот)", value=line(ta), inline=True)
        e.add_field(name=f"{member.display_name} ({len(tb)} слот)", value=line(tb), inline=True)
        e.add_field(name="Бооцоо", value=(f"💰 **{fmt(bet)}** (ялагч {fmt(int(bet * (1 - BET_FEE)))} авна)" if bet else "Бооцоогүй (зөвхөн XP)"), inline=False)
        view = DuelView(self, ctx.author, member, bet)
        view.message = await reply(ctx, content=member.mention, embed=e, view=view)

    async def run_duel(self, a: discord.Member, b: discord.Member, bet: int):
        db = self.bot.db
        ua, ub = await db.get_user(a.id), await db.get_user(b.id)
        ta, tb = await self.my_team(a.id), await self.my_team(b.id)
        if len(ta) < DUEL_MIN or len(tb) < DUEL_MIN:
            return None, f"❌ Баг {DUEL_MIN}-аас цөөн болжээ."
        if bet and (ua["balance"] < bet or ub["balance"] < bet):
            return None, "❌ Хэн нэгний хэтэвчинд бооцоо дутаж байна."
        now = time.time()
        await db.set_cooldown(a.id, "pet_battle", now)
        await db.set_cooldown(b.id, "pet_battle", now)
        w, log_, info = petdata.simulate_team([(m["key"], m["level"], m["rank"]) for m in ta],
                                              [(m["key"], m["level"], m["rank"]) for m in tb])
        humans = None
        if any(e["kind"] == "transform" for e in log_):          # Copycat байвал дайсан тоглогчийн дүр болж хувирна
            humans = [await self.human_of(a), await self.human_of(b)]
        data = await asyncio.to_thread(battleart.battle_gif, info, log_, w, 140, humans)
        win, lose = (a, b) if w == 0 else (b, a)
        wteam, lteam = (ta, tb) if w == 0 else (tb, ta)
        text = f"🏆 **{win.display_name}** ялав! ({len(log_)} цохилт)"
        if bet:
            paid = await db.settle_bet(lose.id, win.id, bet, int(bet * BET_FEE))
            text += f"\n💰 {win.mention} **{fmt(paid)}** хожлоо."
        notes = []
        for m in wteam:
            notes += await self.give_xp(m["id"], 45)
        for m in lteam:
            notes += await self.give_xp(m["id"], 15)
        text += f"\n{win.display_name}-ийн монстр бүр +45 XP, {lose.display_name}-ийнх +15 XP"
        if notes:
            text += "\n" + "\n".join(notes[:6])
        return (data, text), None

    # ---------- зарах ----------
    @commands.command(name="petshop", aliases=["petsell", "sellpet", "zarah"])
    async def pet_shop(self, ctx: commands.Context):
        """Монстр зарах дэлгүүр (үнэ = хэлбэр × зэрэглэл × түвшин)"""
        mons = await self.my_mons(ctx.author.id)
        if not mons:
            await reply(ctx, "🐲 Зарах монстр алга.")
            return
        view = SellView(self, ctx.author.id, mons)
        view.message = await reply(ctx, embed=view.embed(), view=view)

    async def sell_menu(self, interaction):
        """Дэлгүүрийн «Монстр зарах» товчноос дуудна (interaction аль хэдийн defer хийгдсэн)."""
        mons = await self.my_mons(interaction.user.id)
        if not mons:
            await interaction.followup.send("🐲 Зарах монстр алга.", ephemeral=True)
            return
        view = SellView(self, interaction.user.id, mons)
        view.message = await interaction.followup.send(embed=view.embed(), view=view)

    # ---------- ховор монстр ----------
    @commands.command(name="rare", aliases=["worldboss", "hovor"])
    async def rare(self, ctx: commands.Context):
        """Одоо байгаа ховор монстр: хэнд, хэдэн цаг үлдсэн"""
        db = self.bot.db
        now = time.time()
        sp = await db.world_current(now)
        if sp is None:
            last = await db.world_last()
            txt = "🌫️ Одоогоор ховор монстр алга. 12–72 цаг тутамд **B, A, S, +S** зэрэглэлийн монстр гарч ирнэ."
            if last and last["caught_by"]:
                txt += f"\nСүүлд <@{last['caught_by']}> барьсан."
            await reply(ctx, txt)
            return
        embed, file = await self.world_embed(sp)
        await reply(ctx, embed=embed, file=file, view=WorldView(self))

    @commands.command(name="petchannel", aliases=["rarechannel"])
    @commands.has_guild_permissions(manage_guild=True)
    async def petchannel(self, ctx: commands.Context, channel: typing.Union[discord.TextChannel, str] = None):
        """Ховор монстрын мэдэгдэл ирэх сувгийг тохируулах: petchannel [#суваг | off]"""
        db = self.bot.db
        if channel is None:
            cid = await db.get_setting(f"petch:{ctx.guild.id}")
            now = "унтраасан" if cid == -1 else f"<#{cid}>" if cid else "тохируулаагүй (системийн суваг)"
            await reply(ctx, f"📢 Одоогийн суваг: {now}\nТохируулах: `{ctx.clean_prefix}petchannel #суваг` · унтраах: `{ctx.clean_prefix}petchannel off`")
            return
        if isinstance(channel, str):
            if channel.lower() in ("off", "унтраах", "tur"):
                await db.set_setting(f"petch:{ctx.guild.id}", -1)
                await reply(ctx, "🔕 Энэ сервер дээр ховор монстрын зарлал ирэхгүй.")
            else:
                await send_usage(ctx, "petchannel")
            return
        await db.set_setting(f"petch:{ctx.guild.id}", channel.id)
        await reply(ctx, f"✅ Ховор монстрын мэдэгдэл {channel.mention} суваг руу ирнэ.")

    @commands.command(name="rarespawn", hidden=True)
    @commands.is_owner()
    async def rarespawn(self, ctx: commands.Context, rank: str = None):
        """(эзэн) Ховор монстрыг шууд гаргах: rarespawn [B|A|S|+S]"""
        r = petdata.parse_rank(rank) if rank else None
        sp = await self.spawn_world(force_rank=r)
        await reply(ctx, f"🌟 Гаргалаа (#{sp})" if sp else "❌ Одоо ховор монстр байна.")

    async def world_embed(self, sp) -> tuple[discord.Embed, discord.File]:
        line = sp["line"]
        key = petdata.form_of(line, sp["level"])
        f = petdata.FORMS[key]
        hp_frac = petdata.world_hp_frac(sp["tries"])
        left = max(0, sp["expires"] - time.time())
        e = discord.Embed(title=f"🌟 Ховор монстр! {PETS_BY_KEY[key].emoji} {f['name']}", color=rank_color(sp["rnk"]))
        e.description = (f"{petdata.rank_tag(sp['rnk'])} зэрэглэл · Lv**{sp['level']}** · {petdata.ELEM_EMOJI[f['element']]} {petdata.ELEM_NAME[f['element']]}\n"
                         f"❤️ `{bar(hp_frac)}` {int(hp_frac * 100)}% (олон хүн дайрах тусам ядарна)\n"
                         f"🕒 Зугтах хүртэл: **{fmt_short(left)}** · дайралт: **{sp['tries']}**\n\n"
                         f"**⚔️ Дайрах** — тэргүүн монстроороо ядраана · **🎯 Бөмбөг** — барина. Анхны барьсан хүн авна!")
        e.set_image(url="attachment://rare.gif")
        return e, await build_gif_file(key, "rare.gif")

    async def spawn_world(self, force_rank: int | None = None):
        db = self.bot.db
        now = time.time()
        if await db.world_current(now):
            return None
        last = await db.world_last()
        wait = (now - last["spawned"]) / 3600 if last else random.uniform(petdata.WORLD_MIN_H, petdata.WORLD_MAX_H)
        wait = max(petdata.WORLD_MIN_H, min(petdata.WORLD_MAX_H, wait))
        line, level, rank = petdata.roll_world(wait)
        if petdata.SPECIAL.get(line) == "galaxy" and await db.dex_line_exists(line):
            line, level, rank = petdata.roll_world(wait, galaxy=False)
        if force_rank is not None:
            rank = force_rank
            level = petdata.world_level_for_rank(max(petdata.R["B"], min(petdata.R["+S"], rank)))
        wid = await db.world_create(line, level, rank, now, now + petdata.WORLD_LIFETIME)
        await db.set_setting("world_next", int(now + random.uniform(petdata.WORLD_MIN_H, petdata.WORLD_MAX_H) * 3600))
        sp = await db.world_get(wid)
        e, f = await self.world_embed(sp)
        targets = {}
        for gid, cid in await db.pet_channels():
            targets[gid] = cid
        for g in self.bot.guilds:
            if g.id in targets or await db.get_setting(f"petch:{g.id}") == -1:
                continue
            ch = g.system_channel
            if ch is None or not ch.permissions_for(g.me).send_messages:
                ch = next((c for c in g.text_channels if c.permissions_for(g.me).send_messages), None)
            if ch is not None:
                targets[g.id] = ch.id
        for gid, cid in targets.items():
            ch = self.bot.get_channel(cid)
            if ch is None:
                continue
            try:
                f2 = await build_gif_file(petdata.form_of(line, level), "rare.gif")
                msg = await ch.send(content="🌟 **Ховор монстр гарч ирлээ!**", embed=e, file=f2, view=WorldView(self))
                await db.world_msg_add(wid, cid, msg.id)
            except Exception:
                log.exception("Ховор монстрын мэдэгдэл илгээж чадсангүй")
        return wid

    async def world_close(self, sp, winner_id: int | None):
        """Мессежүүдийг шинэчилнэ (барьсан / зугтсан)."""
        key = petdata.form_of(sp["line"], sp["level"])
        name = petdata.FORMS[key]["name"]
        if winner_id:
            e = discord.Embed(title=f"✅ {name} баригдлаа!", description=f"{petdata.rank_tag(sp['rnk'])} · Lv{sp['level']} — <@{winner_id}> барилаа! Дараагийн ховор монстр 12–72 цагийн дотор.", color=0x22C55E)
        else:
            e = discord.Embed(title=f"💨 {name} зугтлаа", description="Хэн ч барьж чадсангүй. Дараагийн ховор монстр 12–72 цагийн дотор.", color=0x94A3B8)
        for r in await self.bot.db.world_msgs(sp["id"]):
            try:
                ch = self.bot.get_channel(r["channel_id"])
                if ch is None:
                    continue
                msg = await ch.fetch_message(r["message_id"])
                await msg.edit(embed=e, view=None, attachments=[])
            except Exception:
                pass

    @tasks.loop(seconds=60)
    async def world_loop(self):
        try:
            db = self.bot.db
            now = time.time()
            last = await db.world_last()
            if last and last["caught_by"] == 0 and last["expires"] <= now and await db.get_setting(f"world_closed:{last['id']}") == 0:
                await db.set_setting(f"world_closed:{last['id']}", 1)
                await self.world_close(last, None)
            if await db.world_current(now):
                return
            nxt = await db.get_setting("world_next")
            if nxt == 0:
                base = last["spawned"] if last else now
                nxt = int(base + random.uniform(petdata.WORLD_MIN_H, petdata.WORLD_MAX_H) * 3600)
                await db.set_setting("world_next", nxt)
            if now >= nxt:
                await self.spawn_world()
        except Exception:
            log.exception("Ховор монстрын давталтад алдаа")

    @world_loop.before_loop
    async def _before_world(self):
        await self.bot.wait_until_ready()


# ======================= цэснүүд =======================
class StarterView(OwnerView):
    def __init__(self, cog, uid, lines):
        super().__init__(uid, timeout=120)
        self.cog, self.lines = cog, lines
        for i, l in enumerate(lines):
            f = petdata.FORMS[petdata.form_key(l, 0)]
            self.add_item(nav_button(f"{petdata.ELEM_EMOJI[f['element']]} {f['name']}", self._pick(l), discord.ButtonStyle.primary, row=0))

    def _pick(self, line):
        async def cb(interaction):
            db = self.cog.bot.db
            uid = self.owner_id
            if await db.mon_count(uid) or await db.get_setting(f"starter:{uid}"):
                await interaction.response.edit_message(content="Багцаа аль хэдийн авсан.", embed=None, view=None, attachments=[])
                return
            await db.set_setting(f"starter:{uid}", 1)
            mid, slot = await self.cog.add_monster(uid, line, petdata.STARTER_LEVEL, petdata.STARTER_RANK)
            await db.add_item(uid, petdata.STARTER_BALLS[0], petdata.STARTER_BALLS[1])
            f = petdata.FORMS[petdata.form_key(line, 0)]
            self.stop()
            p = "q"
            await interaction.response.edit_message(
                content=(f"🎉 **{f['name']}** чамд нэгдлээ! (Lv{petdata.STARTER_LEVEL}, {petdata.rank_tag(petdata.STARTER_RANK)}) + "
                         f"{BALL_EMOJI[petdata.STARTER_BALLS[0]]} {petdata.STARTER_BALLS[1]} Чулуун бөмбөг.\n"
                         f"🗺️ `{p}map` → `{p}explore 1` дээр зэрлэг монстр хайж бөмбөгөөр барь!"),
                embed=None, view=None, attachments=[])
        return cb


class BoxView(OwnerView):
    """Миний монструуд: ◀ ▶, баг слот, сургах, зарах."""

    def __init__(self, cog, ctx, mons, index=0):
        super().__init__(ctx.author.id, timeout=240)
        self.cog, self.ctx, self.mons, self.i = cog, ctx, mons, index
        self.confirm = False
        self._items()

    def _items(self):
        self.clear_items()
        n = len(self.mons)
        self.add_item(nav_button("⏪", self.on_first, disabled=self.i == 0, row=0))
        self.add_item(nav_button("◀", self.on_prev, disabled=self.i == 0, row=0))
        self.add_item(nav_button(f"{self.i + 1}/{n}", self.on_noop, disabled=True, row=0))
        self.add_item(nav_button("▶", self.on_next, disabled=self.i >= n - 1, row=0))
        self.add_item(nav_button("⏩", self.on_last, disabled=self.i >= n - 1, row=0))
        opts = [discord.SelectOption(label=f"{s}-р слотод оруулах" + (" (тэргүүн)" if s == 1 else ""), value=str(s), emoji="👥")
                for s in range(1, petdata.TEAM_SLOTS + 1)]
        opts.append(discord.SelectOption(label="Багнаас гаргах (агуулах руу)", value="0", emoji="📦"))
        sel = discord.ui.Select(placeholder="👥 Багийн слот сонгох", options=opts, row=1)
        sel.callback = self.on_slot
        self.add_item(sel)
        self.add_item(nav_button("🏋️ Сургах", self.on_train, discord.ButtonStyle.success, row=2))
        if self.confirm:
            m = self.mons[self.i]
            self.add_item(nav_button(f"✅ Зарах {fmt(petdata.sell_value(m['key'], m['level'], m['rank']))}", self.on_sell_yes, discord.ButtonStyle.danger, row=2))
            self.add_item(nav_button("❌ Болих", self.on_sell_no, row=2))
        else:
            self.add_item(nav_button("💰 Зарах", self.on_sell, discord.ButtonStyle.danger, row=2))

    async def reload(self):
        mons = await self.cog.my_mons(self.owner_id)
        cur_id = self.mons[self.i]["id"] if self.mons else None
        self.mons = mons
        self.i = next((k for k, m in enumerate(mons) if m["id"] == cur_id), min(self.i, max(0, len(mons) - 1)))

    async def build(self):
        m = self.mons[self.i]
        embed = card_embed(m, self.ctx.clean_prefix)
        embed.set_image(url="attachment://pet.gif")
        self._items()
        return embed, await build_gif_file(m["key"])

    async def refresh(self, interaction):
        if not self.mons:
            self.stop()
            await safe_edit(interaction, content="🐲 Монстр үлдсэнгүй.", embed=None, view=None, attachments=[])
            return
        embed, file = await self.build()
        await safe_edit(interaction, embed=embed, view=self, attachments=[file])

    async def on_noop(self, interaction):
        await interaction.response.defer()

    async def _go(self, interaction, i):
        self.i = max(0, min(len(self.mons) - 1, i))
        self.confirm = False
        await self.refresh(interaction)

    async def on_first(self, interaction):
        await self._go(interaction, 0)

    async def on_prev(self, interaction):
        await self._go(interaction, self.i - 1)

    async def on_next(self, interaction):
        await self._go(interaction, self.i + 1)

    async def on_last(self, interaction):
        await self._go(interaction, len(self.mons) - 1)

    async def on_slot(self, interaction):
        slot = int(interaction.data["values"][0])
        m = self.mons[self.i]
        ok = await self.cog.bot.db.mon_set_slot(self.owner_id, m["id"], slot)
        await self.reload()
        await self.refresh(interaction)
        if not ok:
            await interaction.followup.send("❌ Слот өөрчилж чадсангүй.", ephemeral=True)

    async def on_train(self, interaction):
        await interaction.response.defer()
        m = self.mons[self.i]
        user = await self.cog.bot.db.get_user(self.owner_id)
        ok, text = await self.cog.train_core(self.owner_id, m, user)
        await interaction.followup.send(text)
        if ok:
            await self.reload()
            embed, file = await self.build()
            await interaction.edit_original_response(embed=embed, view=self, attachments=[file])

    async def on_sell(self, interaction):
        self.confirm = True
        await self.refresh(interaction)

    async def on_sell_no(self, interaction):
        self.confirm = False
        await self.refresh(interaction)

    async def on_sell_yes(self, interaction):
        m = self.mons[self.i]
        if petdata.is_special(m["line"]):
            self.confirm = False
            await self.refresh(interaction)
            await interaction.followup.send("🔒 VIP / Galaxy амьтныг зарж болохгүй.", ephemeral=True)
            return
        value = petdata.sell_value(m["key"], m["level"], m["rank"])
        ok = await self.cog.bot.db.mon_sell(self.owner_id, m["id"], m["xp"], value)
        self.confirm = False
        await self.reload()
        await self.refresh(interaction)
        await interaction.followup.send(f"💰 {label(m)} зарагдлаа: **{fmt(value)}**." if ok else "❌ Монстр өөрчлөгдсөн байна.", ephemeral=not ok)


class SellView(OwnerView):
    """Монстр зарах дэлгүүр: сонгоод баталгаажуулна, агуулахын нам зэрэглэлийг бөөнөөр зарна."""

    def __init__(self, cog, uid, mons):
        super().__init__(uid, timeout=180)
        self.cog, self.mons = cog, mons
        self.sel: int | None = None
        self.confirm = False
        self._items()

    def _items(self):
        self.clear_items()
        opts = [discord.SelectOption(label=f"{m['name']} Lv{m['level']} {petdata.rank_name(m['rank'])}"[:100],
                                     description=f"#{m['id']} · {fmt(petdata.sell_value(m['key'], m['level'], m['rank']))}",
                                     value=str(m["id"]), emoji=m["emoji"], default=m["id"] == self.sel) for m in self.mons[:25]]
        sel = discord.ui.Select(placeholder="Зарах монстраа сонго", options=opts, row=0)
        sel.callback = self.on_pick
        self.add_item(sel)
        if self.confirm and self.sel:
            m = next(x for x in self.mons if x["id"] == self.sel)
            self.add_item(nav_button(f"✅ Зарах {fmt(petdata.sell_value(m['key'], m['level'], m['rank']))}", self.on_yes, discord.ButtonStyle.danger, row=1))
            self.add_item(nav_button("❌ Болих", self.on_cancel, row=1))
        else:
            self.add_item(nav_button("💰 Зарах", self.on_sell, discord.ButtonStyle.danger, disabled=self.sel is None, row=1))
        n_bulk = sum(1 for m in self.mons if m["slot"] == 0 and m["rank"] <= petdata.R["D"])
        self.add_item(nav_button(f"🧹 Агуулахын -F–D ({n_bulk})", self.on_bulk, disabled=n_bulk == 0, row=1))

    def embed(self):
        total = sum(petdata.sell_value(m["key"], m["level"], m["rank"]) for m in self.mons)
        e = discord.Embed(title="💰 Монстр зарах", color=0xF59E0B,
                          description=(f"Танд **{len(self.mons)}** монстр · бүгдийг зарвал {fmt(total)}\n"
                                       f"Үнэ = хэлбэр × зэрэглэл × түвшин × {int(petdata.SELL_RATE * 100)}%. Багийн монстрыг зарахдаа сайн бодоорой!"))
        if len(self.mons) > 25:
            e.set_footer(text="Эхний 25 монстр жагсаалтад харагдана. Бусдыг `qpet`-ээс зарна.")
        return e

    async def reload(self):
        self.mons = await self.cog.my_mons(self.owner_id)
        if self.sel not in {m["id"] for m in self.mons}:
            self.sel = None
        self.confirm = False
        self._items()

    async def on_pick(self, interaction):
        self.sel = int(interaction.data["values"][0])
        self.confirm = False
        self._items()
        await interaction.response.edit_message(embed=self.embed(), view=self)

    async def on_sell(self, interaction):
        self.confirm = True
        self._items()
        await interaction.response.edit_message(embed=self.embed(), view=self)

    async def on_cancel(self, interaction):
        self.confirm = False
        self._items()
        await interaction.response.edit_message(embed=self.embed(), view=self)

    async def on_yes(self, interaction):
        m = next((x for x in self.mons if x["id"] == self.sel), None)
        txt = "❌ Монстр олдсонгүй."
        if m and petdata.is_special(m["line"]):
            txt = "🔒 VIP / Galaxy амьтныг зарж болохгүй."
        elif m:
            value = petdata.sell_value(m["key"], m["level"], m["rank"])
            ok = await self.cog.bot.db.mon_sell(self.owner_id, m["id"], m["xp"], value)
            txt = f"💰 {label(m)} зарагдлаа: **{fmt(value)}**." if ok else "❌ Монстр өөрчлөгдсөн байна."
        await self.reload()
        await interaction.response.edit_message(embed=self.embed(), view=self)
        await interaction.followup.send(txt)

    async def on_bulk(self, interaction):
        total, n = 0, 0
        for m in self.mons:
            if m["slot"] == 0 and m["rank"] <= petdata.R["D"] and not petdata.is_special(m["line"]):
                value = petdata.sell_value(m["key"], m["level"], m["rank"])
                if await self.cog.bot.db.mon_sell(self.owner_id, m["id"], m["xp"], value):
                    total += value
                    n += 1
        await self.reload()
        await interaction.response.edit_message(embed=self.embed(), view=self)
        await interaction.followup.send(f"🧹 Агуулахын **{n}** монстр зарж **{fmt(total)}** авлаа.")


class DuelView(discord.ui.View):
    def __init__(self, cog, challenger, target, bet):
        super().__init__(timeout=90)
        self.cog, self.challenger, self.target, self.bet = cog, challenger, target, bet
        self.done = False
        self.message = None
        self.add_item(nav_button("⚔️ Тулалцах", self.on_yes, discord.ButtonStyle.success))
        self.add_item(nav_button("🏳️ Татгалзах", self.on_no, discord.ButtonStyle.danger))

    async def interaction_check(self, interaction) -> bool:
        if interaction.user.id != self.target.id:
            await interaction.response.send_message("❌ Энэ уриалга танд хамаагүй.", ephemeral=True)
            return False
        return True

    async def on_yes(self, interaction):
        if self.done:
            await interaction.response.defer()
            return
        self.done = True
        self.stop()
        await interaction.response.defer()
        res, err = await self.cog.run_duel(self.challenger, self.target, self.bet)
        if err:
            await interaction.edit_original_response(content=None, embed=discord.Embed(description=err, color=0xEF4444), view=None)
            return
        data, text = res
        f = discord.File(io.BytesIO(data), filename="duel.gif")
        e = discord.Embed(title="⚔️ Дуэлийн үр дүн", description=text, color=0x22C55E)
        e.set_image(url="attachment://duel.gif")
        await interaction.edit_original_response(content=None, embed=e, view=None, attachments=[f])

    async def on_no(self, interaction):
        if self.done:
            await interaction.response.defer()
            return
        self.done = True
        self.stop()
        await interaction.response.edit_message(content=None, embed=discord.Embed(description="🏳️ Уриалгаас татгалзлаа.", color=0x94A3B8), view=None)

    async def on_timeout(self):
        if self.message is not None and not self.done:
            try:
                await self.message.edit(content=None, embed=discord.Embed(description="⌛ Хариу ирсэнгүй.", color=0x94A3B8), view=None)
            except Exception:
                pass


class EncounterView(OwnerView):
    """Газрын зураг дээрх зэрлэг монстртой тулаан. Чадвараар шархдуулаад бөмбөг шид: шархадсан байх тусам барих магадлал өснө."""

    def __init__(self, cog, ctx, zmap, team, line, level, rank):
        super().__init__(ctx.author.id, timeout=240)
        self.cog, self.ctx, self.zmap, self.team = cog, ctx, zmap, team
        self.fighters = [fighter_of(m) for m in team]
        self.act = 0
        self.wild_key = petdata.form_of(line, level)
        self.line, self.level, self.rank = line, level, rank
        self.wild = petdata._F(self.wild_key, level, rank)
        self.log: list[str] = [f"🌿 **{zmap[1]}**-д зэрлэг монстр гарч ирлээ!"]
        self.balls: dict[str, int] = {}
        self.over = False
        self.busy = False
        self.result: str | None = None

    @property
    def me(self) -> petdata._F:
        return self.fighters[self.act]

    def hp_frac(self) -> float:
        return self.wild.hp / max(1, self.wild.maxhp)

    def _sync(self):
        """Copycat зэрлэг амьтан эсвэл өөрийн монстрыг хуулж хувирна."""
        if petdata.sync_copy(self.me, self.wild):
            self.log.append(f"🎭 **{self.team[self.act]['name']}** зэрлэг **{PETS_BY_KEY[self.wild_key].name}** болон хувирлаа!")
        if petdata.sync_copy(self.wild, self.me):
            self.log.append(f"🎭 Зэрлэг Copycat **{self.team[self.act]['name']}** болон хувирлаа!")

    async def build(self):
        self._sync()
        self.balls = await self.cog.balls_of(self.owner_id)
        wf = PETS_BY_KEY[self.wild_key]
        info = self.team[self.act]
        title = f"{self.zmap[2]} {self.zmap[1]} · зэрлэг {wf.emoji} {wf.name} {petdata.rank_tag(self.rank)} Lv{self.level}"
        status = ""
        if not self.over:
            status = (f"\n\nТаны: {label(info)}\n"
                      f"🎯 Бөмбөг барих магадлал одоо: " + (", ".join(f"{BALL_EMOJI[k]} {pct_ball(k, self.level, self.rank, self.hp_frac())}" for k in list(self.balls)[:5]) or "бөмбөггүй"))
        e = discord.Embed(title=title[:250], description="\n".join(self.log[-5:]) + status, color=0xF97316 if not self.over else 0x22C55E)
        e.set_footer(text="Шархдуулаад бөмбөг шидэх нь хамгийн сайн · зэрлэг амьтан зугтаж магадгүй")
        data = await asyncio.to_thread(battleart.scene_png, side_of(self.me), side_of(self.wild))
        file = discord.File(io.BytesIO(data), filename="scene.png")
        e.set_image(url="attachment://scene.png")
        self._items()
        return e, file

    def _items(self):
        self.clear_items()
        if self.over:
            return
        me = self.me
        for i, mv in enumerate(me.moves[:5]):
            ready = me.cd.get(mv["name"], 0) <= 1
            lab = f"{mv['name']} {mv['power'] or ''}".strip()[:80]
            self.add_item(nav_button(lab, self._skill(i), discord.ButtonStyle.primary if mv["kind"] == "atk" else discord.ButtonStyle.secondary,
                                     disabled=not ready, row=0))
        if self.balls:
            opts = []
            for k, q in list(self.balls.items())[:25]:
                opts.append(discord.SelectOption(label=f"{BALL_NAME[k]} ×{q}", value=k, emoji=BALL_EMOJI[k],
                                                 description=f"барих ≈ {pct_ball(k, self.level, self.rank, self.hp_frac())}"))
            sel = discord.ui.Select(placeholder="🎯 Бөмбөг шидэх", options=opts, row=1)
            sel.callback = self.on_ball
            self.add_item(sel)
        else:
            self.add_item(nav_button("🎯 Бөмбөг алга (qshop monster)", self.on_noop, disabled=True, row=1))
        others = [(i, f) for i, f in enumerate(self.fighters) if i != self.act and f.hp > 0]
        if others:
            opts = [discord.SelectOption(label=f"{self.team[i]['name']} Lv{f.level} ❤️{f.hp}/{f.maxhp}"[:100], value=str(i), emoji="🔄") for i, f in others]
            sel = discord.ui.Select(placeholder="🔄 Монстр солих (нэг нүүдэл)", options=opts, row=2)
            sel.callback = self.on_swap
            self.add_item(sel)
        self.add_item(nav_button("🏃 Зугтах", self.on_flee, discord.ButtonStyle.danger, row=3))

    async def on_noop(self, interaction):
        await interaction.response.defer()

    # ---- тулааны нүүдэл ----
    def _desc_ev(self, who: str, ev: dict, tgt: str) -> str:
        if ev["kind"] == "skip":
            return f"😵 {who} ухаан алдсан тул нүүдэл алгасав"
        if ev["miss"]:
            return f"💨 {who} **{ev['move']}** — алдлаа"
        if ev["kind"] == "heal":
            return f"💚 {who} **{ev['move']}**: +{ev['heal']} HP"
        if ev["kind"] == "guard":
            return f"🛡️ {who} **{ev['move']}**: хамгаалалт"
        if ev["kind"] == "boost":
            return f"🔥 {who} **{ev['move']}**: хүч нэмэгдлээ"
        t = f"⚔️ {who} **{ev['move']}** → {tgt} -{ev['dmg']}"
        if ev["eff"] > 1:
            t += " (давуу тал!)"
        elif ev["eff"] < 1:
            t += " (сул)"
        if ev["crit"]:
            t += " 💥"
        if ev["heal"]:
            t += f" (+{ev['heal']} HP сорлоо)"
        return t

    async def _wild_turn(self):
        """Зэрлэг амьтны хариу цохилт; баг ухаан алдвал дараагийн амьд монстрыг гаргана."""
        if self.wild.hp <= 0 or self.over:
            return
        if self.hp_frac() <= 0.25 and random.random() < 0.06:
            self.log.append(f"💨 Зэрлэг **{PETS_BY_KEY[self.wild_key].name}** зугтлаа!")
            await self._finish("fled")
            return
        ev = petdata._act(self.wild, self.me, random)
        self.log.append(self._desc_ev("Зэрлэг", ev, self.team[self.act]["name"]))
        if self.me.hp <= 0:
            self.log.append(f"😵 **{self.team[self.act]['name']}** ухаан алдлаа!")
            nxt = next((i for i, f in enumerate(self.fighters) if f.hp > 0), None)
            if nxt is None:
                self.log.append("💔 Таны баг бүгд ухаан алдлаа.")
                await self._finish("lost")
            else:
                self.act = nxt
                self.log.append(f"➡️ **{self.team[nxt]['name']}** тулаанд орлоо.")

    async def _finish(self, result: str):
        self.over = True
        self.result = result
        self.stop()

    async def _update(self, interaction):
        embed, file = await self.build()
        await safe_edit(interaction, embed=embed, view=self if not self.over else None, attachments=[file])

    def _skill(self, idx: int):
        async def cb(interaction):
            if self.busy or self.over:
                await interaction.response.defer()
                return
            self.busy = True
            try:
                await interaction.response.defer()
                mv = self.me.moves[idx]
                if self.me.cd.get(mv["name"], 0) > 1:
                    await interaction.followup.send("⏳ Энэ чадвар сэргэж байна.", ephemeral=True)
                    return
                ev = petdata._act(self.me, self.wild, random, mv, floor=1)
                self.log.append(self._desc_ev(self.team[self.act]["name"], ev, "зэрлэг"))
                if ev["over"] and self.wild.hp <= 1:
                    self.log.append("💫 Зэрлэг амьтан дийлдлээ — одоо бөмбөг шидвэл барина!")
                    if random.random() < petdata.tame_chance(self.rank):
                        await self._capture(interaction, "tame")
                        return
                await self._wild_turn()
                if self.over and self.result != "captured":
                    await self._end_msg(interaction)
                    return
                await self._update(interaction)
            finally:
                self.busy = False
        return cb

    async def on_swap(self, interaction):
        if self.busy or self.over:
            await interaction.response.defer()
            return
        self.busy = True
        try:
            await interaction.response.defer()
            self.act = int(interaction.data["values"][0])
            self.log.append(f"🔄 **{self.team[self.act]['name']}** тулаанд орлоо.")
            await self._wild_turn()
            if self.over:
                await self._end_msg(interaction)
                return
            await self._update(interaction)
        finally:
            self.busy = False

    async def on_ball(self, interaction):
        if self.busy or self.over:
            await interaction.response.defer()
            return
        self.busy = True
        try:
            await interaction.response.defer()
            key = interaction.data["values"][0]
            db = self.cog.bot.db
            if await db.mon_count(self.owner_id) >= petdata.BOX_LIMIT:
                await interaction.followup.send("📦 Агуулах дүүрсэн. `qpetshop` дээр зарна уу.", ephemeral=True)
                return
            if not await db.remove_item(self.owner_id, key, 1):
                await interaction.followup.send("❌ Тэр бөмбөг танд алга.", ephemeral=True)
                await self._update(interaction)
                return
            p = petdata.catch_chance(key, self.level, self.rank, self.hp_frac())
            if random.random() < p:
                self.log.append(f"{BALL_EMOJI[key]} **{BALL_NAME[key]}** шидлээ ({pct(p)}) — амжилттай!")
                await self._capture(interaction, "ball")
                return
            self.log.append(f"{BALL_EMOJI[key]} **{BALL_NAME[key]}** шидлээ ({pct(p)}) — сугарч гарлаа!")
            if random.random() < 0.10:
                self.log.append(f"💨 Зэрлэг **{PETS_BY_KEY[self.wild_key].name}** зугтлаа!")
                await self._finish("fled")
                await self._end_msg(interaction)
                return
            await self._wild_turn()
            if self.over:
                await self._end_msg(interaction)
                return
            await self._update(interaction)
        finally:
            self.busy = False

    async def on_flee(self, interaction):
        self.log.append("🏃 Та зугтлаа.")
        await interaction.response.defer()
        await self._finish("flee")
        await self._end_msg(interaction)

    async def _capture(self, interaction, how: str):
        mid, slot = await self.cog.add_monster(self.owner_id, self.line, self.level, self.rank)
        name = PETS_BY_KEY[self.wild_key].name
        where = f"{slot}-р слотод" if slot else "агуулахад"
        self.log.append(f"🎉 **{name}** {petdata.rank_tag(self.rank)} Lv{self.level} танд нэгдлээ ({where}) `#{mid}`" +
                        (" — өөрөө дагалаа!" if how == "tame" else ""))
        xp = 40 + self.level * 6 + self.rank * 20
        notes = await self.cog.give_xp(self.team[self.act]["id"], xp)
        self.log.append(f"+{xp} XP · " + " ".join(notes) if notes else f"+{xp} XP")
        await self._finish("captured")
        await self._end_msg(interaction)

    async def _end_msg(self, interaction):
        embed, file = await self.build()
        color = {"captured": 0x22C55E, "lost": 0xEF4444}.get(self.result, 0x94A3B8)
        embed.color = color
        embed.description = "\n".join(self.log[-6:])
        embed.set_footer(text=f"Дахин хайх: qexplore {self.zmap[0]} ({EXPLORE_CD} сек)")
        await safe_edit(interaction, embed=embed, view=None, attachments=[file])

    async def on_timeout(self):
        if self.message is not None and not self.over:
            try:
                await self.message.edit(content="⌛ Зэрлэг монстр холдлоо.", view=None)
            except Exception:
                pass


class WorldView(discord.ui.View):
    """Ховор монстрын нийтлэг мессеж дээрх товчнууд (ботыг дахин асаахад ч үлдэнэ)."""

    def __init__(self, cog):
        super().__init__(timeout=None)
        self.cog = cog
        b1 = discord.ui.Button(label="⚔️ Дайрах", style=discord.ButtonStyle.danger, custom_id="pet:world:hit")
        b1.callback = self.on_hit
        b2 = discord.ui.Button(label="🎯 Бөмбөг шидэх", style=discord.ButtonStyle.success, custom_id="pet:world:ball")
        b2.callback = self.on_ball
        self.add_item(b1)
        self.add_item(b2)

    async def _current(self, interaction):
        db = self.cog.bot.db
        sp = await db.world_current(time.time())
        if sp is None:
            await interaction.response.send_message("💨 Энэ ховор монстр баригдсан эсвэл зугтсан.", ephemeral=True)
            return None
        mids = {r["message_id"] for r in await db.world_msgs(sp["id"])}
        if mids and interaction.message is not None and interaction.message.id not in mids:
            await interaction.response.send_message("💨 Энэ мессеж хуучирсан.", ephemeral=True)
            return None
        return sp

    def _cd(self, uid: int, kind: str, secs: float):
        now = time.time()
        left = secs - (now - self.cog._world_cd.get((uid, kind), 0))
        if left > 0:
            return left
        self.cog._world_cd[(uid, kind)] = now
        return 0

    async def on_hit(self, interaction):
        sp = await self._current(interaction)
        if sp is None:
            return
        uid = interaction.user.id
        team = await self.cog.my_team(uid)
        if not team:
            await interaction.response.send_message("🐲 Танд баг алга. `qstart`", ephemeral=True)
            return
        left = self._cd(uid, "hit", WORLD_HIT_CD)
        if left:
            await interaction.response.send_message(f"⏳ {int(left)} сек хүлээнэ үү.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True)
        db = self.cog.bot.db
        await db.world_try(sp["id"])
        lead = team[0]
        notes = await self.cog.give_xp(lead["id"], 20 + sp["level"])
        sp2 = await db.world_get(sp["id"])
        hp = petdata.world_hp_frac(sp2["tries"])
        await interaction.followup.send(f"⚔️ {label(lead)} дайрлаа! Ховор монстр ядарлаа ({int(hp * 100)}% HP). +{20 + sp['level']} XP " + " ".join(notes), ephemeral=True)
        try:
            e, f = await self.cog.world_embed(sp2)
            await interaction.message.edit(embed=e, attachments=[f])
        except Exception:
            pass

    async def on_ball(self, interaction):
        sp = await self._current(interaction)
        if sp is None:
            return
        uid = interaction.user.id
        balls = await self.cog.balls_of(uid)
        if not balls:
            await interaction.response.send_message("🔮 Танд бөмбөг алга. `qshop monster`", ephemeral=True)
            return
        hp = petdata.world_hp_frac(sp["tries"])
        opts = [discord.SelectOption(label=f"{BALL_NAME[k]} ×{q}", value=k, emoji=BALL_EMOJI[k],
                                     description=f"барих ≈ {pct_ball(k, sp['level'], sp['rnk'], hp)}") for k, q in list(balls.items())[:25]]
        view = discord.ui.View(timeout=60)
        sel = discord.ui.Select(placeholder="Аль бөмбөгөөр шидэх вэ?", options=opts)

        async def picked(inter2):
            await self.throw(inter2, sp["id"], inter2.data["values"][0])
        sel.callback = picked
        view.add_item(sel)
        await interaction.response.send_message("🎯 Бөмбөгөө сонго:", view=view, ephemeral=True)

    async def throw(self, interaction, wid: int, key: str):
        db = self.cog.bot.db
        uid = interaction.user.id
        await interaction.response.defer(ephemeral=True)
        now = time.time()
        sp = await db.world_get(wid)
        if sp is None or sp["caught_by"] or sp["expires"] <= now:
            await interaction.followup.send("💨 Энэ монстр баригдсан эсвэл зугтсан.", ephemeral=True)
            return
        left = self._cd(uid, "ball", WORLD_BALL_CD)
        if left:
            await interaction.followup.send(f"⏳ {int(left)} сек хүлээнэ үү.", ephemeral=True)
            return
        if await db.mon_count(uid) >= petdata.BOX_LIMIT:
            await interaction.followup.send("📦 Агуулах дүүрсэн. `qpetshop` дээр зарна уу.", ephemeral=True)
            return
        if not await db.remove_item(uid, key, 1):
            await interaction.followup.send("❌ Тэр бөмбөг танд алга.", ephemeral=True)
            return
        p = petdata.catch_chance(key, sp["level"], sp["rnk"], petdata.world_hp_frac(sp["tries"]))
        await db.world_try(wid)
        if random.random() < p and await db.world_claim(wid, uid, time.time()):
            mid, slot = await self.cog.add_monster(uid, sp["line"], sp["level"], sp["rnk"])
            name = petdata.FORMS[petdata.form_of(sp["line"], sp["level"])]["name"]
            await interaction.followup.send(f"🎉 {BALL_EMOJI[key]} **{name}** {petdata.rank_tag(sp['rnk'])} Lv{sp['level']} баригдлаа! `#{mid}` " + (f"({slot}-р слот)" if slot else "(агуулах)"), ephemeral=True)
            await self.cog.world_close(await db.world_get(wid), uid)
            return
        await interaction.followup.send(f"{BALL_EMOJI[key]} {BALL_NAME[key]} ({pct(p)}) — сугарч гарлаа. Дайрж ядраавал магадлал өснө!", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(Pets(bot))
