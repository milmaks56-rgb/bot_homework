from typing import Optional
from datetime import datetime
import asyncpg

from app.database.models import User


class UserQueries:
    def __init__(self, pool: asyncpg.Pool):
        self.pool = pool

    async def get_user_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """Получить пользователя по telegram_id"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM users WHERE telegram_id = $1",
                telegram_id
            )

            if row:
                return User(
                    id=row["id"],
                    telegram_id=row["telegram_id"],
                    username=row["username"],
                    free_requests_left=row["free_requests_left"],
                    paid_requests_left=row["paid_requests_left"],
                    created_at=row["created_at"],
                )
            return None

    async def get_or_create_user(self, telegram_id: int, username: Optional[str] = None) -> User:
        """Получить пользователя или создать нового"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM users WHERE telegram_id = $1",
                telegram_id
            )

            if row:
                return User(
                    id=row["id"],
                    telegram_id=row["telegram_id"],
                    username=row["username"],
                    free_requests_left=row["free_requests_left"],
                    paid_requests_left=row["paid_requests_left"],
                    created_at=row["created_at"],
                )

            row = await conn.fetchrow(
                """
                INSERT INTO users (telegram_id, username)
                VALUES ($1, $2)
                RETURNING *
                """,
                telegram_id,
                username,
            )

            return User(
                id=row["id"],
                telegram_id=row["telegram_id"],
                username=row["username"],
                free_requests_left=row["free_requests_left"],
                paid_requests_left=row["paid_requests_left"],
                created_at=row["created_at"],
            )

    async def get_user_limits(self, telegram_id: int) -> tuple[int, int]:
        """Получить лимиты пользователя (free, paid)"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT free_requests_left, paid_requests_left FROM users WHERE telegram_id = $1",
                telegram_id
            )
            if row:
                return row["free_requests_left"], row["paid_requests_left"]
            return 0, 0

    async def deduct_request(self, telegram_id: int) -> bool:
        """Списать 1 запрос. Сначала бесплатные, потом платные."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT free_requests_left, paid_requests_left FROM users WHERE telegram_id = $1",
                telegram_id
            )

            if not row:
                return False

            free = row["free_requests_left"]
            paid = row["paid_requests_left"]

            if free > 0:
                await conn.execute(
                    "UPDATE users SET free_requests_left = free_requests_left - 1 WHERE telegram_id = $1",
                    telegram_id
                )
                return True
            elif paid > 0:
                await conn.execute(
                    "UPDATE users SET paid_requests_left = paid_requests_left - 1 WHERE telegram_id = $1",
                    telegram_id
                )
                return True

            return False

    async def add_paid_requests(self, telegram_id: int, count: int):
        """Добавить оплаченные запросы"""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE users SET paid_requests_left = paid_requests_left + $1 WHERE telegram_id = $2",
                count,
                telegram_id
            )

    async def has_requests(self, telegram_id: int) -> bool:
        """Проверить есть ли доступные запросы"""
        free, paid = await self.get_user_limits(telegram_id)
        return free > 0 or paid > 0
