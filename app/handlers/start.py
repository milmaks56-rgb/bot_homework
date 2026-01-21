from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from app.keyboards.reply import get_menu_button
from app.keyboards.inline import get_main_menu_keyboard
from app.database.queries import UserQueries

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, user_queries: UserQueries):
    """Обработчик команды /start"""
    await state.clear()

    # Проверяем, существует ли пользователь
    user = await user_queries.get_user_by_telegram_id(message.from_user.id)

    if user is None:
        # Новый пользователь
        user = await user_queries.get_or_create_user(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
        )

        welcome_text = """Привет! 👋

Я помогу тебе с домашними заданиями по любым предметам.

📸 Отправь фото задания или напиши текст — и я помогу решить!

💡 У тебя 1 бесплатный запрос"""

    else:
        # Существующий пользователь
        free = user.free_requests_left
        paid = user.paid_requests_left
        total = free + paid

        welcome_text = f"""С возвращением! 👋

У тебя {total} {'запрос' if total == 1 else 'запроса' if 2 <= total <= 4 else 'запросов'}"""

    await message.answer(
        welcome_text,
        reply_markup=get_menu_button()
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    help_text = """📚 Как пользоваться ботом:

1️⃣ Отправь фото задания (можно 1-2 фото)
2️⃣ Или напиши задание текстом
3️⃣ Выбери формат ответа
4️⃣ Получи решение!

💰 Лимиты:
• 1 бесплатный запрос для новых пользователей
• После — покупай пакеты запросов

❓ После ответа можешь задать 1 бесплатный уточняющий вопрос

Команды:
/start — начать сначала
/balance — проверить баланс"""

    await message.answer(help_text)


@router.message(Command("balance"))
async def cmd_balance(message: Message, user_queries: UserQueries):
    """Показать баланс запросов"""
    free, paid = await user_queries.get_user_limits(message.from_user.id)
    total = free + paid

    balance_text = f"""📊 Твой баланс:

У тебя {total} {'запрос' if total == 1 else 'запроса' if 2 <= total <= 4 else 'запросов'}

Отправляй задания! 📚"""

    await message.answer(balance_text)
