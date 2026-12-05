"""Админы хяналтын командууд (qadmin log / transfers / warn / ban / luck / leave). `Admin` cog-д mixin-ээр холбогдоно."""
import re
import time

import discord

import balance
from ui import OwnerView
from utils import fmt, reply

TRANSFER_LIMIT = 1_000_000
TRANSFER_WINDOW = 7 * 86400
ID_RE = re.compile(r"<@!?(\d+)>|(\d{15,25})")


def parse_uid(text: str):
    m = ID_RE.fullmatch(text.strip())
    return int(m.group(1) or m.group(2)) if m else None


def made_at(uid: int) -> int:
    """Discord хэрэглэгчийн ID-аас акаунт үүссэн цаг (unix)."""
    return int(discord.utils.snowflake_time(uid).timestamp())


def age_days(uid: int) -> int:
    return max(0, int((time.time() - made_at(uid)) / 86400))


def bar(n: int, top: int, width: int = 10) -> str:
    k = 0 if top <= 0 else max(1 if n else 0, round(n / top * width))
    return "█" * k + "░" * (width - k)


class LogView(OwnerView):
    """qadmin log: сонголтоор хуудас сольж харна."""

    PAGES = [
        ("overview", "Тойм", "📋", "Үндсэн мэдээлэл, серверүүд"),
        ("commands", "Командууд", "⌨️", "Хамгийн их хэрэглэсэн командууд"),
        ("transfers", "Шилжүүлэг", "💸", "Хэнд, хэнээс мөнгө шилжсэн"),
        ("casino", "Casino", "🎰", "Хожил, алдагдал, тэнцвэр"),
        ("warns", "Warn", "⚠️", "Анхааруулгууд"),
        ("recent", "Сүүлийн үйлдэл", "🕒", "Сүүлд ашигласан командууд"),
    ]

    def __init__(self, cog, owner_id: int, uid: int, name: str):
        super().__init__(owner_id, timeout=240)
        self.cog, self.uid, self.name = cog, uid, name
        sel = discord.ui.Select(
            placeholder="📂 Хуудас сонгох...",
            options=[discord.SelectOption(label=t, value=k, emoji=e, description=d) for k, t, e, d in self.PAGES],
        )
        sel.callback = self.on_select
        self.add_item(sel)
        self.sel = sel

    async def on_select(self, interaction: discord.Interaction):
        page = self.sel.values[0]
        embed = await self.cog.log_embed(self.uid, self.name, page)
        await interaction.response.edit_message(embed=embed, view=self)


