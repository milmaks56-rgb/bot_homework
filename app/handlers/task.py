import asyncio
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from app.states import HomeworkStates
from app.keyboards.inline import (
    get_response_mode_keyboard,
    get_after_answer_keyboard,
    get_no_requests_keyboard,
    get_retry_photo_keyboard,
)
from app.database.queries import UserQueries
from app.services.openai_service import OpenAIService
from app.services.message_splitter import split_message

router = Router()
logger = logging.getLogger(__name__)

# Rate limiting: последний запрос пользователя
user_last_request = {}
RATE_LIMIT_SECONDS = 5


async def check_rate_limit(user_id: int) -> bool:
    """Проверка rate limit"""
    import time
    now = time.time()
    last_time = user_last_request.get(user_id, 0)

    if now - last_time < RATE_LIMIT_SECONDS:
        return False

    user_last_request[user_id] = now
    return True


@router.message(F.photo)
async def handle_photo(
    message: Message,
    state: FSMContext,
    user_queries: UserQueries,
    openai_service: OpenAIService
):
    """Обработка фото задания"""

    # Rate limiting
    if not await check_rate_limit(message.from_user.id):
        await message.answer("⏳ Слишком быстро! Подожди пару секунд.")
        return

    # Проверка лимитов
    if not await user_queries.has_requests(message.from_user.id):
        await message.answer(
            "⚠️ У тебя закончились запросы!",
            reply_markup=get_no_requests_keyboard()
        )
        return

    # Сохраняем первое фото
    await state.update_data(photo_1=message.photo[-1].file_id)
    await state.set_state(HomeworkStates.waiting_photos)

    # Ждём 3-5 секунд — вдруг придёт второе фото
    await asyncio.sleep(4)

    # Проверяем, не пришло ли второе фото
    data = await state.get_data()
    if data.get("photo_2"):
        # Второе фото пришло, обрабатываем оба
        await process_photos(message, state, user_queries, openai_service)
    else:
        # Обрабатываем одно фото
        await process_photos(message, state, user_queries, openai_service)


@router.message(F.photo, HomeworkStates.waiting_photos)
async def handle_second_photo(message: Message, state: FSMContext):
    """Получили второе фото"""
    await state.update_data(photo_2=message.photo[-1].file_id)


async def process_photos(
    message: Message,
    state: FSMContext,
    user_queries: UserQueries,
    openai_service: OpenAIService
):
    """Обработка фото (1 или 2)"""
    data = await state.get_data()
    photo_1_id = data.get("photo_1")
    photo_2_id = data.get("photo_2")
    retry_attempts = data.get("retry_attempts", 2)

    # Показываем "Анализирую..."
    analyzing_msg = await message.answer("🔍 Анализирую задание...")

    try:
        # Скачиваем фото
        from aiogram import Bot
        bot: Bot = message.bot

        photo_1_file = await bot.get_file(photo_1_id)
        photo_1_bytes = await bot.download_file(photo_1_file.file_path)
        photo_1_data = photo_1_bytes.read()

        photo_2_data = None
        if photo_2_id:
            photo_2_file = await bot.get_file(photo_2_id)
            photo_2_bytes = await bot.download_file(photo_2_file.file_path)
            photo_2_data = photo_2_bytes.read()

        # Анализируем через OpenAI
        result = await openai_service.analyze_photo(photo_1_data, photo_2_data)

        # Удаляем "Анализирую..."
        await analyzing_msg.delete()

        if not result["success"]:
            if result.get("error") == "unreadable":
                # Фото нечитаемое
                if retry_attempts > 0:
                    await state.update_data(retry_attempts=retry_attempts - 1)
                    await state.set_state(HomeworkStates.waiting_retry_photo)

                    text = f"""Не получилось прочитать фото — текст размытый или плохо видно.

📸 Попробуй переснять чётче (осталось попыток: {retry_attempts})

Советы:
• Сфотографируй при хорошем освещении
• Держи камеру ровно
• Убедись, что весь текст в кадре"""

                    await message.answer(
                        text,
                        reply_markup=get_retry_photo_keyboard(retry_attempts)
                    )
                else:
                    # Попытки исчерпаны, списываем лимит
                    await user_queries.deduct_request(message.from_user.id)
                    await state.clear()
                    await message.answer(
                        "К сожалению, не удалось распознать задание. Попробуй написать задание текстом или сделать более чёткое фото."
                    )
            else:
                # Другая ошибка (серверная)
                await state.clear()
                await message.answer(
                    f"Произошла ошибка: {result.get('error', 'Неизвестная ошибка')}. Попробуй ещё раз."
                )
            return

        # Задание распознано успешно!
        # СПИСЫВАЕМ ЛИМИТ
        await user_queries.deduct_request(message.from_user.id)

        # Сохраняем данные задания
        task_text = result.get("task_text", "")
        subject = result.get("subject", "")

        await state.update_data(
            task_text=task_text,
            subject=subject,
        )
        await state.set_state(HomeworkStates.waiting_mode_choice)

        # Показываем выбор режима (без показа что поняли)
        await message.answer(
            "Выбери формат ответа:",
            reply_markup=get_response_mode_keyboard()
        )

    except Exception as e:
        logger.error(f"Error processing photos: {e}")
        await analyzing_msg.delete()
        await state.clear()
        await message.answer("Произошла ошибка. Попробуй ещё раз.")


