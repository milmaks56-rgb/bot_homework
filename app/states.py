from aiogram.fsm.state import State, StatesGroup


class HomeworkStates(StatesGroup):
    """FSM состояния для работы с заданиями"""

    # Ждём задание (начальное состояние)
    idle = State()

    # Получили 1 фото, ждём 3-5 сек — вдруг придёт второе
    waiting_photos = State()

    # Фото плохое, ждём переснятие (1-2 попытки)
    waiting_retry_photo = State()

    # Задание распознано, ждём выбор режима ответа
    waiting_mode_choice = State()

    # Ответ отправлен, ждём кнопку (уточнение/новое)
    waiting_clarification = State()

    # Нажал "уточнение", ждём текст вопроса
    waiting_clarify_text = State()