class AdminTools:
    """Админ командууд. self.bot байх ёстой."""

    # ---------- туслах ----------
    async def _resolve(self, ctx, text: str):
        """(uid, нэр) — ID, @mention. Серверт байхгүй хүн ч болно."""
        uid = parse_uid(text)
        if uid is None:
            await reply(ctx, "❌ Хүн олдсонгүй. @дурдаж эсвэл Discord ID (тоо) бичнэ үү.")
            return None, ""
        name = f"<@{uid}>"
        try:
            u = await self.bot.fetch_user(uid)
            name = f"{u} ({u.id})"
        except Exception:
            pass
        return uid, name

    async def _protected(self, ctx, uid: int) -> bool:
        """Эзэн, админ, өөрийгөө, ботыг хориглох/анхааруулах боломжгүй."""
        from perms import is_admin
        if uid == ctx.author.id or uid == self.bot.user.id:
            await reply(ctx, "❌ Өөрийгөө болон ботыг сонгох боломжгүй.")
            return True
        try:
            u = await self.bot.fetch_user(uid)
        except Exception:
            u = None
        if u is not None and (await self.bot.is_owner(u) or await is_admin(self.bot, u)):
            await reply(ctx, "❌ Админ, эзэнд энэ командыг хэрэглэх боломжгүй.")
            return True
        return False

    async def _audit(self, ctx, action: str, uid: int, amount: int = 0, note: str = ""):
        try:
            await self.bot.db.log_staff(ctx.author.id, action, amount, f"{uid} {note}".strip())
        except Exception:
            pass

    def _gname(self, gid: int) -> str:
        g = self.bot.get_guild(gid)
        return g.name if g else f"сервер {gid}"

    # ---------- qadmin log ----------
    async def _do_log(self, ctx, rest):
        if not rest:
            await reply(ctx, f"❌ Хэрэглээ: `{ctx.clean_prefix}admin log @хүн`")
            return
        uid, name = await self._resolve(ctx, rest[0])
        if uid is None:
            return
        view = LogView(self, ctx.author.id, uid, name)
        view.message = await reply(ctx, embed=await self.log_embed(uid, name, "overview"), view=view)

    async def log_embed(self, uid: int, name: str, page: str) -> discord.Embed:
        db = self.bot.db
        e = discord.Embed(color=0x6366F1)
        e.set_author(name=f"🕵️ Log · {name}")
        if page == "overview":
            u = await db.get_user(uid)
            span = await db.cmd_span(uid)
            top = await db.cmd_top(uid, 200)
            total_cmds = sum(r["n"] for r in top)
            ban = uid in self.bot.banned
            warns = await db.warns_of(uid)
            sent, recv = await db.transfer_used(uid, TRANSFER_WINDOW)
            e.title = "📋 Тойм"
            e.add_field(name="🆔 Акаунт", value=f"Үүссэн: <t:{made_at(uid)}:D> (<t:{made_at(uid)}:R>)\nID: `{uid}`", inline=False)
            if u["registered"]:
                total = u["balance"] + u["bank"] + u["safe_money"]
                e.add_field(name="💰 Хөрөнгө", value=f"Хэтэвч {fmt(u['balance'])}\nБанк {fmt(u['bank'])}\nНийт **{fmt(total)}**", inline=True)
            else:
                e.add_field(name="💰 Хөрөнгө", value="Бүртгүүлээгүй", inline=True)
            e.add_field(name="🛡️ Төлөв", value=f"Хориг: **{'ТИЙМ 🚫' if ban else 'үгүй'}**\nWarn: **{len(warns)}**\nШорон: {'тийм' if u['jail_until'] > time.time() else 'үгүй'}", inline=True)
            e.add_field(name="💸 7 хоног", value=f"Илгээсэн {fmt(sent)}\nХүлээн авсан {fmt(recv)}\n(хязгаар {fmt(TRANSFER_LIMIT)})", inline=True)
            if span and span["n"]:
                e.add_field(name="⏱️ Бот ашигласан (14 хоног)",
                            value=f"Анх: <t:{int(span['first'])}:R> · Сүүлд: <t:{int(span['last'])}:R>\nКоманд: **{span['n']}** (нийт {total_cmds})", inline=False)
            gl = await db.cmd_guilds(uid)
            if gl:
                e.add_field(name="🌐 Серверүүд (14 хоног)", value="\n".join(f"**{self._gname(r['guild_id'])}** — {r['n']} команд" for r in gl[:8]), inline=False)
        elif page == "commands":
            rows = await db.cmd_top(uid, 15)
            e.title = "⌨️ Хамгийн их хэрэглэсэн командууд"
            if not rows:
                e.description = "Команд бүртгэгдээгүй."
            else:
                top = rows[0]["n"]
                e.description = "\n".join(f"`{r['cmd']:<14}` {bar(r['n'], top)} **{r['n']}** · <t:{int(r['last_ts'])}:R>" for r in rows)
        elif page == "transfers":
            rows = await db.transfers_of(uid, 15)
            sent_all, recv_all, n = await db.transfer_totals(uid)
            sent, recv = await db.transfer_used(uid, TRANSFER_WINDOW)
            e.title = "💸 Мөнгөний шилжүүлэг"
            e.description = (f"Нийт: илгээсэн **{fmt(sent_all)}** · хүлээн авсан **{fmt(recv_all)}** · {n} удаа\n"
                             f"7 хоног: илгээсэн {fmt(sent)} / хүлээн авсан {fmt(recv)} (хязгаар {fmt(TRANSFER_LIMIT)})\n\n")
            if rows:
                e.description += "\n".join(
                    (f"➡️ <@{r['to_id']}> · **{fmt(r['amount'])}** · <t:{int(r['ts'])}:R>" if r["from_id"] == uid
                     else f"⬅️ <@{r['from_id']}> · **{fmt(r['amount'])}** · <t:{int(r['ts'])}:R>") for r in rows)
            else:
                e.description += "Шилжүүлэг алга. (give, амьтны/казиногийн хоёр хүний бооцоо орно)"
        elif page == "casino":
            st = await db.casino_stats(uid)
            n24, n7 = await db.casino_net(uid, 86400), await db.casino_net(uid, 7 * 86400)
            luck = await db.get_casino_luck(uid)
            edge = balance.edge_of(n24, n7, luck)
            e.title = "🎰 Casino"
            rtp = f"{st['wins'] / st['bets'] * 100:.1f}%" if st["bets"] else "—"
            e.add_field(name="Нийт (30 хоног)", value=f"Тоглосон: **{st['games']}**\nБооцоо: {fmt(st['bets'])}\nХожил: {fmt(st['wins'])}\nБуцаалт (RTP): **{rtp}**", inline=True)
            e.add_field(name="Цэвэр ашиг", value=f"24 цаг: **{n24:+,}₮**\n7 хоног: **{n7:+,}₮**", inline=True)
            state = "хожил багасч байна" if edge > 0 else ("хожил нэмэгдэж байна" if edge < 0 else "энгийн")
            e.add_field(name="⚖️ Тэнцвэр", value=f"Автомат: **{balance.auto_heat(n24, n7) * 100:.0f}%**\nАдмин luck: **{luck:+d}%**\nОдоо: {edge * 100:+.0f}% ({state})", inline=True)
        elif page == "warns":
            rows = await db.warns_of(uid)
            e.title = f"⚠️ Warn ({len(rows)})"
            e.description = "\n".join(f"`#{r['id']}` <t:{int(r['ts'])}:d> · <@{r['by_id']}>\n└ {r['reason']}" for r in rows[:10]) or "Анхааруулга байхгүй."
        else:
            rows = await db.cmd_recent(uid, 25)
            e.title = "🕒 Сүүлийн үйлдлүүд"
            e.description = "\n".join(f"<t:{int(r['ts'])}:R> · `{r['cmd']}` · {self._gname(r['guild_id'])}" for r in rows) or "Бүртгэл алга."
        return e

    # ---------- qadmin transfers ----------
    async def _do_transfers(self, ctx, rest):
        db = self.bot.db
        uid = None
        if rest:
            uid, _ = await self._resolve(ctx, rest[0])
            if uid is None:
                return
        rows = await (db.transfers_of(uid, 20) if uid else db.transfers_recent(20))
        e = discord.Embed(title="💸 Мөнгөний шилжүүлэг" + (f" · <@{uid}>" if uid else " · сүүлийн 20"), color=0x22C55E)
        e.description = "\n".join(f"<@{r['from_id']}> ➡️ <@{r['to_id']}> · **{fmt(r['amount'])}** · <t:{int(r['ts'])}:R>" for r in rows) or "Шилжүүлэг алга."
        if not uid:
            pairs = await db.transfer_pairs(7, 8)
            if pairs:
                e.add_field(name="🔎 7 хоногт хамгийн их мөнгө шилжсэн хосууд (alt account шалгах)",
                            value="\n".join(f"<@{p['from_id']}> ➡️ <@{p['to_id']}> · **{fmt(p['total'])}** ({p['n']} удаа)" for p in pairs), inline=False)
        await reply(ctx, embed=e)

    # ---------- warn / сануулга ----------
    async def _dm(self, uid: int, embed: discord.Embed) -> bool:
        try:
            u = await self.bot.fetch_user(uid)
            await u.send(embed=embed)
            return True
        except Exception:
            return False

    async def _do_warn(self, ctx, rest):
        if len(rest) < 2:
            await reply(ctx, f"❌ Хэрэглээ: `{ctx.clean_prefix}admin warn @хүн <шалтгаан>`")
            return
        uid, name = await self._resolve(ctx, rest[0])
        if uid is None or await self._protected(ctx, uid):
            return
        reason = " ".join(rest[1:]).strip()
        wid = await self.bot.db.add_warn(uid, ctx.author.id, reason)
        n = len(await self.bot.db.warns_of(uid))
        await self._audit(ctx, "warn", uid, wid, reason[:80])
        e = discord.Embed(title=f"⚠️ Анхааруулга #{wid}", description=f"**Шалтгаан:** {reason}\n\nДахин зөрчвөл ботоос хориглогдож магадгүй.", color=0xF59E0B)
        e.set_footer(text=f"Таны нийт анхааруулга: {n}")
        sent = await self._dm(uid, e)
        await reply(ctx, f"⚠️ {name}-д warn **#{wid}** өглөө (нийт {n}). " + ("DM-ээр очлоо." if sent else "DM хаалттай тул зөвхөн бүртгэгдлээ."))

    async def _do_warns(self, ctx, rest):
        if not rest:
            await reply(ctx, f"❌ Хэрэглээ: `{ctx.clean_prefix}admin warns @хүн`")
            return
        uid, name = await self._resolve(ctx, rest[0])
        if uid is None:
            return
        view = LogView(self, ctx.author.id, uid, name)
        view.message = await reply(ctx, embed=await self.log_embed(uid, name, "warns"), view=view)

    async def _do_unwarn(self, ctx, rest):
        if not rest or not rest[0].lstrip("#").isdigit():
            await reply(ctx, f"❌ Хэрэглээ: `{ctx.clean_prefix}admin unwarn <warn №>`")
            return
        ok = await self.bot.db.delete_warn(int(rest[0].lstrip("#")))
        await reply(ctx, "✅ Warn устгагдлаа." if ok else "❌ Ийм warn алга.")

    async def _do_notice(self, ctx, rest):
        if len(rest) < 2:
            await reply(ctx, f"❌ Хэрэглээ: `{ctx.clean_prefix}admin notice @хүн <сануулга>`")
            return
        uid, name = await self._resolve(ctx, rest[0])
        if uid is None:
            return
        text = " ".join(rest[1:]).strip()
        e = discord.Embed(title="📢 Админаас сануулга", description=text, color=0x38BDF8)
        sent = await self._dm(uid, e)
        await self._audit(ctx, "notice", uid, 0, text[:80])
        await reply(ctx, f"📢 {name}-д сануулга " + ("DM-ээр очлоо." if sent else "очсонгүй (DM хаалттай)."))

    # ---------- ID-гаар хориг ----------
    async def _do_ban(self, ctx, rest):
        if not rest:
            await reply(ctx, f"❌ Хэрэглээ: `{ctx.clean_prefix}admin ban <ID|@хүн> [шалтгаан]`")
            return
        uid, name = await self._resolve(ctx, rest[0])
        if uid is None or await self._protected(ctx, uid):
            return
        reason = " ".join(rest[1:]).strip()
        if not await self.bot.db.ban_user(uid, ctx.author.id, reason):
            await reply(ctx, f"ℹ️ {name} аль хэдийн хоригтой байна.")
            return
        self.bot.banned.add(uid)
        await self._audit(ctx, "ban", uid, 0, reason[:80])
        await reply(ctx, f"🚫 {name}-г **бүх серверт** хоригллоо. Одоо ямар ч серверээс ботыг ашиглаж чадахгүй." + (f"\nШалтгаан: {reason}" if reason else ""))

    async def _do_unban(self, ctx, rest):
        if not rest:
            await reply(ctx, f"❌ Хэрэглээ: `{ctx.clean_prefix}admin unban <ID|@хүн>`")
            return
        uid, name = await self._resolve(ctx, rest[0])
        if uid is None:
            return
        ok = await self.bot.db.unban_user(uid)
        self.bot.banned.discard(uid)
        if ok:
            await self._audit(ctx, "unban", uid)
        await reply(ctx, f"✅ {name}-ийн хоригийг цуцаллаа." if ok else f"ℹ️ {name} хоригтой биш байна.")

    async def _do_bans(self, ctx, rest):
        rows = await self.bot.db.ban_list(30)
        e = discord.Embed(title=f"🚫 Хоригдсон хэрэглэгчид ({len(rows)})", color=0xEF4444)
        e.description = "\n".join(f"`{r['user_id']}` <@{r['user_id']}> · <t:{int(r['ts'])}:d> · {r['reason'] or '—'}" for r in rows) or "Хоригтой хүн алга."
        gl = sorted(self.bot.banned_guilds)
        if gl:
            e.add_field(name="🏴 Хар жагсаалтын сервер", value="\n".join(f"`{g}`" for g in gl[:20]), inline=False)
        await reply(ctx, embed=e)

    # ---------- casino luck ----------
    async def _do_luck(self, ctx, rest):
        if len(rest) < 2:
            await reply(ctx, f"❌ Хэрэглээ: `{ctx.clean_prefix}admin luck @хүн <-90..90 | reset>` (+ бол хожих магадлал өснө, - бол буурна)")
            return
        uid, name = await self._resolve(ctx, rest[0])
        if uid is None:
            return
        raw = rest[1].lower().lstrip("+")
        if raw in ("reset", "0", "off"):
            val = 0
        elif re.fullmatch(r"-?\d{1,3}", raw):
            val = max(-balance.MAX_LUCK, min(balance.MAX_LUCK, int(raw)))
        else:
            await reply(ctx, "❌ Утга буруу. Жишээ: `+30`, `-40`, `reset`.")
            return
        await self.bot.db.set_casino_luck(uid, val)
        await self._audit(ctx, "luck", uid, val)
        word = "хожих магадлал нэмэгдэнэ" if val > 0 else ("хожих магадлал буурна" if val < 0 else "энгийн болов")
        await reply(ctx, f"🎰 {name}: casino luck **{val:+d}%** ({word}).")

    # ---------- сервер орхиулах (зөвхөн эзэн) ----------
    async def _do_leave(self, ctx, rest):
        if not await self.bot.is_owner(ctx.author):
            await reply(ctx, "🚫 Энэ командыг зөвхөн ботын эзэн ашиглана.")
            return
        if not rest or not rest[0].isdigit():
            await reply(ctx, f"❌ Хэрэглээ: `{ctx.clean_prefix}admin leave <серверийн ID> confirm [blacklist]`. ID-г `{ctx.clean_prefix}servers`-ээс харна.")
            return
        g = self.bot.get_guild(int(rest[0]))
        if g is None:
            await reply(ctx, "❌ Бот тэр серверт алга.")
            return
        flags = [x.lower() for x in rest[1:]]
        if "confirm" not in flags:
            await reply(ctx, f"⚠️ **{g.name}** ({g.member_count} гишүүн) серверээс бот гарна. Баталгаажуулах: `{ctx.clean_prefix}admin leave {g.id} confirm` (дахин орохоос сэргийлэх бол `blacklist` нэм).")
            return
        if "blacklist" in flags:
            await self.bot.db.ban_guild(g.id, f"{g.name} · by {ctx.author.id}")
            self.bot.banned_guilds.add(g.id)
        await self._audit(ctx, "leave", g.id, g.member_count or 0, g.name[:60])
        name, gid = g.name, g.id
        await g.leave()
        await reply(ctx, f"👋 **{name}** (`{gid}`) серверээс гарлаа." + (" Хар жагсаалтад орсон тул дахин орвол шууд гарна." if "blacklist" in flags else ""))
