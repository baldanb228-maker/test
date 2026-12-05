import asyncio
import os
import time

import aiosqlite

import petdata

# Railway Volume-д хадгалахын тулд Variables дээр DB_PATH=/data/bot.db гэж тавина (үгүй бол ажлын хавтсанд bot.db)
DB_PATH = os.getenv("DB_PATH", "bot.db")
START_BALANCE = 10_000

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id         INTEGER PRIMARY KEY,
    balance         INTEGER NOT NULL DEFAULT 10000,
    bank            INTEGER NOT NULL DEFAULT 0,
    job_id          INTEGER,
    work_count      INTEGER NOT NULL DEFAULT 0,
    last_work       REAL    NOT NULL DEFAULT 0,
    last_fed        REAL    NOT NULL DEFAULT 0,
    created_at      REAL    NOT NULL DEFAULT 0,
    last_daily      REAL    NOT NULL DEFAULT 0,
    daily_streak    INTEGER NOT NULL DEFAULT 0,
    last_burglary   REAL    NOT NULL DEFAULT 0,
    last_workout    REAL    NOT NULL DEFAULT 0,
    strength        INTEGER NOT NULL DEFAULT 0,
    pet             TEXT,
    hunger_notified REAL    NOT NULL DEFAULT 0,
    house           TEXT,
    safe_level      INTEGER NOT NULL DEFAULT 0,
    safe_money      INTEGER NOT NULL DEFAULT 0,
    jail_until      REAL    NOT NULL DEFAULT 0,
    jail_bail       INTEGER NOT NULL DEFAULT 0,
    protect_until   REAL    NOT NULL DEFAULT 0,
    last_rob        REAL    NOT NULL DEFAULT 0,
    last_hack       REAL    NOT NULL DEFAULT 0,
    last_channel    INTEGER NOT NULL DEFAULT 0,
    last_starve     REAL    NOT NULL DEFAULT 0,
    registered      INTEGER NOT NULL DEFAULT 0,
    gender          TEXT,
    age             INTEGER NOT NULL DEFAULT 0,
    country         TEXT,
    skin            TEXT,
    dead            INTEGER NOT NULL DEFAULT 0,
    spouse          INTEGER NOT NULL DEFAULT 0,
    love            INTEGER NOT NULL DEFAULT 0,
    last_date       REAL    NOT NULL DEFAULT 0,
    luck_until      REAL    NOT NULL DEFAULT 0,
    boost_until     REAL    NOT NULL DEFAULT 0,
    last_mine       REAL    NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS inventory (
    user_id  INTEGER NOT NULL,
    item_key TEXT    NOT NULL,
    qty      INTEGER NOT NULL,
    PRIMARY KEY (user_id, item_key)
);
CREATE TABLE IF NOT EXISTS house_items (
    user_id  INTEGER NOT NULL,
    room     TEXT    NOT NULL,
    item_key TEXT    NOT NULL,
    qty      INTEGER NOT NULL,
    PRIMARY KEY (user_id, room, item_key)
);
CREATE TABLE IF NOT EXISTS safe_items (
    user_id  INTEGER NOT NULL,
    item_key TEXT    NOT NULL,
    qty      INTEGER NOT NULL,
    PRIMARY KEY (user_id, item_key)
);
CREATE TABLE IF NOT EXISTS equipped (
    user_id  INTEGER NOT NULL,
    slot     TEXT    NOT NULL,
    item_key TEXT    NOT NULL,
    PRIMARY KEY (user_id, slot)
);
CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS admins (
    user_id INTEGER PRIMARY KEY
);
CREATE TABLE IF NOT EXISTS staff (
    user_id  INTEGER PRIMARY KEY,
    added_by INTEGER NOT NULL DEFAULT 0,
    added_at REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS transfers (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    from_id INTEGER NOT NULL,
    to_id   INTEGER NOT NULL,
    amount  INTEGER NOT NULL,
    ts      REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_transfers_from ON transfers(from_id, ts);
CREATE INDEX IF NOT EXISTS idx_transfers_to ON transfers(to_id, ts);
CREATE TABLE IF NOT EXISTS banned_users (
    user_id INTEGER PRIMARY KEY,
    reason  TEXT NOT NULL DEFAULT '',
    by_id   INTEGER NOT NULL DEFAULT 0,
    ts      REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS banned_guilds (
    guild_id INTEGER PRIMARY KEY,
    reason   TEXT NOT NULL DEFAULT '',
    ts       REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS warns (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    by_id   INTEGER NOT NULL,
    reason  TEXT NOT NULL,
    ts      REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_warns_user ON warns(user_id);
CREATE TABLE IF NOT EXISTS cmd_usage (
    user_id INTEGER NOT NULL,
    cmd     TEXT NOT NULL,
    n       INTEGER NOT NULL DEFAULT 0,
    last_ts REAL NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, cmd)
);
CREATE TABLE IF NOT EXISTS cmd_log (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id  INTEGER NOT NULL,
    guild_id INTEGER NOT NULL DEFAULT 0,
    cmd      TEXT NOT NULL,
    ts       REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_cmdlog_user ON cmd_log(user_id, ts);
CREATE INDEX IF NOT EXISTS idx_cmdlog_guild ON cmd_log(guild_id, ts);
CREATE TABLE IF NOT EXISTS casino_log (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    kind    TEXT NOT NULL,
    amount  INTEGER NOT NULL,
    ts      REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_casino_user ON casino_log(user_id, ts);
CREATE TABLE IF NOT EXISTS monsters (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    owner   INTEGER NOT NULL,
    line    TEXT    NOT NULL,
    xp      INTEGER NOT NULL DEFAULT 0,
    rnk     INTEGER NOT NULL DEFAULT 3,
    slot    INTEGER NOT NULL DEFAULT 0,
    caught  REAL    NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_monsters_owner ON monsters(owner, slot);
CREATE TABLE IF NOT EXISTS world_spawn (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    line      TEXT    NOT NULL,
    level     INTEGER NOT NULL,
    rnk       INTEGER NOT NULL,
    spawned   REAL    NOT NULL,
    expires   REAL    NOT NULL,
    caught_by INTEGER NOT NULL DEFAULT 0,
    tries     INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS world_msgs (
    spawn_id   INTEGER NOT NULL,
    channel_id INTEGER NOT NULL,
    message_id INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS suggestions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL,
    guild_id   INTEGER NOT NULL DEFAULT 0,
    text       TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'open',
    reply      TEXT NOT NULL DEFAULT '',
    handled_by INTEGER NOT NULL DEFAULT 0,
    created_at REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS mon_dex (
    owner     INTEGER NOT NULL,
    line      TEXT    NOT NULL,
    max_stage INTEGER NOT NULL DEFAULT 0,
    first_ts  REAL    NOT NULL DEFAULT 0,
    times     INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (owner, line)
);
CREATE INDEX IF NOT EXISTS idx_dex_line ON mon_dex(line);
CREATE TABLE IF NOT EXISTS staff_log (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    action  TEXT NOT NULL,
    amount  INTEGER NOT NULL DEFAULT 0,
    note    TEXT NOT NULL DEFAULT '',
    at      REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS giveaways (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id   INTEGER NOT NULL DEFAULT 0,
    channel_id INTEGER NOT NULL,
    message_id INTEGER NOT NULL DEFAULT 0,
    host_id    INTEGER NOT NULL,
    prize      INTEGER NOT NULL,
    winners    INTEGER NOT NULL DEFAULT 1,
    ends_at    REAL    NOT NULL,
    status     TEXT    NOT NULL DEFAULT 'active'
);
CREATE TABLE IF NOT EXISTS giveaway_entries (
    giveaway_id INTEGER NOT NULL,
    user_id     INTEGER NOT NULL,
    PRIMARY KEY (giveaway_id, user_id)
);
CREATE TABLE IF NOT EXISTS purchases (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id  INTEGER NOT NULL,
    item_key TEXT NOT NULL,
    price    INTEGER NOT NULL,
    qty      INTEGER NOT NULL DEFAULT 1,
    source   TEXT NOT NULL DEFAULT 'shop',
    ts       REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS auctions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    seller_id   INTEGER NOT NULL,
    item_key    TEXT NOT NULL,
    start_price INTEGER NOT NULL,
    bid         INTEGER NOT NULL DEFAULT 0,
    bidder_id   INTEGER,
    ends_at     REAL NOT NULL,
    status      TEXT NOT NULL DEFAULT 'open',
    final_price INTEGER,
    channel_id  INTEGER,
    created_at  REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS user_history (
    user_id    INTEGER PRIMARY KEY,
    story      TEXT NOT NULL DEFAULT '',
    image      BLOB,
    updated_at REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS dately (
    a_id       INTEGER NOT NULL,
    b_id       INTEGER NOT NULL,
    ts         REAL NOT NULL,
    PRIMARY KEY (a_id, b_id)
);
CREATE TABLE IF NOT EXISTS shop_stock (
    item_key TEXT PRIMARY KEY,
    day      INTEGER NOT NULL,
    sold     INTEGER NOT NULL
);
"""

# Өмнөх хувилбарын bot.db байвал дутуу баганыг нэмнэ
MIGRATIONS = {
    "bank": "INTEGER NOT NULL DEFAULT 0",
    "last_daily": "REAL NOT NULL DEFAULT 0",
    "daily_streak": "INTEGER NOT NULL DEFAULT 0",
    "last_burglary": "REAL NOT NULL DEFAULT 0",
    "last_workout": "REAL NOT NULL DEFAULT 0",
    "strength": "INTEGER NOT NULL DEFAULT 0",
    "pet": "TEXT",
    "hunger_notified": "REAL NOT NULL DEFAULT 0",
    "house": "TEXT",
    "safe_level": "INTEGER NOT NULL DEFAULT 0",
    "safe_money": "INTEGER NOT NULL DEFAULT 0",
    "jail_until": "REAL NOT NULL DEFAULT 0",
    "jail_bail": "INTEGER NOT NULL DEFAULT 0",
    "protect_until": "REAL NOT NULL DEFAULT 0",
    "last_rob": "REAL NOT NULL DEFAULT 0",
    "last_hack": "REAL NOT NULL DEFAULT 0",
    "last_channel": "INTEGER NOT NULL DEFAULT 0",
    "last_starve": "REAL NOT NULL DEFAULT 0",
    "registered": "INTEGER NOT NULL DEFAULT 0",
    "gender": "TEXT",
    "age": "INTEGER NOT NULL DEFAULT 0",
    "country": "TEXT",
    "skin": "TEXT",
    "dead": "INTEGER NOT NULL DEFAULT 0",
    "spouse": "INTEGER NOT NULL DEFAULT 0",
    "love": "INTEGER NOT NULL DEFAULT 0",
    "last_date": "REAL NOT NULL DEFAULT 0",
    "luck_until": "REAL NOT NULL DEFAULT 0",
    "boost_until": "REAL NOT NULL DEFAULT 0",
    "last_mine": "REAL NOT NULL DEFAULT 0",
    "hack_level": "INTEGER NOT NULL DEFAULT 0",
    "phone_battery": "INTEGER NOT NULL DEFAULT 100",
    "hair_style": "TEXT",
    "hair_color": "TEXT",
    "makeup": "TEXT",
    "pet_xp": "INTEGER NOT NULL DEFAULT 0",
    "pet_train": "REAL NOT NULL DEFAULT 0",
    "pet_battle": "REAL NOT NULL DEFAULT 0",
    "pet_arena": "REAL NOT NULL DEFAULT 0",
    "pet_explore": "REAL NOT NULL DEFAULT 0",
    "arena_day": "INTEGER NOT NULL DEFAULT 0",
    "arena_n": "INTEGER NOT NULL DEFAULT 0",
    "casino_luck": "INTEGER NOT NULL DEFAULT 0",
}

COOLDOWN_COLUMNS = {"last_burglary", "last_rob", "last_hack", "last_mine", "last_date", "pet_train", "pet_battle", "pet_arena", "pet_explore"}
TOP_EXPR = {
    "bank": "bank",
    "wallet": "balance",
    "total": "balance + bank + safe_money",
}


class Database:
    """SQLite өгөгдлийн сан. Бичих үйлдэл бүрийг lock-оор хамгаална."""

    def __init__(self, path: str = DB_PATH):
        self.path = path
        self.conn: aiosqlite.Connection | None = None
        self.lock = asyncio.Lock()

    async def connect(self):
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self.conn = await aiosqlite.connect(self.path)
        self.conn.row_factory = aiosqlite.Row
        await self.conn.execute("PRAGMA journal_mode=WAL")
        await self.conn.executescript(SCHEMA)
        cur = await self.conn.execute("PRAGMA table_info(users)")
        existing = {r["name"] for r in await cur.fetchall()}
        for col, decl in MIGRATIONS.items():
            if col not in existing:
                await self.conn.execute(f"ALTER TABLE users ADD COLUMN {col} {decl}")
        await self.conn.commit()
        await self._migrate_single_pets()
        await self._backfill_dex()
        await self._prune_logs()

    async def close(self):
        if self.conn:
            await self.conn.close()

    async def _ensure(self, user_id: int):
        """Lock авсан үед хэрэглэгч байхгүй бол үүсгэнэ."""
        now = time.time()
        await self.conn.execute(
            "INSERT OR IGNORE INTO users (user_id, balance, last_fed, created_at) "
            "VALUES (?, ?, ?, ?)",
            (user_id, START_BALANCE, now, now),
        )

    # ---------- хэрэглэгч ----------
    async def get_user(self, user_id: int) -> aiosqlite.Row:
        """Хэрэглэгч байхгүй бол шинээр үүсгээд буцаана."""
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.commit()
            cur = await self.conn.execute(
                "SELECT * FROM users WHERE user_id = ?", (user_id,)
            )
            return await cur.fetchone()

    async def set_last_channel(self, user_id: int, channel_id: int):
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute(
                "UPDATE users SET last_channel = ? WHERE user_id = ?",
                (channel_id, user_id),
            )
            await self.conn.commit()

    async def count_users(self) -> int:
        cur = await self.conn.execute("SELECT COUNT(*) AS n FROM users")
        return (await cur.fetchone())["n"]

    async def top(self, metric: str, limit: int, offset: int = 0):
        expr = TOP_EXPR[metric]
        cur = await self.conn.execute(
            f"SELECT user_id, {expr} AS value FROM users "
            f"ORDER BY value DESC, user_id LIMIT ? OFFSET ?",
            (limit, offset),
        )
        return await cur.fetchall()

    # ---------- хэтэвч ----------
    async def add_balance(self, user_id: int, amount: int):
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                (amount, user_id),
            )
            await self.conn.commit()

    async def set_balance(self, user_id: int, amount: int):
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute(
                "UPDATE users SET balance = ? WHERE user_id = ?", (amount, user_id)
            )
            await self.conn.commit()

    async def spend(self, user_id: int, amount: int) -> bool:
        """Хэтэвчинд хүрэлцэж байвал хасаад True, үгүй бол False."""
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ? "
                "WHERE user_id = ? AND balance >= ?",
                (amount, user_id, amount),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def _pool_add(self, amount: int):
        """Татварын санд нэмнэ (lock барьсан үед дуудна, commit хийхгүй)."""
        if amount > 0:
            await self.conn.execute(
                "INSERT INTO settings (key, value) VALUES ('pool', ?) "
                "ON CONFLICT(key) DO UPDATE SET value = value + excluded.value",
                (amount,),
            )

    async def spend_to_pool(self, user_id: int, amount: int) -> bool:
        """Хэтэвчнээс хасаад татварын санд оруулна (торгууль). Мөнгө хүрэхгүй бол False."""
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ? WHERE user_id = ? AND balance >= ?",
                (amount, user_id, amount),
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            await self._pool_add(amount)
            await self.conn.commit()
            return True

    async def fine(self, user_id: int, amount: int) -> int:
        """Торгууль: хэтэвчинд байгаа хэмжээгээр хасаж, бодитоор хассан дүнг буцаана."""
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "SELECT balance FROM users WHERE user_id = ?", (user_id,)
            )
            row = await cur.fetchone()
            taken = max(0, min(row["balance"], amount))
            await self.conn.execute(
                "UPDATE users SET balance = balance - ? WHERE user_id = ?",
                (taken, user_id),
            )
            await self._pool_add(taken)
            await self.conn.commit()
            return taken

    async def pay_to(self, from_id: int, to_id: int, amount: int) -> int:
        """from-ийн хэтэвчнээс to-ийн хэтэвч рүү хэдэн ₮ чадахаараа шилжүүлж, бодит дүнг буцаана."""
        async with self.lock:
            await self._ensure(from_id)
            await self._ensure(to_id)
            cur = await self.conn.execute(
                "SELECT balance FROM users WHERE user_id = ?", (from_id,)
            )
            row = await cur.fetchone()
            taken = max(0, min(row["balance"], amount))
            await self.conn.execute(
                "UPDATE users SET balance = balance - ? WHERE user_id = ?",
                (taken, from_id),
            )
            await self.conn.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                (taken, to_id),
            )
            await self.conn.commit()
            return taken

    async def transfer(self, from_id: int, to_id: int, amount: int, fee: int = 0) -> bool:
        """Илгээгчийн хэтэвчнээс amount + fee хасаж, хүлээн авагчид amount өгнө."""
        async with self.lock:
            await self._ensure(from_id)
            await self._ensure(to_id)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ? "
                "WHERE user_id = ? AND balance >= ?",
                (amount + fee, from_id, amount + fee),
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            await self.conn.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                (amount, to_id),
            )
            await self.conn.commit()
            return True

    async def transfer_limited(self, from_id: int, to_id: int, amount: int, fee: int,
                               limit: int, window: float, bypass: bool = False):
        """Шилжүүлэг + 7 хоногийн хязгаар. Буцаах: ('ok'|'funds'|'sent'|'recv', үлдсэн хязгаар).
        Илгээгч нэг өдөрт нийт `limit`-ээс ихийг илгээж, хүлээн авагч нэг өдөрт нийт
        `limit`-ээс ихийг (олон данснаас нийлүүлж) авах боломжгүй. bypass=True (admin/staff) бол хязгааргүй."""
        now = time.time()
        async with self.lock:
            await self._ensure(from_id)
            await self._ensure(to_id)
            if not bypass:
                since = now - window
                cur = await self.conn.execute(
                    "SELECT COALESCE(SUM(amount), 0) AS s FROM transfers WHERE from_id = ? AND ts > ?", (from_id, since))
                sent = (await cur.fetchone())["s"]
                cur = await self.conn.execute(
                    "SELECT COALESCE(SUM(amount), 0) AS s FROM transfers WHERE to_id = ? AND ts > ?", (to_id, since))
                recv = (await cur.fetchone())["s"]
                if sent + amount > limit:
                    return "sent", max(0, limit - sent)
                if recv + amount > limit:
                    return "recv", max(0, limit - recv)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ? WHERE user_id = ? AND balance >= ?",
                (amount + fee, from_id, amount + fee))
            if cur.rowcount != 1:
                await self.conn.rollback()
                return "funds", 0
            await self.conn.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, to_id))
            await self.conn.execute(
                "INSERT INTO transfers (from_id, to_id, amount, ts) VALUES (?, ?, ?, ?)",
                (from_id, to_id, amount, now))
            await self.conn.commit()
            return "ok", 0

    # ---------- банк ----------
    async def deposit(self, user_id: int, amount: int, fee: int = 0) -> bool:
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ?, bank = bank + ? "
                "WHERE user_id = ? AND balance >= ?",
                (amount + fee, amount, user_id, amount + fee),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def withdraw(self, user_id: int, amount: int, fee: int = 0) -> bool:
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET bank = bank - ?, balance = balance + ? "
                "WHERE user_id = ? AND bank >= ?",
                (amount + fee, amount, user_id, amount + fee),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def bank_spend(self, user_id: int, amount: int) -> bool:
        """Казинод: банкнаас бооцоо хасна."""
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET bank = bank - ? WHERE user_id = ? AND bank >= ?",
                (amount, user_id, amount),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def bank_add(self, user_id: int, amount: int):
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute(
                "UPDATE users SET bank = bank + ? WHERE user_id = ?", (amount, user_id)
            )
            await self.conn.commit()

    async def bank_spend_two(self, a: int, b: int, amount: int) -> bool:
        """Хоёр тоглогчийн банкнаас зэрэг бооцоо хасна. Нэг нь хүрэхгүй бол юу ч хасахгүй."""
        async with self.lock:
            await self._ensure(a)
            await self._ensure(b)
            for uid in (a, b):
                cur = await self.conn.execute(
                    "UPDATE users SET bank = bank - ? WHERE user_id = ? AND bank >= ?",
                    (amount, uid, amount),
                )
                if cur.rowcount != 1:
                    await self.conn.rollback()
                    return False
            await self.conn.commit()
            return True

    # ---------- өдрийн шагнал ----------
    async def claim_daily(
        self, user_id: int, now: float, reward: int, streak: int, prev_last: float
    ) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance + ?, last_daily = ?, "
                "daily_streak = ? WHERE user_id = ? AND last_daily = ?",
                (reward, now, streak, user_id, prev_last),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    # ---------- ажил, дасгал ----------
    async def complete_work(
        self, user_id: int, pay: int, now: float, cooldown: float
    ) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance + ?, work_count = work_count + 1, "
                "last_work = ? WHERE user_id = ? AND ? - last_work >= ?",
                (pay, now, user_id, now, cooldown),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def complete_workout(
        self, user_id: int, now: float, cooldown: float, max_strength: int
    ) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE users SET strength = strength + 1, last_workout = ? "
                "WHERE user_id = ? AND strength < ? AND ? - last_workout >= ?",
                (now, user_id, max_strength, now, cooldown),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def add_strength(self, user_id: int, amount: int, max_strength: int):
        async with self.lock:
            await self.conn.execute(
                "UPDATE users SET strength = MIN(?, strength + ?) WHERE user_id = ?",
                (max_strength, amount, user_id),
            )
            await self.conn.commit()

    # ---------- хүлээлтийн хугацаа (хулгай, дээрэм, хакер) ----------
    async def start_cooldown(
        self, user_id: int, column: str, now: float, cooldown: float
    ) -> bool:
        """Хүлээх хугацаа дууссан бол эхлүүлж цагийг тэмдэглэнэ."""
        assert column in COOLDOWN_COLUMNS
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                f"UPDATE users SET {column} = ? WHERE user_id = ? AND ? - {column} >= ?",
                (now, user_id, now, cooldown),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def set_cooldown(self, user_id: int, column: str, ts: float):
        assert column in COOLDOWN_COLUMNS
        async with self.lock:
            await self.conn.execute(
                f"UPDATE users SET {column} = ? WHERE user_id = ?", (ts, user_id)
            )
            await self.conn.commit()

    # ---------- шорон, хамгаалалт ----------
    async def jail(self, user_id: int, until: float, bail: int):
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute(
                "UPDATE users SET jail_until = ?, jail_bail = ? WHERE user_id = ?",
                (until, bail, user_id),
            )
            await self.conn.commit()

    async def pay_bail(self, user_id: int, now: float) -> str:
        """'ok' | 'free' (шоронд байхгүй) | 'poor' (мөнгө хүрэхгүй)"""
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "SELECT balance, jail_until, jail_bail FROM users WHERE user_id = ?",
                (user_id,),
            )
            row = await cur.fetchone()
            if row["jail_until"] <= now:
                return "free"
            if row["balance"] < row["jail_bail"]:
                return "poor"
            await self.conn.execute(
                "UPDATE users SET balance = balance - ?, jail_until = 0, jail_bail = 0 "
                "WHERE user_id = ?",
                (row["jail_bail"], user_id),
            )
            await self._pool_add(row["jail_bail"])  # батлан даалтын мөнгө татварын санд орно
            await self.conn.commit()
            return "ok"

    async def set_protect(self, user_id: int, until: float):
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute(
                "UPDATE users SET protect_until = ? WHERE user_id = ?", (until, user_id)
            )
            await self.conn.commit()

    # ---------- дээрэм, хакер ----------
    async def steal_wallet(self, thief: int, victim: int, amount: int) -> bool:
        async with self.lock:
            await self._ensure(thief)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ? WHERE user_id = ? AND balance >= ?",
                (amount, victim, amount),
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            await self.conn.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, thief)
            )
            await self.conn.commit()
            return True

    async def steal_bank(self, thief: int, victim: int, amount: int) -> bool:
        async with self.lock:
            await self._ensure(thief)
            cur = await self.conn.execute(
                "UPDATE users SET bank = bank - ? WHERE user_id = ? AND bank >= ?",
                (amount, victim, amount),
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            await self.conn.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, thief)
            )
            await self.conn.commit()
            return True

    # ---------- цүнх ----------
    async def get_inventory(self, user_id: int):
        cur = await self.conn.execute(
            "SELECT item_key, qty FROM inventory WHERE user_id = ? AND qty > 0 "
            "ORDER BY item_key",
            (user_id,),
        )
        return await cur.fetchall()

    async def item_qty(self, user_id: int, item_key: str) -> int:
        cur = await self.conn.execute(
            "SELECT qty FROM inventory WHERE user_id = ? AND item_key = ?",
            (user_id, item_key),
        )
        row = await cur.fetchone()
        return row["qty"] if row else 0

    async def add_item(self, user_id: int, item_key: str, qty: int = 1):
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute(
                "INSERT INTO inventory (user_id, item_key, qty) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id, item_key) DO UPDATE SET qty = qty + excluded.qty",
                (user_id, item_key, qty),
            )
            await self.conn.commit()

    async def remove_item(self, user_id: int, item_key: str, qty: int = 1) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE inventory SET qty = qty - ? "
                "WHERE user_id = ? AND item_key = ? AND qty >= ?",
                (qty, user_id, item_key, qty),
            )
            ok = cur.rowcount == 1
            if ok:
                await self.conn.execute(
                    "DELETE FROM inventory WHERE user_id = ? AND item_key = ? AND qty <= 0",
                    (user_id, item_key),
                )
            await self.conn.commit()
            return ok

    # ---------- худалдан авалтын түүх ----------
    async def log_purchase(self, user_id: int, item_key: str, price: int, qty: int = 1, source: str = "shop"):
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO purchases (user_id, item_key, price, qty, source, ts) VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, item_key, price, qty, source, time.time()),
            )
            await self.conn.commit()

    async def recent_purchases(self, user_id: int, limit: int = 15):
        cur = await self.conn.execute(
            "SELECT item_key, price, qty, source, ts FROM purchases WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        )
        return [dict(r) for r in await cur.fetchall()]

    async def last_price_paid(self, user_id: int, item_key: str):
        cur = await self.conn.execute(
            "SELECT price FROM purchases WHERE user_id = ? AND item_key = ? ORDER BY id DESC LIMIT 1",
            (user_id, item_key),
        )
        r = await cur.fetchone()
        return r["price"] if r else None

    # ---------- дуудлага худалдаа ----------
    async def create_auction(self, seller_id: int, item_key: str, start_price: int, ends_at: float, channel_id: int):
        """Барааг цүнхнээс авч дуудлагад тавина. -> auction_id | None"""
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE inventory SET qty = qty - 1 WHERE user_id = ? AND item_key = ? AND qty >= 1",
                (seller_id, item_key),
            )
            if cur.rowcount != 1:
                return None
            await self.conn.execute("DELETE FROM inventory WHERE user_id = ? AND item_key = ? AND qty <= 0", (seller_id, item_key))
            cur = await self.conn.execute(
                "INSERT INTO auctions (seller_id, item_key, start_price, ends_at, channel_id, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (seller_id, item_key, start_price, ends_at, channel_id, time.time()),
            )
            await self.conn.commit()
            return cur.lastrowid

    async def get_auction(self, auction_id: int):
        cur = await self.conn.execute("SELECT * FROM auctions WHERE id = ?", (auction_id,))
        r = await cur.fetchone()
        return dict(r) if r else None

    async def open_auctions(self, limit: int = 25):
        cur = await self.conn.execute("SELECT * FROM auctions WHERE status = 'open' ORDER BY ends_at LIMIT ?", (limit,))
        return [dict(r) for r in await cur.fetchall()]

    async def auction_history(self, item_key: str | None = None, limit: int = 15):
        q = "SELECT * FROM auctions WHERE status = 'sold'"
        args: list = []
        if item_key:
            q += " AND item_key = ?"
            args.append(item_key)
        q += " ORDER BY id DESC LIMIT ?"
        args.append(limit)
        cur = await self.conn.execute(q, args)
        return [dict(r) for r in await cur.fetchall()]

    async def place_bid(self, auction_id: int, bidder_id: int, amount: int, min_step: float = 0.05):
        """-> (ok, message, prev_bidder_id). Мөнгийг шууд барьцаална, давагдсан хүнд буцаана."""
        async with self.lock:
            await self._ensure(bidder_id)
            cur = await self.conn.execute("SELECT * FROM auctions WHERE id = ?", (auction_id,))
            a = await cur.fetchone()
            if a is None or a["status"] != "open" or a["ends_at"] <= time.time():
                return False, "Энэ дуудлага дууссан эсвэл байхгүй.", None
            if a["seller_id"] == bidder_id:
                return False, "Өөрийн дуудлагад үнэ санал болгох боломжгүй.", None
            if a["bidder_id"] == bidder_id:
                return False, "Та аль хэдийн хамгийн өндөр үнэ санал болгосон байна.", None
            need = a["start_price"] if a["bidder_id"] is None else max(a["bid"] + 1, int(a["bid"] * (1 + min_step)))
            if amount < need:
                return False, f"Хамгийн багадаа {need:,}₮ байх ёстой.", None
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ? WHERE user_id = ? AND balance >= ?", (amount, bidder_id, amount)
            )
            if cur.rowcount != 1:
                return False, "Хэтэвчинд мөнгө хүрэлцэхгүй байна.", None
            prev = a["bidder_id"]
            if prev is not None:
                await self.conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (a["bid"], prev))
            ends = a["ends_at"]
            if ends - time.time() < 60:  # сүүлийн минутад бооцоо тавивал +60 сек
                ends = time.time() + 60
            await self.conn.execute(
                "UPDATE auctions SET bid = ?, bidder_id = ?, ends_at = ? WHERE id = ?", (amount, bidder_id, ends, auction_id)
            )
            await self.conn.commit()
            return True, "ok", prev

    async def transfer_room(self, from_id: int, to_id: int, amount: int, limit: int, window: float, skip_auction: int = 0):
        """Мөнгө/үнэ цэн шилжүүлэх 7 хоногийн хязгаар. ('ok'|'sent'|'recv', үлдсэн). Нээлттэй дуудлагын тэргүүлж буй саналыг тооцно."""
        since = time.time() - window
        cur = await self.conn.execute("SELECT COALESCE(SUM(amount), 0) AS s FROM transfers WHERE from_id = ? AND ts > ?", (from_id, since))
        sent = (await cur.fetchone())["s"]
        cur = await self.conn.execute("SELECT COALESCE(SUM(amount), 0) AS s FROM transfers WHERE to_id = ? AND ts > ?", (to_id, since))
        recv = (await cur.fetchone())["s"]
        cur = await self.conn.execute(
            "SELECT COALESCE(SUM(bid), 0) AS s FROM auctions WHERE status = 'open' AND bidder_id = ? AND id != ?", (from_id, skip_auction))
        sent += (await cur.fetchone())["s"]
        cur = await self.conn.execute(
            "SELECT COALESCE(SUM(bid), 0) AS s FROM auctions WHERE status = 'open' AND seller_id = ? AND bidder_id IS NOT NULL AND id != ?",
            (to_id, skip_auction))
        recv += (await cur.fetchone())["s"]
        if sent + amount > limit:
            return "sent", max(0, limit - sent)
        if recv + amount > limit:
            return "recv", max(0, limit - recv)
        return "ok", 0

    async def finish_due_auctions(self, tax_rate: float):
        """Хугацаа дууссан дуудлагуудыг шийднэ. -> [(auction, tax)]"""
        out = []
        async with self.lock:
            cur = await self.conn.execute("SELECT * FROM auctions WHERE status = 'open' AND ends_at <= ?", (time.time(),))
            due = [dict(r) for r in await cur.fetchall()]
            for a in due:
                if a["bidder_id"] is None:
                    await self.conn.execute(
                        "INSERT INTO inventory (user_id, item_key, qty) VALUES (?, ?, 1) "
                        "ON CONFLICT(user_id, item_key) DO UPDATE SET qty = qty + 1", (a["seller_id"], a["item_key"]))
                    await self.conn.execute("UPDATE auctions SET status = 'unsold' WHERE id = ?", (a["id"],))
                    a["status"] = "unsold"
                    out.append((a, 0))
                    continue
                tax = int(a["bid"] * tax_rate)
                await self.conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (a["bid"] - tax, a["seller_id"]))
                await self.conn.execute(
                    "INSERT INTO inventory (user_id, item_key, qty) VALUES (?, ?, 1) "
                    "ON CONFLICT(user_id, item_key) DO UPDATE SET qty = qty + 1", (a["bidder_id"], a["item_key"]))
                if tax:
                    await self.conn.execute(
                        "INSERT INTO settings (key, value) VALUES ('pool', ?) ON CONFLICT(key) DO UPDATE SET value = value + ?", (tax, tax))
                await self.conn.execute(
                    "INSERT INTO purchases (user_id, item_key, price, qty, source, ts) VALUES (?, ?, ?, 1, 'auction', ?)",
                    (a["bidder_id"], a["item_key"], a["bid"], time.time()))
                await self.conn.execute("UPDATE auctions SET status = 'sold', final_price = ? WHERE id = ?", (a["bid"], a["id"]))
                await self.conn.execute(      # худалдан авагч → худалдагч: 7 хоногийн шилжүүлгийн хязгаарт тооцогдоно
                    "INSERT INTO transfers (from_id, to_id, amount, ts) VALUES (?, ?, ?, ?)",
                    (a["bidder_id"], a["seller_id"], a["bid"], time.time()))
                a["status"] = "sold"
                a["final_price"] = a["bid"]
                out.append((a, tax))
            await self.conn.commit()
        return out

    # ---------- үс ----------
    async def set_hair(self, user_id: int, style: str, color: str, price: int) -> bool:
        """Үсчинд төлбөр төлж үсээ солино."""
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ?, hair_style = ?, hair_color = ? "
                "WHERE user_id = ? AND balance >= ?",
                (price, style, color, user_id, price),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def set_look(self, user_id: int, style: str, color, makeup: str, price: int) -> bool:
        """Үс + makeup-ийг нэг дор хадгална (үнийг нийлүүлж төлнө)."""
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ?, hair_style = ?, hair_color = ?, makeup = ? "
                "WHERE user_id = ? AND balance >= ?",
                (price, style, color, makeup or None, user_id, price),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    # ---------- түүх (history) ----------
    async def get_history(self, user_id: int):
        cur = await self.conn.execute("SELECT * FROM user_history WHERE user_id = ?", (user_id,))
        return await cur.fetchone()

    async def set_story(self, user_id: int, story: str):
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO user_history (user_id, story, updated_at) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET story = excluded.story, updated_at = excluded.updated_at",
                (user_id, story, time.time()),
            )
            await self.conn.commit()

    async def set_story_image(self, user_id: int, image: bytes | None):
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO user_history (user_id, story, image, updated_at) VALUES (?, '', ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET image = excluded.image, updated_at = excluded.updated_at",
                (user_id, image, time.time()),
            )
            await self.conn.commit()

    async def history_users(self):
        """Бүртгэлтэй бүх хүн; түүхтэй нь түрүүлж. -> [(user_id, has_story)]"""
        cur = await self.conn.execute(
            "SELECT u.user_id AS user_id, "
            "(COALESCE(h.story, '') != '' OR h.image IS NOT NULL) AS has "
            "FROM users u LEFT JOIN user_history h ON h.user_id = u.user_id "
            "WHERE u.registered = 1 ORDER BY has DESC, COALESCE(h.updated_at, 0) DESC, u.user_id"
        )
        return [(r["user_id"], bool(r["has"])) for r in await cur.fetchall()]

    # ---------- Dately ----------
    async def add_match(self, a: int, b: int) -> bool:
        lo, hi = sorted((a, b))
        async with self.lock:
            cur = await self.conn.execute(
                "INSERT OR IGNORE INTO dately (a_id, b_id, ts) VALUES (?, ?, ?)", (lo, hi, time.time())
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def is_match(self, a: int, b: int) -> bool:
        lo, hi = sorted((a, b))
        cur = await self.conn.execute("SELECT 1 FROM dately WHERE a_id = ? AND b_id = ?", (lo, hi))
        return await cur.fetchone() is not None

    async def matches(self, user_id: int):
        cur = await self.conn.execute(
            "SELECT CASE WHEN a_id = ? THEN b_id ELSE a_id END AS other, ts FROM dately "
            "WHERE a_id = ? OR b_id = ? ORDER BY ts DESC",
            (user_id, user_id, user_id),
        )
        return await cur.fetchall()

    async def unmatch(self, a: int, b: int):
        lo, hi = sorted((a, b))
        async with self.lock:
            await self.conn.execute("DELETE FROM dately WHERE a_id = ? AND b_id = ?", (lo, hi))
            await self.conn.commit()

    # ---------- дэлгүүрийн нөөц ----------
    async def reset_shop_stock(self, item_key: str | None = None) -> int:
        """Админ: өнөөдрийн нөөцийг шинэчилнэ (бүгдийг эсвэл нэг барааг)."""
        async with self.lock:
            if item_key:
                cur = await self.conn.execute("DELETE FROM shop_stock WHERE item_key = ?", (item_key,))
            else:
                cur = await self.conn.execute("DELETE FROM shop_stock")
            await self.conn.commit()
            return cur.rowcount

    async def shop_sold(self, day: int) -> dict[str, int]:
        cur = await self.conn.execute(
            "SELECT item_key, sold FROM shop_stock WHERE day = ?", (day,)
        )
        return {r["item_key"]: r["sold"] for r in await cur.fetchall()}

    async def buy_stock(self, item_key: str, day: int, qty: int, max_stock: int) -> bool:
        """Нөөц хүрэлцэж байвал өнөөдрийн зарагдсан тоог нэмнэ."""
        async with self.lock:
            cur = await self.conn.execute(
                "SELECT day, sold FROM shop_stock WHERE item_key = ?", (item_key,)
            )
            row = await cur.fetchone()
            sold = row["sold"] if row and row["day"] == day else 0
            if sold + qty > max_stock:
                return False
            await self.conn.execute(
                "INSERT INTO shop_stock (item_key, day, sold) VALUES (?, ?, ?) "
                "ON CONFLICT(item_key) DO UPDATE SET day = excluded.day, sold = excluded.sold",
                (item_key, day, sold + qty),
            )
            await self.conn.commit()
            return True

    async def release_stock(self, item_key: str, day: int, qty: int):
        async with self.lock:
            await self.conn.execute(
                "UPDATE shop_stock SET sold = MAX(0, sold - ?) WHERE item_key = ? AND day = ?",
                (qty, item_key, day),
            )
            await self.conn.commit()

    # ---------- амьтан ----------
    async def buy_hack_level(self, user_id: int, new_level: int, cost: int) -> bool:
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ?, hack_level = ? "
                "WHERE user_id = ? AND balance >= ? AND hack_level = ?",
                (cost, new_level, user_id, cost, new_level - 1),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def use_battery(self, user_id: int, amount: int) -> bool:
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET phone_battery = phone_battery - ? WHERE user_id = ? AND phone_battery >= ?",
                (amount, user_id, amount),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def set_battery(self, user_id: int, value: int):
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute(
                "UPDATE users SET phone_battery = ? WHERE user_id = ?", (max(0, min(100, value)), user_id)
            )
            await self.conn.commit()

    async def set_pet(self, user_id: int, pet_key: str | None, xp: int | None = None):
        """Амьтан тохируулна. xp өгвөл туршлагыг шинэчилнэ (шинэ амьтан авахад 0)."""
        async with self.lock:
            await self._ensure(user_id)
            if xp is None:
                await self.conn.execute("UPDATE users SET pet = ? WHERE user_id = ?", (pet_key, user_id))
            else:
                await self.conn.execute("UPDATE users SET pet = ?, pet_xp = ? WHERE user_id = ?", (pet_key, xp, user_id))
            await self.conn.commit()

    async def add_pet_xp(self, user_id: int, xp: int) -> int:
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute("UPDATE users SET pet_xp = pet_xp + ? WHERE user_id = ?", (xp, user_id))
            cur = await self.conn.execute("SELECT pet_xp FROM users WHERE user_id = ?", (user_id,))
            row = await cur.fetchone()
            await self.conn.commit()
            return row["pet_xp"]

    async def arena_claim(self, user_id: int, now: float, cooldown: float, day: int, daily_cap: int) -> str:
        """Талбайд орох эрх: 'ok' | 'cooldown' | 'cap'. Нэг дор шалгаж тэмдэглэнэ."""
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute("SELECT pet_arena, arena_day, arena_n FROM users WHERE user_id = ?", (user_id,))
            r = await cur.fetchone()
            n = r["arena_n"] if r["arena_day"] == day else 0
            if now - r["pet_arena"] < cooldown:
                return "cooldown"
            if n >= daily_cap:
                return "cap"
            await self.conn.execute("UPDATE users SET pet_arena = ?, arena_day = ?, arena_n = ? WHERE user_id = ?",
                                    (now, day, n + 1, user_id))
            await self.conn.commit()
            return "ok"

    async def transfer_used(self, user_id: int, window: float) -> tuple[int, int]:
        """Сүүлийн window секундэд илгээсэн, хүлээн авсан нийт дүн."""
        import time as _t
        since = _t.time() - window
        cur = await self.conn.execute("SELECT COALESCE(SUM(amount),0) s FROM transfers WHERE from_id = ? AND ts >= ?", (user_id, since))
        sent = (await cur.fetchone())["s"]
        cur = await self.conn.execute("SELECT COALESCE(SUM(amount),0) s FROM transfers WHERE to_id = ? AND ts >= ?", (user_id, since))
        return sent, (await cur.fetchone())["s"]

    async def settle_bet(self, loser: int, winner: int, bet: int, fee: int) -> int:
        """Амьтны тулааны бооцоо: хожигдогчоос авч (bet), ялагчид bet-fee өгнө, fee татварын санд. Бодит дүнг буцаана."""
        async with self.lock:
            await self._ensure(loser)
            await self._ensure(winner)
            cur = await self.conn.execute("SELECT balance FROM users WHERE user_id = ?", (loser,))
            have = (await cur.fetchone())["balance"]
            take = max(0, min(have, bet))
            pay = max(0, take - fee) if take == bet else take
            f = take - pay
            await self.conn.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (take, loser))
            await self.conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (pay, winner))
            if pay:
                await self.conn.execute("INSERT INTO transfers (from_id, to_id, amount, ts) VALUES (?, ?, ?, ?)",
                                        (loser, winner, pay, time.time()))
            await self._pool_add(f)
            await self.conn.commit()
            return pay

    async def legacy_pet_users(self, valid: set) -> list:
        cur = await self.conn.execute("SELECT user_id, pet FROM users WHERE pet IS NOT NULL")
        return [(r["user_id"], r["pet"]) for r in await cur.fetchall() if r["pet"] not in valid]

    async def _migrate_single_pets(self):
        """Өмнөх хувилбарын нэг амьтныг (users.pet) шинэ цуглуулга руу нэг удаа шилжүүлнэ."""
        cur = await self.conn.execute(
            "SELECT user_id, pet, pet_xp FROM users WHERE pet IS NOT NULL "
            "AND NOT EXISTS (SELECT 1 FROM monsters m WHERE m.owner = users.user_id)")
        for r in await cur.fetchall():
            f = petdata.FORMS.get(r["pet"])
            line = f["line"] if f else petdata.REMOVED_FORMS.get(r["pet"])   # v13-ийн устсан дунд шатны key-үүд
            if line is None:
                continue
            old_level = min(50, int((max(0, r["pet_xp"]) / 40) ** 0.5) + 1)   # өмнөх түвшний томьёо
            await self.conn.execute(
                "INSERT INTO monsters (owner, line, xp, rnk, slot, caught) VALUES (?, ?, ?, ?, 1, ?)",
                (r["user_id"], line, petdata.xp_for(old_level), petdata.SHOP_RANK, time.time()))
        await self.conn.commit()
        cur = await self.conn.execute("SELECT DISTINCT owner FROM monsters")
        for r in await cur.fetchall():
            await self._sync_lead(r["owner"])
        await self.conn.commit()

    async def _backfill_dex(self):
        """Одоо байгаа амьтдыг амьтдын номд (mon_dex) нэг удаа бүртгэнэ (зарагдсан хуучин амьтан сэргэхгүй)."""
        cur = await self.conn.execute("SELECT owner, line, xp, caught FROM monsters")
        for r in await cur.fetchall():
            if r["line"] not in petdata.LINE_BY_ID:
                continue
            st = petdata.stage_of(petdata.level_of(r["xp"]), r["line"])
            await self.conn.execute(
                "INSERT INTO mon_dex (owner, line, max_stage, first_ts, times) VALUES (?, ?, ?, ?, 1) "
                "ON CONFLICT(owner, line) DO UPDATE SET max_stage = MAX(max_stage, excluded.max_stage), "
                "first_ts = MIN(CASE WHEN first_ts > 0 THEN first_ts ELSE excluded.first_ts END, excluded.first_ts)",
                (r["owner"], r["line"], st, r["caught"] or time.time()))
        await self.conn.commit()

    async def _dex_note(self, owner: int, line: str, stage: int, new: bool):
        """Номд бүртгэнэ. Lock авсан үед дуудна; commit хийхгүй."""
        await self.conn.execute(
            "INSERT INTO mon_dex (owner, line, max_stage, first_ts, times) VALUES (?, ?, ?, ?, 1) "
            "ON CONFLICT(owner, line) DO UPDATE SET max_stage = MAX(max_stage, excluded.max_stage), times = times + ?",
            (owner, line, stage, time.time(), 1 if new else 0))

    async def dex_rows(self, owner: int):
        cur = await self.conn.execute("SELECT line, max_stage, first_ts, times FROM mon_dex WHERE owner = ?", (owner,))
        return {r["line"]: r for r in await cur.fetchall()}

    async def dex_line_exists(self, line: str) -> bool:
        """Энэ язгуурын амьтан хэзээ нэгэн цагт хэн нэгэнд олдож байсан эсэх (galaxy ганц удаа унахад)."""
        cur = await self.conn.execute("SELECT 1 FROM mon_dex WHERE line = ? LIMIT 1", (line,))
        return await cur.fetchone() is not None

    async def dex_owner_counts(self):
        """язгуур -> хэдэн хүн цуглуулсан (нийт серверээр)."""
        cur = await self.conn.execute("SELECT line, COUNT(*) AS n FROM mon_dex GROUP BY line")
        return {r["line"]: r["n"] for r in await cur.fetchall()}

    async def mon_owned_counts(self, owner: int):
        """язгуур -> одоо хэдэн ширхэгтэй (багт болон агуулахад)."""
        cur = await self.conn.execute("SELECT line, COUNT(*) AS n FROM monsters WHERE owner = ? GROUP BY line", (owner,))
        return {r["line"]: r["n"] for r in await cur.fetchall()}

    async def _sync_lead(self, owner: int):
        """Багийн 1-р слотын амьтныг users.pet (чадварт нөлөөлөгч) болгон тохируулна. Lock авсан үед дуудна."""
        cur = await self.conn.execute("SELECT line, xp FROM monsters WHERE owner = ? AND slot = 1", (owner,))
        r = await cur.fetchone()
        if r is None:
            await self.conn.execute("UPDATE users SET pet = NULL, pet_xp = 0 WHERE user_id = ?", (owner,))
        else:
            key = petdata.form_of(r["line"], petdata.level_of(r["xp"]))
            await self.conn.execute("UPDATE users SET pet = ?, pet_xp = ? WHERE user_id = ?", (key, r["xp"], owner))

    async def mon_add(self, owner: int, line: str, xp: int, rnk: int, slot: int | None = None) -> int:
        """Шинэ амьтан нэмнэ. slot өгөхгүй бол багийн эхний чөлөөт слот, байхгүй бол агуулах (0)."""
        async with self.lock:
            await self._ensure(owner)
            if slot is None:
                cur = await self.conn.execute("SELECT slot FROM monsters WHERE owner = ? AND slot > 0", (owner,))
                used = {r["slot"] for r in await cur.fetchall()}
                slot = next((s for s in range(1, petdata.TEAM_SLOTS + 1) if s not in used), 0)
            cur = await self.conn.execute(
                "INSERT INTO monsters (owner, line, xp, rnk, slot, caught) VALUES (?, ?, ?, ?, ?, ?)",
                (owner, line, xp, rnk, slot, time.time()))
            mid = cur.lastrowid
            await self._dex_note(owner, line, petdata.stage_of(petdata.level_of(xp), line), True)
            await self._sync_lead(owner)
            await self.conn.commit()
            return mid

    async def mon_count(self, owner: int) -> int:
        cur = await self.conn.execute("SELECT COUNT(*) AS n FROM monsters WHERE owner = ?", (owner,))
        return (await cur.fetchone())["n"]

    async def mon_get(self, mid: int):
        cur = await self.conn.execute("SELECT * FROM monsters WHERE id = ?", (mid,))
        return await cur.fetchone()

    async def mon_list(self, owner: int):
        """Баг (слотоор) эхлээд, дараа нь агуулах (ID-аар)."""
        cur = await self.conn.execute(
            "SELECT * FROM monsters WHERE owner = ? ORDER BY CASE WHEN slot > 0 THEN 0 ELSE 1 END, slot, id", (owner,))
        return await cur.fetchall()

    async def mon_team(self, owner: int):
        cur = await self.conn.execute("SELECT * FROM monsters WHERE owner = ? AND slot > 0 ORDER BY slot", (owner,))
        return await cur.fetchall()

    async def mon_set_slot(self, owner: int, mid: int, slot: int) -> bool:
        """slot 0 = багаас гаргах, 1..4 = слотод тавих (эзэлсэн бол солилцоно)."""
        async with self.lock:
            cur = await self.conn.execute("SELECT * FROM monsters WHERE id = ? AND owner = ?", (mid, owner))
            m = await cur.fetchone()
            if m is None or slot < 0 or slot > petdata.TEAM_SLOTS:
                return False
            if slot > 0:
                cur = await self.conn.execute("SELECT id FROM monsters WHERE owner = ? AND slot = ?", (owner, slot))
                occ = await cur.fetchone()
                if occ is not None and occ["id"] != mid:
                    await self.conn.execute("UPDATE monsters SET slot = ? WHERE id = ?", (m["slot"], occ["id"]))
            await self.conn.execute("UPDATE monsters SET slot = ? WHERE id = ?", (slot, mid))
            await self._sync_lead(owner)
            await self.conn.commit()
            return True

    async def mon_add_xp(self, mid: int, gain: int) -> int | None:
        """Туршлага нэмнэ. Шинэ нийт XP-г буцаана (амьтан байхгүй бол None)."""
        cap = petdata.xp_for(petdata.MAX_LEVEL)
        async with self.lock:
            cur = await self.conn.execute("SELECT owner, line, xp, slot FROM monsters WHERE id = ?", (mid,))
            m = await cur.fetchone()
            if m is None:
                return None
            xp = min(cap, m["xp"] + max(0, gain))
            await self.conn.execute("UPDATE monsters SET xp = ? WHERE id = ?", (xp, mid))
            await self._dex_note(m["owner"], m["line"], petdata.stage_of(petdata.level_of(xp), m["line"]), False)
            if m["slot"] == 1:
                await self._sync_lead(m["owner"])
            await self.conn.commit()
            return xp

    async def mon_sell(self, owner: int, mid: int, expect_xp: int, value: int) -> bool:
        """Амьтныг зарна (XP өөрчлөгдөөгүй, эзэн нь таарсан тохиолдолд)."""
        async with self.lock:
            cur = await self.conn.execute("DELETE FROM monsters WHERE id = ? AND owner = ? AND xp = ?", (mid, owner, expect_xp))
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            await self.conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (value, owner))
            await self._sync_lead(owner)
            await self.conn.commit()
            return True

    async def log_transfer(self, frm: int, to: int, amount: int):
        """Хоёр хүний хооронд мөнгө дамжсаныг 7 хоногийн хязгаарт тооцохоор бүртгэнэ."""
        async with self.lock:
            await self.conn.execute("INSERT INTO transfers (from_id, to_id, amount, ts) VALUES (?, ?, ?, ?)",
                                    (frm, to, amount, time.time()))
            await self.conn.commit()

    # ---------- ховор амьтан (world spawn) ----------
    async def world_current(self, now: float):
        cur = await self.conn.execute(
            "SELECT * FROM world_spawn WHERE caught_by = 0 AND expires > ? ORDER BY id DESC LIMIT 1", (now,))
        return await cur.fetchone()

    async def world_get(self, wid: int):
        cur = await self.conn.execute("SELECT * FROM world_spawn WHERE id = ?", (wid,))
        return await cur.fetchone()

    async def world_last(self):
        cur = await self.conn.execute("SELECT * FROM world_spawn ORDER BY id DESC LIMIT 1")
        return await cur.fetchone()

    async def world_create(self, line: str, level: int, rnk: int, spawned: float, expires: float) -> int:
        async with self.lock:
            cur = await self.conn.execute(
                "INSERT INTO world_spawn (line, level, rnk, spawned, expires) VALUES (?, ?, ?, ?, ?)",
                (line, level, rnk, spawned, expires))
            await self.conn.commit()
            return cur.lastrowid

    async def world_try(self, wid: int):
        async with self.lock:
            await self.conn.execute("UPDATE world_spawn SET tries = tries + 1 WHERE id = ?", (wid,))
            await self.conn.commit()

    async def world_claim(self, wid: int, uid: int, now: float) -> bool:
        """Анхны барьсан хүн авна (нэг л хүн)."""
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE world_spawn SET caught_by = ? WHERE id = ? AND caught_by = 0 AND expires > ?", (uid, wid, now))
            await self.conn.commit()
            return cur.rowcount == 1

    async def world_msg_add(self, wid: int, channel_id: int, message_id: int):
        async with self.lock:
            await self.conn.execute("INSERT INTO world_msgs (spawn_id, channel_id, message_id) VALUES (?, ?, ?)",
                                    (wid, channel_id, message_id))
            await self.conn.commit()

    async def world_msgs(self, wid: int):
        cur = await self.conn.execute("SELECT channel_id, message_id FROM world_msgs WHERE spawn_id = ?", (wid,))
        return await cur.fetchall()

    async def pet_channels(self):
        """(guild_id, channel_id) жагсаалт: settings-ийн petch:<guild> түлхүүрүүд."""
        cur = await self.conn.execute("SELECT key, value FROM settings WHERE key LIKE 'petch:%' AND value > 0")
        return [(int(r["key"].split(":", 1)[1]), r["value"]) for r in await cur.fetchall()]

    # ---------- байшин ----------
    async def set_house(self, user_id: int, house_key: str | None):
        async with self.lock:
            await self.conn.execute(
                "UPDATE users SET house = ? WHERE user_id = ?", (house_key, user_id)
            )
            await self.conn.commit()

    async def buy_house(self, user_id: int, house_key: str, cost: int, fee: int = 0) -> bool:
        """Мөнгө хүрэлцэж байвал хасаад байшинг онооно. fee = хуучин байшин зарсны суутгал (санд орно)."""
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ?, house = ? "
                "WHERE user_id = ? AND balance >= ?",
                (cost, house_key, user_id, cost),
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            await self._pool_add(fee)
            await self.conn.commit()
            return True

    async def get_house_items(self, user_id: int, room: str | None = None):
        if room is None:
            cur = await self.conn.execute(
                "SELECT room, item_key, qty FROM house_items "
                "WHERE user_id = ? AND qty > 0 ORDER BY room, item_key",
                (user_id,),
            )
        else:
            cur = await self.conn.execute(
                "SELECT room, item_key, qty FROM house_items "
                "WHERE user_id = ? AND room = ? AND qty > 0 ORDER BY item_key",
                (user_id, room),
            )
        return await cur.fetchall()

    async def place_item(
        self, user_id: int, room: str, item_key: str, qty: int, slots: int
    ) -> str:
        """Цүнхнээс өрөөнд шилжүүлнэ. 'ok' | 'no_item' | 'full'"""
        async with self.lock:
            cur = await self.conn.execute(
                "SELECT qty FROM inventory WHERE user_id = ? AND item_key = ?",
                (user_id, item_key),
            )
            row = await cur.fetchone()
            if not row or row["qty"] < qty:
                return "no_item"
            cur = await self.conn.execute(
                "SELECT COALESCE(SUM(qty), 0) AS n FROM house_items "
                "WHERE user_id = ? AND room = ?",
                (user_id, room),
            )
            used = (await cur.fetchone())["n"]
            if used + qty > slots:
                return "full"
            await self.conn.execute(
                "UPDATE inventory SET qty = qty - ? WHERE user_id = ? AND item_key = ?",
                (qty, user_id, item_key),
            )
            await self.conn.execute(
                "DELETE FROM inventory WHERE user_id = ? AND item_key = ? AND qty <= 0",
                (user_id, item_key),
            )
            await self.conn.execute(
                "INSERT INTO house_items (user_id, room, item_key, qty) VALUES (?, ?, ?, ?) "
                "ON CONFLICT(user_id, room, item_key) DO UPDATE SET qty = qty + excluded.qty",
                (user_id, room, item_key, qty),
            )
            await self.conn.commit()
            return "ok"

    async def unplace_item(self, user_id: int, room: str, item_key: str, qty: int) -> bool:
        """Өрөөнөөс цүнх рүү буцаана."""
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE house_items SET qty = qty - ? "
                "WHERE user_id = ? AND room = ? AND item_key = ? AND qty >= ?",
                (qty, user_id, room, item_key, qty),
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            await self.conn.execute(
                "DELETE FROM house_items WHERE user_id = ? AND room = ? "
                "AND item_key = ? AND qty <= 0",
                (user_id, room, item_key),
            )
            await self.conn.execute(
                "INSERT INTO inventory (user_id, item_key, qty) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id, item_key) DO UPDATE SET qty = qty + excluded.qty",
                (user_id, item_key, qty),
            )
            await self.conn.commit()
            return True

    # ---------- сейф ----------
    async def buy_safe_level(self, user_id: int, new_level: int, cost: int) -> bool:
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ?, safe_level = ? "
                "WHERE user_id = ? AND balance >= ? AND safe_level = ?",
                (cost, new_level, user_id, cost, new_level - 1),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def safe_put_money(self, user_id: int, amount: int, cap: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ?, safe_money = safe_money + ? "
                "WHERE user_id = ? AND balance >= ? AND safe_money + ? <= ?",
                (amount, amount, user_id, amount, amount, cap),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def safe_take_money(self, user_id: int, amount: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance + ?, safe_money = safe_money - ? "
                "WHERE user_id = ? AND safe_money >= ?",
                (amount, amount, user_id, amount),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def get_safe_items(self, user_id: int):
        cur = await self.conn.execute(
            "SELECT item_key, qty FROM safe_items WHERE user_id = ? AND qty > 0 "
            "ORDER BY item_key",
            (user_id,),
        )
        return await cur.fetchall()

    async def safe_put_item(
        self, user_id: int, item_key: str, qty: int, slots: int
    ) -> str:
        """Цүнхнээс сейф рүү. 'ok' | 'no_item' | 'full'"""
        async with self.lock:
            cur = await self.conn.execute(
                "SELECT qty FROM inventory WHERE user_id = ? AND item_key = ?",
                (user_id, item_key),
            )
            row = await cur.fetchone()
            if not row or row["qty"] < qty:
                return "no_item"
            cur = await self.conn.execute(
                "SELECT COALESCE(SUM(qty), 0) AS n FROM safe_items WHERE user_id = ?",
                (user_id,),
            )
            if (await cur.fetchone())["n"] + qty > slots:
                return "full"
            await self.conn.execute(
                "UPDATE inventory SET qty = qty - ? WHERE user_id = ? AND item_key = ?",
                (qty, user_id, item_key),
            )
            await self.conn.execute(
                "DELETE FROM inventory WHERE user_id = ? AND item_key = ? AND qty <= 0",
                (user_id, item_key),
            )
            await self.conn.execute(
                "INSERT INTO safe_items (user_id, item_key, qty) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id, item_key) DO UPDATE SET qty = qty + excluded.qty",
                (user_id, item_key, qty),
            )
            await self.conn.commit()
            return "ok"

    async def safe_take_item(self, user_id: int, item_key: str, qty: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE safe_items SET qty = qty - ? "
                "WHERE user_id = ? AND item_key = ? AND qty >= ?",
                (qty, user_id, item_key, qty),
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            await self.conn.execute(
                "DELETE FROM safe_items WHERE user_id = ? AND item_key = ? AND qty <= 0",
                (user_id, item_key),
            )
            await self.conn.execute(
                "INSERT INTO inventory (user_id, item_key, qty) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id, item_key) DO UPDATE SET qty = qty + excluded.qty",
                (user_id, item_key, qty),
            )
            await self.conn.commit()
            return True

    # ---------- өлсөлт ----------
    async def set_last_fed(self, user_id: int, ts: float):
        async with self.lock:
            await self.conn.execute(
                "UPDATE users SET last_fed = ? WHERE user_id = ?", (ts, user_id)
            )
            await self.conn.commit()

    async def starving_users(self, now: float, hunger_seconds: float, death_seconds: float, gap: float):
        """Өлссөн (3-7 хоног хоолгүй), амьд, сүүлийн 'gap' секундэд торгуульд ороогүй хэрэглэгчид."""
        cur = await self.conn.execute(
            "SELECT user_id, last_channel, hunger_notified FROM users "
            "WHERE registered = 1 AND dead = 0 AND ? - last_fed >= ? AND ? - last_fed < ? "
            "AND ? - last_starve >= ?",
            (now, hunger_seconds, now, death_seconds, now, gap),
        )
        return await cur.fetchall()

    async def dying_users(self, now: float, death_seconds: float):
        cur = await self.conn.execute(
            "SELECT user_id, last_channel FROM users "
            "WHERE registered = 1 AND dead = 0 AND ? - last_fed >= ?",
            (now, death_seconds),
        )
        return await cur.fetchall()

    async def mark_notified(self, user_id: int, now: float):
        async with self.lock:
            await self.conn.execute(
                "UPDATE users SET hunger_notified = ? WHERE user_id = ?", (now, user_id)
            )
            await self.conn.commit()

    async def apply_starvation(self, user_id: int, now: float, rate: float) -> int:
        """Хэтэвчний rate хувийг хасаж, хассан дүнг буцаана."""
        async with self.lock:
            cur = await self.conn.execute(
                "SELECT balance FROM users WHERE user_id = ?", (user_id,)
            )
            row = await cur.fetchone()
            taken = int(row["balance"] * rate) if row else 0
            await self.conn.execute(
                "UPDATE users SET balance = balance - ?, last_starve = ? WHERE user_id = ?",
                (taken, now, user_id),
            )
            await self.conn.commit()
            return taken

    # ---------- бүртгэл, дүр ----------
    async def register(self, user_id: int, gender: str, age: int, country: str, skin: str):
        now = time.time()
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute(
                "UPDATE users SET registered = 1, gender = ?, age = ?, country = ?, skin = ?, "
                "last_fed = ?, last_starve = ? WHERE user_id = ?",
                (gender, age, country, skin, now, now, user_id),
            )
            await self.conn.commit()

    async def set_dead(self, user_id: int, dead: bool, now: float):
        async with self.lock:
            await self._ensure(user_id)
            if dead:
                await self.conn.execute("UPDATE users SET dead = 1 WHERE user_id = ?", (user_id,))
            else:
                await self.conn.execute(
                    "UPDATE users SET dead = 0, last_fed = ?, last_starve = ? WHERE user_id = ?",
                    (now, now, user_id),
                )
            await self.conn.commit()

    async def get_equipped(self, user_id: int) -> dict[str, str]:
        cur = await self.conn.execute(
            "SELECT slot, item_key FROM equipped WHERE user_id = ?", (user_id,)
        )
        return {r["slot"]: r["item_key"] for r in await cur.fetchall()}

    async def equip(self, user_id: int, slot: str, item_key: str):
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO equipped (user_id, slot, item_key) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id, slot) DO UPDATE SET item_key = excluded.item_key",
                (user_id, slot, item_key),
            )
            await self.conn.commit()

    async def unequip(self, user_id: int, slot: str) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "DELETE FROM equipped WHERE user_id = ? AND slot = ?", (user_id, slot)
            )
            await self.conn.commit()
            return cur.rowcount == 1

    # ---------- potion ----------
    async def set_potion(self, user_id: int, column: str, until: float):
        assert column in ("luck_until", "boost_until")
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute(
                f"UPDATE users SET {column} = ? WHERE user_id = ?", (until, user_id)
            )
            await self.conn.commit()

    # ---------- татвар / сан ----------
    async def get_setting(self, key: str) -> int:
        cur = await self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = await cur.fetchone()
        return row["value"] if row else 0

    async def add_setting(self, key: str, delta: int):
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = value + excluded.value",
                (key, delta),
            )
            await self.conn.commit()

    async def take_pool(self, amount: int) -> bool:
        """Татварын сангаас мөнгө хасна (хүрэлцэхгүй бол False)."""
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE settings SET value = value - ? WHERE key = 'pool' AND value >= ?",
                (amount, amount),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    # ---------- админ ----------
    async def is_admin(self, user_id: int) -> bool:
        cur = await self.conn.execute("SELECT 1 FROM admins WHERE user_id = ?", (user_id,))
        return await cur.fetchone() is not None

    async def add_admin(self, user_id: int):
        async with self.lock:
            await self.conn.execute("INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (user_id,))
            await self.conn.commit()

    async def remove_admin(self, user_id: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute("DELETE FROM admins WHERE user_id = ?", (user_id,))
            await self.conn.commit()
            return cur.rowcount == 1

    async def list_admins(self) -> list[int]:
        cur = await self.conn.execute("SELECT user_id FROM admins")
        return [r["user_id"] for r in await cur.fetchall()]

    # ---------- staff (шагнал тараах эрхтэй хүмүүс) ----------
    async def is_staff(self, user_id: int) -> bool:
        cur = await self.conn.execute("SELECT 1 FROM staff WHERE user_id = ?", (user_id,))
        return await cur.fetchone() is not None

    async def add_staff(self, user_id: int, by: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "INSERT OR IGNORE INTO staff (user_id, added_by, added_at) VALUES (?, ?, ?)",
                (user_id, by, time.time()),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def remove_staff(self, user_id: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute("DELETE FROM staff WHERE user_id = ?", (user_id,))
            await self.conn.commit()
            return cur.rowcount == 1

    async def list_staff(self) -> list[int]:
        cur = await self.conn.execute("SELECT user_id FROM staff ORDER BY added_at")
        return [r["user_id"] for r in await cur.fetchall()]

    # ---------- санал хүсэлт ----------
    async def set_setting(self, key: str, value: int):
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (key, value))
            await self.conn.commit()

    async def add_suggestion(self, user_id: int, guild_id: int, text: str) -> int:
        async with self.lock:
            cur = await self.conn.execute(
                "INSERT INTO suggestions (user_id, guild_id, text, created_at) VALUES (?, ?, ?, ?)",
                (user_id, guild_id, text[:800], time.time()))
            await self.conn.commit()
            return cur.lastrowid

    async def open_suggestions_count(self, user_id: int) -> int:
        cur = await self.conn.execute(
            "SELECT COUNT(*) AS c FROM suggestions WHERE user_id = ? AND status = 'open'", (user_id,))
        return (await cur.fetchone())["c"]

    async def get_suggestion(self, sid: int):
        cur = await self.conn.execute("SELECT * FROM suggestions WHERE id = ?", (sid,))
        return await cur.fetchone()

    async def list_suggestions(self, only_open: bool = True, limit: int = 10):
        q = "SELECT * FROM suggestions " + ("WHERE status = 'open' " if only_open else "") + "ORDER BY id DESC LIMIT ?"
        cur = await self.conn.execute(q, (limit,))
        return await cur.fetchall()

    async def close_suggestion(self, sid: int, by: int, reply: str = "") -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE suggestions SET status = 'done', reply = ?, handled_by = ? WHERE id = ?",
                (reply[:800], by, sid))
            await self.conn.commit()
            return cur.rowcount == 1

    async def log_staff(self, user_id: int, action: str, amount: int, note: str = ""):
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO staff_log (user_id, action, amount, note, at) VALUES (?, ?, ?, ?, ?)",
                (user_id, action, amount, note[:200], time.time()),
            )
            await self.conn.commit()

    async def staff_log_recent(self, limit: int = 10):
        cur = await self.conn.execute("SELECT * FROM staff_log ORDER BY id DESC LIMIT ?", (limit,))
        return await cur.fetchall()

    async def pool_payout(self, shares: dict, by: int, action: str, note: str) -> bool:
        """Татварын сангаас хэд хэдэн хүнд нэг дор мөнгө тараана (бүгд эсвэл юу ч биш)."""
        total = sum(shares.values())
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE settings SET value = value - ? WHERE key = 'pool' AND value >= ?", (total, total)
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            for uid, amt in shares.items():
                await self.conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amt, uid))
            await self.conn.execute(
                "INSERT INTO staff_log (user_id, action, amount, note, at) VALUES (?, ?, ?, ?, ?)",
                (by, action, total, note[:200], time.time()),
            )
            await self.conn.commit()
            return True

    async def donate_pool(self, user_id: int, amount: int) -> bool:
        """Хэтэвчнээс татварын санд хандивлана."""
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE users SET balance = balance - ? WHERE user_id = ? AND balance >= ?", (amount, user_id, amount)
            )
            if cur.rowcount != 1:
                await self.conn.rollback()
                return False
            await self.conn.execute(
                "INSERT INTO settings (key, value) VALUES ('pool', ?) ON CONFLICT(key) DO UPDATE SET value = value + ?",
                (amount, amount),
            )
            await self.conn.execute(
                "INSERT INTO staff_log (user_id, action, amount, note, at) VALUES (?, 'donate', ?, '', ?)",
                (user_id, amount, time.time()),
            )
            await self.conn.commit()
            return True

    async def confiscate(self, user_id: int, amount: int) -> int:
        """Хэтэвчнээс, дутвал банкнаас мөнгө хураана. Хураасан дүнг буцаана (сан руу орно)."""
        async with self.lock:
            await self._ensure(user_id)
            cur = await self.conn.execute(
                "SELECT balance, bank FROM users WHERE user_id = ?", (user_id,)
            )
            row = await cur.fetchone()
            from_wallet = min(row["balance"], amount)
            from_bank = min(row["bank"], amount - from_wallet)
            total = from_wallet + from_bank
            await self.conn.execute(
                "UPDATE users SET balance = balance - ?, bank = bank - ? WHERE user_id = ?",
                (from_wallet, from_bank, user_id),
            )
            if total:
                await self.conn.execute(
                    "INSERT INTO settings (key, value) VALUES ('pool', ?) "
                    "ON CONFLICT(key) DO UPDATE SET value = value + excluded.value",
                    (total,),
                )
            await self.conn.commit()
            return total

    async def set_jail_raw(self, user_id: int, until: float, bail: int = 0):
        await self.jail(user_id, until, bail)

    async def reset_user(self, user_id: int):
        async with self.lock:
            for table in ("inventory", "house_items", "safe_items", "equipped"):
                await self.conn.execute(f"DELETE FROM {table} WHERE user_id = ?", (user_id,))
            await self.conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            await self.conn.commit()

    # ---------- романс ----------
    async def marry(self, a: int, b: int) -> bool:
        async with self.lock:
            await self._ensure(a)
            await self._ensure(b)
            cur = await self.conn.execute(
                "SELECT COUNT(*) AS c FROM users WHERE user_id IN (?, ?) AND spouse = 0", (a, b)
            )
            if (await cur.fetchone())["c"] != 2:
                return False
            await self.conn.execute("UPDATE users SET spouse = ?, love = 0 WHERE user_id = ?", (b, a))
            await self.conn.execute("UPDATE users SET spouse = ?, love = 0 WHERE user_id = ?", (a, b))
            await self.conn.commit()
            return True

    async def divorce(self, user_id: int) -> int:
        """Салсан хүний ID-г буцаана (0 бол гэрлээгүй)."""
        async with self.lock:
            cur = await self.conn.execute("SELECT spouse FROM users WHERE user_id = ?", (user_id,))
            row = await cur.fetchone()
            other = row["spouse"] if row else 0
            if other:
                await self.conn.execute(
                    "UPDATE users SET spouse = 0, love = 0 WHERE user_id IN (?, ?)", (user_id, other)
                )
                await self.conn.commit()
            return other

    async def add_love(self, a: int, b: int, amount: int):
        async with self.lock:
            await self.conn.execute(
                "UPDATE users SET love = love + ? WHERE user_id IN (?, ?)", (amount, a, b)
            )
            await self.conn.commit()

    # ---------- giveaway ----------
    async def create_giveaway(self, guild_id, channel_id, host_id, prize, winners, ends_at) -> int:
        async with self.lock:
            cur = await self.conn.execute(
                "INSERT INTO giveaways (guild_id, channel_id, host_id, prize, winners, ends_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (guild_id, channel_id, host_id, prize, winners, ends_at),
            )
            await self.conn.commit()
            return cur.lastrowid

    async def set_giveaway_message(self, gid: int, message_id: int):
        async with self.lock:
            await self.conn.execute("UPDATE giveaways SET message_id = ? WHERE id = ?", (message_id, gid))
            await self.conn.commit()

    async def get_giveaway(self, gid: int):
        cur = await self.conn.execute("SELECT * FROM giveaways WHERE id = ?", (gid,))
        return await cur.fetchone()

    async def active_giveaways(self):
        cur = await self.conn.execute("SELECT * FROM giveaways WHERE status = 'active'")
        return await cur.fetchall()

    async def enter_giveaway(self, gid: int, user_id: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "INSERT OR IGNORE INTO giveaway_entries (giveaway_id, user_id) VALUES (?, ?)",
                (gid, user_id),
            )
            await self.conn.commit()
            return cur.rowcount == 1

    async def giveaway_entries(self, gid: int) -> list[int]:
        cur = await self.conn.execute(
            "SELECT user_id FROM giveaway_entries WHERE giveaway_id = ?", (gid,)
        )
        return [r["user_id"] for r in await cur.fetchall()]

    async def close_giveaway(self, gid: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute(
                "UPDATE giveaways SET status = 'ended' WHERE id = ? AND status = 'active'", (gid,)
            )
            await self.conn.commit()
            return cur.rowcount == 1

    # ---------- статистик ----------
    async def stats(self) -> dict:
        cur = await self.conn.execute(
            "SELECT COUNT(*) AS players, "
            "COALESCE(SUM(balance + bank + safe_money), 0) AS money, "
            "COALESCE(SUM(CASE WHEN dead = 1 THEN 1 ELSE 0 END), 0) AS dead, "
            "COALESCE(SUM(CASE WHEN spouse > 0 THEN 1 ELSE 0 END), 0) AS married, "
            "COALESCE(SUM(CASE WHEN jail_until > ? THEN 1 ELSE 0 END), 0) AS jailed "
            "FROM users WHERE registered = 1",
            (time.time(),),
        )
        row = await cur.fetchone()
        out = dict(row)
        out["married"] //= 2
        out["pool"] = await self.get_setting("pool")
        return out

    # ================= v17: хориг, warn, лог, casino тэнцвэр =================
    async def _prune_logs(self):
        """Хуучин командын лог (14 хоног), casino ledger (30 хоног)-ийг цэвэрлэнэ."""
        now = time.time()
        async with self.lock:
            await self.conn.execute("DELETE FROM cmd_log WHERE ts < ?", (now - 14 * 86400,))
            await self.conn.execute("DELETE FROM casino_log WHERE ts < ?", (now - 30 * 86400,))
            await self.conn.commit()

    # ---------- хориг ----------
    async def banned_ids(self) -> set:
        cur = await self.conn.execute("SELECT user_id FROM banned_users")
        return {r["user_id"] for r in await cur.fetchall()}

    async def ban_user(self, user_id: int, by_id: int, reason: str = "") -> bool:
        """Шинээр хориглосон бол True, аль хэдийн хоригтой бол False."""
        async with self.lock:
            cur = await self.conn.execute("SELECT 1 FROM banned_users WHERE user_id = ?", (user_id,))
            if await cur.fetchone():
                return False
            await self.conn.execute(
                "INSERT INTO banned_users (user_id, reason, by_id, ts) VALUES (?, ?, ?, ?)",
                (user_id, reason[:300], by_id, time.time()))
            await self.conn.commit()
            return True

    async def unban_user(self, user_id: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute("DELETE FROM banned_users WHERE user_id = ?", (user_id,))
            await self.conn.commit()
            return cur.rowcount == 1

    async def ban_list(self, limit: int = 30):
        cur = await self.conn.execute("SELECT * FROM banned_users ORDER BY ts DESC LIMIT ?", (limit,))
        return await cur.fetchall()

    async def banned_guild_ids(self) -> set:
        cur = await self.conn.execute("SELECT guild_id FROM banned_guilds")
        return {r["guild_id"] for r in await cur.fetchall()}

    async def ban_guild(self, guild_id: int, reason: str = ""):
        async with self.lock:
            await self.conn.execute(
                "INSERT OR REPLACE INTO banned_guilds (guild_id, reason, ts) VALUES (?, ?, ?)",
                (guild_id, reason[:300], time.time()))
            await self.conn.commit()

    async def unban_guild(self, guild_id: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute("DELETE FROM banned_guilds WHERE guild_id = ?", (guild_id,))
            await self.conn.commit()
            return cur.rowcount == 1

    # ---------- warn ----------
    async def add_warn(self, user_id: int, by_id: int, reason: str) -> int:
        async with self.lock:
            cur = await self.conn.execute(
                "INSERT INTO warns (user_id, by_id, reason, ts) VALUES (?, ?, ?, ?)",
                (user_id, by_id, reason[:300], time.time()))
            await self.conn.commit()
            return cur.lastrowid

    async def warns_of(self, user_id: int):
        cur = await self.conn.execute("SELECT * FROM warns WHERE user_id = ? ORDER BY ts DESC", (user_id,))
        return await cur.fetchall()

    async def delete_warn(self, warn_id: int) -> bool:
        async with self.lock:
            cur = await self.conn.execute("DELETE FROM warns WHERE id = ?", (warn_id,))
            await self.conn.commit()
            return cur.rowcount == 1

    # ---------- командын лог ----------
    async def log_command(self, user_id: int, guild_id: int, cmd: str):
        now = time.time()
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO cmd_usage (user_id, cmd, n, last_ts) VALUES (?, ?, 1, ?) "
                "ON CONFLICT(user_id, cmd) DO UPDATE SET n = n + 1, last_ts = excluded.last_ts",
                (user_id, cmd, now))
            await self.conn.execute(
                "INSERT INTO cmd_log (user_id, guild_id, cmd, ts) VALUES (?, ?, ?, ?)", (user_id, guild_id, cmd, now))
            await self.conn.commit()

    async def cmd_top(self, user_id: int, limit: int = 15):
        cur = await self.conn.execute(
            "SELECT cmd, n, last_ts FROM cmd_usage WHERE user_id = ? ORDER BY n DESC LIMIT ?", (user_id, limit))
        return await cur.fetchall()

    async def cmd_recent(self, user_id: int, limit: int = 25):
        cur = await self.conn.execute(
            "SELECT cmd, guild_id, ts FROM cmd_log WHERE user_id = ? ORDER BY ts DESC LIMIT ?", (user_id, limit))
        return await cur.fetchall()

    async def cmd_guilds(self, user_id: int):
        """Хэрэглэгч бот ашигласан серверүүд (14 хоног): [(guild_id, команд тоо, сүүлд)]"""
        cur = await self.conn.execute(
            "SELECT guild_id, COUNT(*) AS n, MAX(ts) AS last FROM cmd_log WHERE user_id = ? GROUP BY guild_id "
            "ORDER BY n DESC", (user_id,))
        return await cur.fetchall()

    async def cmd_span(self, user_id: int):
        cur = await self.conn.execute(
            "SELECT COUNT(*) AS n, MIN(ts) AS first, MAX(ts) AS last FROM cmd_log WHERE user_id = ?", (user_id,))
        return await cur.fetchone()

    async def guild_players(self, guild_id: int, days: int = 14):
        """Сүүлийн N хоногт тэр сервер дээр бот ашигласан хүмүүс: [(user_id, команд тоо)]"""
        since = time.time() - days * 86400
        cur = await self.conn.execute(
            "SELECT user_id, COUNT(*) AS n FROM cmd_log WHERE guild_id = ? AND ts > ? GROUP BY user_id ORDER BY n DESC",
            (guild_id, since))
        return await cur.fetchall()

    # ---------- шилжүүлгийн лог ----------
    async def record_transfer(self, from_id: int, to_id: int, amount: int):
        """Хоёр хүний тоглоомоор (PvP) нэг хүнээс нөгөөд шилжсэн мөнгийг 7 хоногийн хязгаарт тооцохоор бүртгэнэ."""
        if amount <= 0:
            return
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO transfers (from_id, to_id, amount, ts) VALUES (?, ?, ?, ?)", (from_id, to_id, amount, time.time()))
            await self.conn.commit()

    async def transfers_of(self, user_id: int, limit: int = 15):
        cur = await self.conn.execute(
            "SELECT from_id, to_id, amount, ts FROM transfers WHERE from_id = ? OR to_id = ? ORDER BY ts DESC LIMIT ?",
            (user_id, user_id, limit))
        return await cur.fetchall()

    async def transfers_recent(self, limit: int = 20):
        cur = await self.conn.execute(
            "SELECT from_id, to_id, amount, ts FROM transfers ORDER BY ts DESC LIMIT ?", (limit,))
        return await cur.fetchall()

    async def transfer_totals(self, user_id: int):
        """(илгээсэн нийт, хүлээн авсан нийт, нийт тоо)"""
        cur = await self.conn.execute(
            "SELECT COALESCE(SUM(CASE WHEN from_id = ? THEN amount END), 0) AS sent, "
            "COALESCE(SUM(CASE WHEN to_id = ? THEN amount END), 0) AS recv, COUNT(*) AS n "
            "FROM transfers WHERE from_id = ? OR to_id = ?", (user_id, user_id, user_id, user_id))
        r = await cur.fetchone()
        return r["sent"], r["recv"], r["n"]

    async def transfer_pairs(self, days: int = 7, limit: int = 10):
        """Сүүлийн N хоногт хамгийн их мөнгө шилжсэн хосууд (alt account илрүүлэх)."""
        since = time.time() - days * 86400
        cur = await self.conn.execute(
            "SELECT from_id, to_id, SUM(amount) AS total, COUNT(*) AS n FROM transfers WHERE ts > ? "
            "GROUP BY from_id, to_id ORDER BY total DESC LIMIT ?", (since, limit))
        return await cur.fetchall()

    # ---------- casino ledger ба тэнцвэр ----------
    async def casino_bet(self, user_id: int, amount: int) -> bool:
        """Банкнаас бооцоо хасч, ledger-д бичнэ. Мөнгө хүрэхгүй бол False."""
        if not await self.bank_spend(user_id, amount):
            return False
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO casino_log (user_id, kind, amount, ts) VALUES (?, 'bet', ?, ?)", (user_id, amount, time.time()))
            await self.conn.commit()
        return True

    async def casino_win(self, user_id: int, amount: int):
        """Хожлыг банкинд нэмж, ledger-д бичнэ (0 бол юу ч хийхгүй)."""
        if amount <= 0:
            return
        await self.bank_add(user_id, amount)
        async with self.lock:
            await self.conn.execute(
                "INSERT INTO casino_log (user_id, kind, amount, ts) VALUES (?, 'win', ?, ?)", (user_id, amount, time.time()))
            await self.conn.commit()

    async def casino_net(self, user_id: int, window: float) -> int:
        """Сүүлийн `window` секундийн цэвэр ашиг (хожил - бооцоо)."""
        cur = await self.conn.execute(
            "SELECT COALESCE(SUM(CASE WHEN kind = 'win' THEN amount ELSE -amount END), 0) AS net "
            "FROM casino_log WHERE user_id = ? AND ts > ?", (user_id, time.time() - window))
        return (await cur.fetchone())["net"]

    async def casino_stats(self, user_id: int) -> dict:
        cur = await self.conn.execute(
            "SELECT COALESCE(SUM(CASE WHEN kind = 'bet' THEN amount END), 0) AS bets, "
            "COALESCE(SUM(CASE WHEN kind = 'win' THEN amount END), 0) AS wins, "
            "COALESCE(SUM(CASE WHEN kind = 'bet' THEN 1 END), 0) AS games FROM casino_log WHERE user_id = ?", (user_id,))
        return dict(await cur.fetchone())

    async def get_casino_luck(self, user_id: int) -> int:
        cur = await self.conn.execute("SELECT casino_luck FROM users WHERE user_id = ?", (user_id,))
        r = await cur.fetchone()
        return r["casino_luck"] if r else 0

    async def set_casino_luck(self, user_id: int, luck: int):
        async with self.lock:
            await self._ensure(user_id)
            await self.conn.execute("UPDATE users SET casino_luck = ? WHERE user_id = ?", (luck, user_id))
            await self.conn.commit()

    async def casino_edge(self, user_id: int) -> float:
        """Casino тэнцвэр: >0 бол хожил багасна (ялсаар байгаа хүн), <0 бол хожил нэмэгдэнэ (админ luck)."""
        import balance
        n24 = await self.casino_net(user_id, 86400)
        n7 = await self.casino_net(user_id, 7 * 86400)
        return balance.edge_of(n24, n7, await self.get_casino_luck(user_id))

