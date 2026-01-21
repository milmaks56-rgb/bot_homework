import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.config import load_config
from app.database.connection import Database
from app.database.queries import UserQueries
from app.services.openai_service import OpenAIService
from app.services.payment_service import PaymentService

# Импортируем все хендлеры
from app.handlers import start, menu, task, payment, admin

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    config = load_config()

    # Инициализация бота
    bot = Bot(token=config.bot.token)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Инициализация базы данных
    db = Database(config)
    await db.connect()
    await db.init_tables()
    logger.info("Database connected and tables initialized")

    # Инициализация сервисов
    user_queries = UserQueries(db.pool)
    openai_service = OpenAIService(config.openai)
    payment_service = PaymentService(config.yookassa)

    # Dependency injection для хендлеров
    dp["user_queries"] = user_queries
    dp["openai_service"] = openai_service
    dp["payment_service"] = payment_service

    # Регистрация роутеров
    dp.include_router(start.router)
    dp.include_router(menu.router)
    dp.include_router(task.router)
    dp.include_router(payment.router)
    dp.include_router(admin.router)

    logger.info("All routers registered")

    try:
        logger.info("Bot starting...")
        await dp.start_polling(bot)
    finally:
        await db.disconnect()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
