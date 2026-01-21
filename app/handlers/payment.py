import logging
from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.keyboards.inline import (
    get_payment_confirm_keyboard,
    get_start_button_keyboard,
)
from app.services.payment_service import PaymentService, get_package_price
from app.database.queries import UserQueries

router = Router()
logger = logging.getLogger(__name__)


@router.callback_query(F.data.startswith("buy:"))
async def handle_buy_package(
    callback: CallbackQuery,
    payment_service: PaymentService,
):
    """Обработка покупки пакета"""
    # Парсим: buy:5:100 → 5 запросов за 100₽
    parts = callback.data.split(":")
    requests_count = int(parts[1])
    amount = int(parts[2])

    # Создаём платёж в YooKassa
    payment_data = payment_service.create_payment(
        amount=amount,
        requests_count=requests_count,
        user_id=callback.from_user.id
    )

    if not payment_data:
        await callback.message.edit_text(
            "Произошла ошибка при создании платежа. Попробуй позже."
        )
        await callback.answer()
        return

    payment_id = payment_data["payment_id"]
    confirmation_url = payment_data["confirmation_url"]

    # Формируем сообщение с ссылкой на оплату
    text = f"""💳 Оплата {requests_count} запросов — {amount}₽

Перейди по ссылке для оплаты:
{confirmation_url}

После оплаты нажми кнопку "✅ Я оплатил"""

    await callback.message.edit_text(
        text,
        reply_markup=get_payment_confirm_keyboard(payment_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("payment:check:"))
async def handle_payment_check(
    callback: CallbackQuery,
    payment_service: PaymentService,
    user_queries: UserQueries,
):
    """Проверка статуса платежа"""
    payment_id = callback.data.split(":")[2]

    # Проверяем статус в YooKassa
    status = payment_service.check_payment_status(payment_id)

    if status == "succeeded":
        # Платёж успешен, получаем metadata
        metadata = payment_service.get_payment_metadata(payment_id)

        if metadata:
            requests_count = int(metadata.get("requests_count", 0))
            telegram_id = int(metadata.get("user_id", 0))

            # Начисляем запросы
            await user_queries.add_paid_requests(telegram_id, requests_count)

            # Получаем новый баланс
            free, paid = await user_queries.get_user_limits(telegram_id)
            total = free + paid

            text = f"""✅ Оплата подтверждена!

Тебе начислено: {requests_count} {'запрос' if requests_count == 1 else 'запроса' if 2 <= requests_count <= 4 else 'запросов'}
Баланс: {total} {'запрос' if total == 1 else 'запроса' if 2 <= total <= 4 else 'запросов'}

Отправляй задания! 📚"""

            await callback.message.edit_text(
                text,
                reply_markup=get_start_button_keyboard()
            )
            await callback.answer("Оплата успешна!", show_alert=True)

        else:
            await callback.answer("Ошибка при получении данных платежа", show_alert=True)

    elif status == "pending":
        await callback.answer(
            "Платёж ещё обрабатывается. Подожди немного и нажми ещё раз.",
            show_alert=True
        )

    elif status == "canceled":
        await callback.message.edit_text(
            "Платёж отменён. Попробуй ещё раз или выбери другой пакет."
        )
        await callback.answer()

    else:
        await callback.answer("Ошибка при проверке платежа. Попробуй позже.", show_alert=True)