@router.message(F.photo, HomeworkStates.waiting_retry_photo)
async def handle_retry_photo(
    message: Message,
    state: FSMContext,
    user_queries: UserQueries,
    openai_service: OpenAIService
):
    """Повторная попытка отправить фото"""
    await state.update_data(photo_1=message.photo[-1].file_id, photo_2=None)
    await state.set_state(HomeworkStates.waiting_photos)
    await process_photos(message, state, user_queries, openai_service)


@router.callback_query(F.data.startswith("mode:"))
async def handle_mode_choice(
    callback: CallbackQuery,
    state: FSMContext,
    openai_service: OpenAIService
):
    """Обработка выбора режима ответа"""
    mode = callback.data.split(":")[1]  # answer_only / brief / detailed

    data = await state.get_data()
    task_text = data.get("task_text", "")
    subject = data.get("subject", "")

    # Показываем "Решаю..."
    await callback.message.edit_text("🧠 Решаю...")

    try:
        # Генерируем ответ
        answer = await openai_service.solve_task(task_text, mode, subject)

        # Удаляем "Решаю..." и отправляем ответ
        await callback.message.delete()

        # Разбиваем длинные сообщения
        answer_parts = split_message(answer)

        for i, part in enumerate(answer_parts):
            if i == len(answer_parts) - 1:
                # Последняя часть — добавляем кнопки
                await callback.message.answer(
                    part,
                    reply_markup=get_after_answer_keyboard()
                )
            else:
                await callback.message.answer(part)
                await asyncio.sleep(0.5)

        # Сохраняем ответ для возможного уточнения
        await state.update_data(
            previous_answer=answer,
            clarification_used=False,
        )
        await state.set_state(HomeworkStates.waiting_clarification)

    except Exception as e:
        logger.error(f"Error solving task: {e}")
        await callback.message.edit_text("Произошла ошибка при генерации ответа. Попробуй ещё раз.")
        await state.clear()

    await callback.answer()


@router.callback_query(F.data == "action:clarify", HomeworkStates.waiting_clarification)
async def handle_clarify_button(callback: CallbackQuery, state: FSMContext):
    """Нажал кнопку "Задать уточнение"""
    data = await state.get_data()

    if data.get("clarification_used"):
        await callback.answer("Ты уже задал уточняющий вопрос по этому заданию!", show_alert=True)
        return

    await state.set_state(HomeworkStates.waiting_clarify_text)
    await callback.message.answer("Напиши свой вопрос:")
    await callback.answer()


