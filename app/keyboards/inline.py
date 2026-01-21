from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Главное меню (inline-кнопки)"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Start", callback_data="menu:start")],
            [InlineKeyboardButton(text="📊 Мой баланс", callback_data="menu:balance")],
            [InlineKeyboardButton(text="💳 Купить запросы", callback_data="menu:buy")],
            [InlineKeyboardButton(text="ℹ️ О нас", callback_data="menu:about")],
        ]
    )
    return keyboard


def get_back_button() -> InlineKeyboardMarkup:
    """Кнопка возврата в меню"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="◀️ Menu", callback_data="menu:main")],
        ]
    )
    return keyboard


def get_response_mode_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора режима ответа"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📝 Только ответ", callback_data="mode:answer_only")],
            [InlineKeyboardButton(text="📖 Краткое объяснение + ответ", callback_data="mode:brief")],
            [InlineKeyboardButton(text="📚 Подробное объяснение + ответ", callback_data="mode:detailed")],
        ]
    )
    return keyboard


def get_after_answer_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура после ответа (уточнение / новое задание)"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="❓ Задать уточнение", callback_data="action:clarify"),
                InlineKeyboardButton(text="📝 Новое задание", callback_data="action:new_task"),
            ],
        ]
    )
    return keyboard


def get_payment_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора пакета запросов"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Пробный: 100₽ — 5 запросов", callback_data="buy:5:100")],
            [InlineKeyboardButton(text="Стандарт: 200₽ — 10 запросов", callback_data="buy:10:200")],
            [InlineKeyboardButton(text="Про: 549₽ — 50 запросов", callback_data="buy:50:549")],
            [InlineKeyboardButton(text="Люкс: 1099₽ — 100 запросов", callback_data="buy:100:1099")],
            [InlineKeyboardButton(text="Ультра: 2499₽ — 250 запросов", callback_data="buy:250:2499")],
            [InlineKeyboardButton(text="◀️ Menu", callback_data="menu:main")],
        ]
    )
    return keyboard


def get_payment_confirm_keyboard(payment_id: str) -> InlineKeyboardMarkup:
    """Клавиатура после создания платежа"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Я оплатил", callback_data=f"payment:check:{payment_id}")],
            [InlineKeyboardButton(text="◀️ Menu", callback_data="menu:main")],
        ]
    )
    return keyboard


def get_no_requests_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура когда закончились запросы"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 Купить запросы", callback_data="menu:buy")],
            [InlineKeyboardButton(text="◀️ Menu", callback_data="menu:main")],
        ]
    )
    return keyboard


def get_start_button_keyboard() -> InlineKeyboardMarkup:
    """Кнопка Start (после оплаты)"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Start", callback_data="menu:start")],
        ]
    )
    return keyboard


def get_retry_photo_keyboard(attempts_left: int) -> InlineKeyboardMarkup:
    """Клавиатура при плохом фото"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"📸 Переснять (осталось: {attempts_left})", callback_data="action:retry_photo")],
            [InlineKeyboardButton(text="◀️ Menu", callback_data="menu:main")],
        ]
    )
    return keyboard


# Админ-панель

def get_admin_stats_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для статистики админа"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎁 Начислить бонусы", callback_data="admin:bonus")],
            [InlineKeyboardButton(text="📢 Рассылка", callback_data="admin:broadcast")],
            [InlineKeyboardButton(text="◀️ Menu", callback_data="menu:main")],
        ]
    )
    return keyboard


def get_broadcast_audience_keyboard() -> InlineKeyboardMarkup:
    """Выбор аудитории для рассылки"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👥 Всем пользователям", callback_data="broadcast:all")],
            [InlineKeyboardButton(text="💳 Только платным", callback_data="broadcast:paid")],
            [InlineKeyboardButton(text="🆓 Только бесплатным", callback_data="broadcast:free")],
            [InlineKeyboardButton(text="◀️ Menu", callback_data="menu:main")],
        ]
    )
    return keyboard


def get_broadcast_confirm_keyboard() -> InlineKeyboardMarkup:
    """Подтверждение рассылки"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Отправить", callback_data="broadcast:confirm")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="menu:main")],
        ]
    )
    return keyboard
