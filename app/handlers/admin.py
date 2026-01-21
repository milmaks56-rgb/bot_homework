import logging
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

from app.keyboards.inline import get_admin_stats_keyboard

router = Router()
logger = logging.getLogger(__name__)


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    """Статистика бота (только для админа)"""
    # TODO: добавить проверку admin_id из конфига

    # Заглушка статистики (подключить БД позже)
    stats_text = """📊 Статистика бота

👥 Пользователей: 0
📝 Запросов сегодня: 0
📝 Запросов всего: 0
💰 Платежей сегодня: 0 (0 ₽)
💰 Платежей всего: 0 (0 ₽)

📈 За последние 7 дней:
- Новых пользователей: 0
- Запросов: 0
- Платежей: 0 (0 ₽)"""

    await message.answer(
        stats_text,
        reply_markup=get_admin_stats_keyboard()
    )


# TODO: Реализовать начисление бонусов и рассылку
# @router.callback_query(F.data == "admin:bonus")
# @router.callback_query(F.data == "admin:broadcast")