@router.callback_query(F.data == "action:new_task")
async def handle_new_task_button(callback: CallbackQuery, state: FSMContext):
    """Нажал кнопку "Новое задание"""
    await state.clear()
    await callback.message.answer("Отправь новое задание (фото или текст)")
    await callback.answer()


@router.message(F.text, HomeworkStates.waiting_clarify_text)
async def handle_clarification_text(
    message: Message,
    state: FSMContext,
    openai_service: OpenAIService
):
    """Обработка уточняющего вопроса"""
    data = await state.get_data()
    task_text = data.get("task_text", "")
    previous_answer = data.get("previous_answer", "")
    clarification_question = message.text

    # Показываем "Думаю..."
    thinking_msg = await message.answer("💭 Думаю...")

    try:
        # Генерируем ответ на уточнение
        answer = await openai_service.answer_clarification(
            task_text,
            previous_answer,
            clarification_question
        )

        # Удаляем "Думаю..." и отправляем ответ
        await thinking_msg.delete()

        # Разбиваем длинные сообщения
        answer_parts = split_message(answer)
        for part in answer_parts:
            await message.answer(part)
            await asyncio.sleep(0.5)

        # Завершаем и возвращаем в IDLE
        await state.clear()
        await message.answer("Готов к новому заданию! Отправь фото или текст 📚")

    except Exception as e:
        logger.error(f"Error answering clarification: {e}")
        await thinking_msg.delete()
        await message.answer("Произошла ошибка. Попробуй задать вопрос по-другому.")


@router.message(F.text)
async def handle_text_task(
    message: Message,
    state: FSMContext,
    user_queries: UserQueries,
    openai_service: OpenAIService
):
    """Обработка текстового задания"""

    # Игнорируем команды и кнопки
    if message.text.startswith("/") or message.text == "Menu":
        return

    # Rate limiting
    if not await check_rate_limit(message.from_user.id):
        await message.answer("⏳ Слишком быстро! Подожди пару секунд.")
        return

    # Проверка лимитов
    if not await user_queries.has_requests(message.from_user.id):
        await message.answer(
            "⚠️ У тебя закончились запросы!",
            reply_markup=get_no_requests_keyboard()
        )
        return

    # Показываем "Анализирую..."
    analyzing_msg = await message.answer("🔍 Анализирую задание...")

    try:
        # Анализируем текстовое задание
        result = await openai_service.analyze_text_task(message.text)

        # Удаляем "Анализирую..."
        await analyzing_msg.delete()

        if not result["success"]:
            if result.get("error") == "not_educational":
                await message.answer(
                    "Извини, я могу помочь только с учебными заданиями из школьной или университетской программы. "
                    "Отправь мне задание из учебника или домашнюю работу!"
                )
            else:
                await message.answer(f"Произошла ошибка: {result.get('error')}. Попробуй ещё раз.")
            return

        # Задание распознано успешно!
        # СПИСЫВАЕМ ЛИМИТ
        await user_queries.deduct_request(message.from_user.id)

        # Сохраняем данные задания
        task_text = result.get("task_text", message.text)
        subject = result.get("subject", "")

        await state.update_data(
            task_text=task_text,
            subject=subject,
        )
        await state.set_state(HomeworkStates.waiting_mode_choice)

        # Показываем выбор режима
        await message.answer(
            "Выбери формат ответа:",
            reply_markup=get_response_mode_keyboard()
        )

    except Exception as e:
        logger.error(f"Error processing text task: {e}")
        await analyzing_msg.delete()
        await message.answer("Произошла ошибка. Попробуй ещё раз.")


# Обработка неподдерживаемых форматов
@router.message(F.voice)
@router.message(F.document)
@router.message(F.video)
@router.message(F.sticker)
async def handle_unsupported_format(message: Message):
    """Обработка неподдерживаемых форматов"""
    await message.answer(
        "Отправь фото задания или напиши текст.\n\n"
        "Голосовые сообщения и документы не поддерживаются."
    )
