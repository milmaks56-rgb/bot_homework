from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_menu_button() -> ReplyKeyboardMarkup:
    """Reply-клавиатура с кнопкой Menu (всегда видна внизу)"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Menu")]],
        resize_keyboard=True,
        is_persistent=True,
    )
    return keyboard
