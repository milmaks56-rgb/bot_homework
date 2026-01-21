from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from app.keyboards.inline import (
    get_main_menu_keyboard,
    get_back_button,
    get_payment_keyboard,
)
from app.keyboards.reply import get_menu_button
from app.database.queries import UserQueries

router = Router()

# Текст "О нас"
ABOUT_TEXT = """ℹ️ О HOMEWORK BOT

Привет! Я — твой умный помощник для выполнения домашних заданий.

🎯 ЧТО Я УМЕЮ

Решаю задания по любым школьным и университетским предметам:
• Математика (алгебра, геометрия, тригонометрия)
• Физика (механика, оптика, термодинамика)
• Химия (органическая, неорганическая)
• Русский язык и литература
• Иностранные языки (английский, немецкий и др.)
• История, обществознание, география
• Информатика и программирование
• Биология, астрономия и другие предметы

📸 КАК ЭТО РАБОТАЕТ

1. Отправь мне фото задания (можно 1-2 фото, если задание большое)
2. Я проанализирую текст и пойму, что нужно решить
3. Ты выбираешь один из трёх форматов ответа
4. Получаешь готовое решение с объяснением
5. Можешь задать 1 бесплатный уточняющий вопрос

💡 ТРИ ФОРМАТА ОТВЕТА

📝 Только ответ
→ Для тех, кто хочет быстро проверить себя

📖 Краткое объяснение + ответ
→ Ключевые шаги решения (2-4 предложения)

📚 Подробное объяснение + ответ
→ Полный разбор с теорией и пошаговым решением

🎁 БЕСПЛАТНЫЕ ПОПЫТКИ

Каждый новый пользователь получает 1 бесплатный запрос.
Этого хватит, чтобы протестировать бота и понять, как он работает!

💰 ПЛАТНЫЕ ПАКЕТЫ

После бесплатных запросов можно купить пакет:
• Пробный: 100₽ — 5 запросов
• Стандарт: 200₽ — 10 запросов
• Про: 549₽ — 50 запросов
• Люкс: 1099₽ — 100 запросов
• Ультра: 2499₽ — 250 запросов

⚡️ ПРЕИМУЩЕСТВА

✅ Быстро — ответ за 10-30 секунд
✅ Понятно — объясняю как репетитор
✅ Все предметы — от математики до истории
✅ Уточнения — можешь задать дополнительный вопрос
✅ Безопасно — не сохраняю твои задания

📌 ЧТО ВАЖНО ЗНАТЬ

• Если фото нечитаемое — дам 1-2 бесплатные попытки переснять
• Уточняющий вопрос не считается новым запросом
• Лимит списывается только после успешного распознавания задания
• Я помогаю только с учебными заданиями (не пишу курсовые целиком и не решаю экзамены в реальном времени)

Готов помочь с домашкой! Нажми "🚀 Start" 🚀"""


@router.message(F.text == "Menu")
async def show_main_menu(message: Message):
    """Показать главное меню при нажатии на reply-кнопку"""
    await message.answer(
        "Выбери действие:",
        reply_markup=get_main_menu_keyboard()
    )


@router.callback_query(F.data == "menu:main")
async def callback_main_menu(callback: CallbackQuery, state: FSMContext):
    """Возврат в главное меню"""
    await state.clear()
    await callback.message.edit_text(
        "Выбери действие:",
        reply_markup=get_main_menu_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "menu:start")
async def callback_start(callback: CallbackQuery, state: FSMContext):
    """Кнопка Start - начать работу"""
    await state.clear()

    text = """📸 Отправь фото задания (можно 1-2 фото)
✍️ Или напиши задание текстом

Я распознаю и помогу решить!"""

    await callback.message.edit_text(
        text,
        reply_markup=get_back_button()
    )
    await callback.answer()


@router.callback_query(F.data == "menu:balance")
async def callback_balance(callback: CallbackQuery, user_queries: UserQueries):
    """Показать баланс"""
    free, paid = await user_queries.get_user_limits(callback.from_user.id)
    total = free + paid

    text = f"""📊 Твой баланс:

У тебя {total} {'запрос' if total == 1 else 'запроса' if 2 <= total <= 4 else 'запросов'}

Отправляй задания! 📚"""

    await callback.message.edit_text(
        text,
        reply_markup=get_back_button()
    )
    await callback.answer()


@router.callback_query(F.data == "menu:buy")
async def callback_buy(callback: CallbackQuery):
    """Показать пакеты для покупки"""
    text = "Выбери пакет:"

    await callback.message.edit_text(
        text,
        reply_markup=get_payment_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "menu:about")
async def callback_about(callback: CallbackQuery):
    """Показать информацию о боте"""
    await callback.message.edit_text(
        ABOUT_TEXT,
        reply_markup=get_back_button()
    )
    await callback.answer()
