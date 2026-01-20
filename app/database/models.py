from datetime import datetime
from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    id: int
    telegram_id: int
    username: Optional[str]
    free_requests_left: int
    paid_requests_left: int
    created_at: datetime


@dataclass
class Request:
    id: int
    user_id: int
    task_text: Optional[str]
    response_mode: str  # 'answer_only', 'brief', 'detailed'
    created_at: datetime


@dataclass
class Payment:
    id: int
    user_id: int
    amount: int
    requests_count: int
    yookassa_payment_id: str
    status: str  # 'pending', 'succeeded', 'canceled'
    created_at: datetime
