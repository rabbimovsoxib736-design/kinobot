import aiosqlite
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)

DB_PATH = "data/movies.db"


class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._conn: Optional[aiosqlite.Connection] = None

    # =========================
    # CONNECTION MANAGEMENT
    # =========================
    async def connect(self):
        if not self._conn:
            self._conn = await aiosqlite.connect(self.db_path)
            self._conn.row_factory = aiosqlite.Row
            await self._conn.execute("PRAGMA journal_mode=WAL;")
            await self._conn.execute("PRAGMA foreign_keys=ON;")
            logger.info("Database connected")

    async def close(self):
        if self._conn:
            await self._conn.close()
            logger.info("Database closed")

    # =========================
    # INIT
    # =========================
    async def init(self):
        await self.connect()

        await self._conn.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE,
                file_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await self._conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await self._conn.commit()
        logger.info("Database initialized")

    # =========================
    # UTILS
    # =========================
    @staticmethod
    def _normalize_code(code: str) -> str:
        return code.strip().upper()

    # =========================
    # USER
    # =========================
    async def add_user(self, user_id: int) -> None:
        try:
            await self._conn.execute(
                "INSERT OR IGNORE INTO users (id) VALUES (?)",
                (user_id,)
            )
            await self._conn.commit()
        except Exception as e:
            logger.error(f"add_user error: {e}")
            raise

    async def get_users_count(self) -> int:
        cursor = await self._conn.execute("SELECT COUNT(*) as count FROM users")
        row = await cursor.fetchone()
        return row["count"] if row else 0

    # =========================
    # MOVIE
    # =========================
    async def add_movie(self, code: str, file_id: str) -> bool:
        code = self._normalize_code(code)

        try:
            await self._conn.execute(
                "INSERT INTO movies (code, file_id) VALUES (?, ?)",
                (code, file_id)
            )
            await self._conn.commit()
            logger.info(f"Movie added: {code}")
            return True

        except aiosqlite.IntegrityError:
            logger.warning(f"Duplicate code: {code}")
            return False

        except Exception as e:
            logger.error(f"add_movie error: {e}")
            raise

    async def get_movie(self, code: str) -> Optional[Dict[str, Any]]:
        code = self._normalize_code(code)

        cursor = await self._conn.execute(
            "SELECT id, code, file_id, created_at FROM movies WHERE code = ?",
            (code,)
        )
        row = await cursor.fetchone()

        return dict(row) if row else None

    async def delete_movie(self, code: str) -> bool:
        code = self._normalize_code(code)

        cursor = await self._conn.execute(
            "DELETE FROM movies WHERE code = ?",
            (code,)
        )
        await self._conn.commit()

        deleted = cursor.rowcount > 0

        if deleted:
            logger.info(f"Movie deleted: {code}")

        return deleted

    async def get_all_movies(self, limit: int = 50) -> List[Dict[str, Any]]:
        cursor = await self._conn.execute(
            """
            SELECT code, file_id, created_at
            FROM movies
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        )

        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

    async def movie_exists(self, code: str) -> bool:
        code = self._normalize_code(code)

        cursor = await self._conn.execute(
            "SELECT 1 FROM movies WHERE code = ?",
            (code,)
        )
        return await cursor.fetchone() is not None


# =========================
# GLOBAL INSTANCE
# =========================
db = Database()