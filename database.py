"""
Xabar Bot — Ma'lumotlar bazasi moduli (SQLite, asinxron).

Ikkita jadval saqlanadi:
  - users:    bot bilan bog'langan barcha mijozlar
  - messages: mijoz va admin o'rtasidagi xabarlar tarixi (xabar moslashuvi uchun)
"""
import aiosqlite
from datetime import datetime
from typing import Optional


class Database:
    """SQLite ma'lumotlar bazasi bilan ishlash uchun klass."""

    def __init__(self, db_name: str):
        self.db_name = db_name

    async def init(self) -> None:
        """Boshlang'ich jadval(lar)ni yaratish."""
        async with aiosqlite.connect(self.db_name) as db:
            # Mijozlar jadvali
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id     INTEGER PRIMARY KEY,
                    username    TEXT,
                    full_name   TEXT,
                    phone       TEXT,
                    is_blocked  INTEGER DEFAULT 0,
                    created_at  TEXT NOT NULL
                )
            """)

            # Xabarlar jadvali — admin replyni mijozga yetkazish uchun
            # admin_chat_message_id  -> admin chatida ko'rsatilgan xabar IDsi
            # user_id                -> kimga tegishli mijoz
            # user_message_id        -> mijozning original xabari IDsi
            await db.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id                 INTEGER NOT NULL,
                    user_message_id         INTEGER NOT NULL,
                    admin_chat_id           INTEGER NOT NULL,
                    admin_chat_message_id   INTEGER NOT NULL,
                    created_at              TEXT NOT NULL
                )
            """)

            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_msg_admin "
                "ON messages(admin_chat_id, admin_chat_message_id)"
            )

            await db.commit()

    # ---------------- USERS ----------------

    async def add_user(
        self,
        user_id: int,
        username: Optional[str],
        full_name: str,
    ) -> None:
        """Yangi mijozni qo'shish (agar mavjud bo'lsa, ma'lumotlarini yangilaydi)."""
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                """
                INSERT INTO users (user_id, username, full_name, created_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username  = excluded.username,
                    full_name = excluded.full_name
                """,
                (user_id, username, full_name, datetime.utcnow().isoformat()),
            )
            await db.commit()

    async def set_phone(self, user_id: int, phone: str) -> None:
        """Mijoz telefon raqamini saqlash."""
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                "UPDATE users SET phone = ? WHERE user_id = ?",
                (phone, user_id),
            )
            await db.commit()

    async def get_user(self, user_id: int) -> Optional[dict]:
        """Mijoz ma'lumotlarini olish."""
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM users WHERE user_id = ?", (user_id,)
            ) as cursor:
                row = await cursor.fetchone()
                return dict(row) if row else None

    async def block_user(self, user_id: int) -> None:
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                "UPDATE users SET is_blocked = 1 WHERE user_id = ?", (user_id,)
            )
            await db.commit()

    async def unblock_user(self, user_id: int) -> None:
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                "UPDATE users SET is_blocked = 0 WHERE user_id = ?", (user_id,)
            )
            await db.commit()

    async def is_blocked(self, user_id: int) -> bool:
        async with aiosqlite.connect(self.db_name) as db:
            async with db.execute(
                "SELECT is_blocked FROM users WHERE user_id = ?", (user_id,)
            ) as cursor:
                row = await cursor.fetchone()
                return bool(row and row[0])

    async def count_users(self) -> int:
        """Jami mijozlar soni."""
        async with aiosqlite.connect(self.db_name) as db:
            async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                row = await cursor.fetchone()
                return row[0] if row else 0

    async def all_user_ids(self) -> list[int]:
        """Bloklanmagan barcha mijozlar IDsi (e'lon yuborish uchun)."""
        async with aiosqlite.connect(self.db_name) as db:
            async with db.execute(
                "SELECT user_id FROM users WHERE is_blocked = 0"
            ) as cursor:
                rows = await cursor.fetchall()
                return [r[0] for r in rows]

    # ---------------- MESSAGES ----------------

    async def save_message_link(
        self,
        user_id: int,
        user_message_id: int,
        admin_chat_id: int,
        admin_chat_message_id: int,
    ) -> None:
        """
        Mijoz xabari va admin chatidagi nusxa o'rtasidagi bog'liqlikni saqlash.
        Admin reply qilganda, qaysi mijozga yuborishni shu jadvaldan topamiz.
        """
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                """
                INSERT INTO messages (
                    user_id, user_message_id,
                    admin_chat_id, admin_chat_message_id, created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    user_message_id,
                    admin_chat_id,
                    admin_chat_message_id,
                    datetime.utcnow().isoformat(),
                ),
            )
            await db.commit()

    async def find_user_by_admin_message(
        self, admin_chat_id: int, admin_chat_message_id: int
    ) -> Optional[tuple[int, int]]:
        """
        Admin chatidagi xabar IDsi bo'yicha mijozni topish.
        Qaytaradi: (user_id, user_message_id) yoki None.
        """
        async with aiosqlite.connect(self.db_name) as db:
            async with db.execute(
                """
                SELECT user_id, user_message_id FROM messages
                WHERE admin_chat_id = ? AND admin_chat_message_id = ?
                """,
                (admin_chat_id, admin_chat_message_id),
            ) as cursor:
                row = await cursor.fetchone()
                return (row[0], row[1]) if row else None
