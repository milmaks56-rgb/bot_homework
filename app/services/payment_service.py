import logging
import uuid
from typing import Optional
from yookassa import Configuration, Payment

from app.config import YooKassaConfig

logger = logging.getLogger(__name__)

# Пакеты запросов: (количество, цена в рублях)
PACKAGES = {
    5: 100,
    10: 200,
    50: 549,
    100: 1099,
    250: 2499,
}


class PaymentService:
    def __init__(self, config: YooKassaConfig):
        Configuration.account_id = config.shop_id
        Configuration.secret_key = config.secret_key

    def create_payment(self, amount: int, requests_count: int, user_id: int) -> Optional[dict]:
        """
        Создаёт платёж в YooKassa.
        Возвращает {"payment_id": "...", "confirmation_url": "..."} или None при ошибке.
        """
        try:
            idempotence_key = str(uuid.uuid4())

            payment = Payment.create({
                "amount": {
                    "value": str(amount),
                    "currency": "RUB"
                },
                "confirmation": {
                    "type": "redirect",
                    "return_url": "https://t.me/your_bot"  # TODO: заменить на реальный username бота
                },
                "capture": True,
                "description": f"Покупка {requests_count} запросов для Homework Bot",
                "metadata": {
                    "user_id": user_id,
                    "requests_count": requests_count,
                }
            }, idempotence_key)

            return {
                "payment_id": payment.id,
                "confirmation_url": payment.confirmation.confirmation_url,
            }

        except Exception as e:
            logger.error(f"YooKassa create_payment error: {e}")
            return None

    def check_payment_status(self, payment_id: str) -> Optional[str]:
        """
        Проверяет статус платежа.
        Возвращает: 'pending', 'succeeded', 'canceled' или None при ошибке.
        """
        try:
            payment = Payment.find_one(payment_id)
            return payment.status
        except Exception as e:
            logger.error(f"YooKassa check_payment error: {e}")
            return None

    def get_payment_metadata(self, payment_id: str) -> Optional[dict]:
        """Получает metadata платежа (user_id, requests_count)"""
        try:
            payment = Payment.find_one(payment_id)
            return payment.metadata
        except Exception as e:
            logger.error(f"YooKassa get_metadata error: {e}")
            return None


def get_package_price(requests_count: int) -> Optional[int]:
    """Получить цену пакета по количеству запросов"""
    return PACKAGES.get(requests_count)


def get_available_packages() -> dict:
    """Получить все доступные пакеты"""
    return PACKAGES.copy()
