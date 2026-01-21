import base64
import logging
from typing import Optional
from openai import AsyncOpenAI

from app.config import OpenAIConfig

logger = logging.getLogger(__name__)


class OpenAIService:
    def __init__(self, config: OpenAIConfig):
        self.client = AsyncOpenAI(api_key=config.api_key)
        self.model = config.model

    async def analyze_photo(self, image_data: bytes, additional_image: Optional[bytes] = None) -> dict:
        """
        Анализирует фото задания.
        Возвращает: {"success": True, "task_text": "..."} или {"success": False, "error": "..."}
        """
        try:
            content = [
                {
                    "type": "text",
                    "text": """Проанализируй фото с учебным заданием.

Если текст читаемый — извлеки полный текст задания.
Если текст нечитаемый (размытый, тёмный, обрезанный) — сообщи об этом.

Ответь в формате:
ЧИТАЕМОСТЬ: ДА или НЕТ
ЗАДАНИЕ: [полный текст задания или описание проблемы]
ПРЕДМЕТ: [математика/физика/химия/русский/английский/история/информатика/другое]"""
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{base64.b64encode(image_data).decode()}"
                    }
                }
            ]

            # Если есть второе фото
            if additional_image:
                content.append({
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{base64.b64encode(additional_image).decode()}"
                    }
                })

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": content}],
                max_tokens=1000,
            )

            result_text = response.choices[0].message.content

            # Парсим ответ
            if "ЧИТАЕМОСТЬ: НЕТ" in result_text.upper():
                return {"success": False, "error": "unreadable"}

            # Извлекаем текст задания
            lines = result_text.split("\n")
            task_text = ""
            subject = ""

            for line in lines:
                if line.startswith("ЗАДАНИЕ:"):
                    task_text = line.replace("ЗАДАНИЕ:", "").strip()
                elif line.startswith("ПРЕДМЕТ:"):
                    subject = line.replace("ПРЕДМЕТ:", "").strip()

            if not task_text:
                task_text = result_text

            return {
                "success": True,
                "task_text": task_text,
                "subject": subject,
            }

        except Exception as e:
            logger.error(f"OpenAI analyze_photo error: {e}")
            return {"success": False, "error": str(e)}

    async def solve_task(self, task_text: str, mode: str, subject: str = "") -> str:
        """
        Решает задание в выбранном режиме.
        mode: 'answer_only', 'brief', 'detailed'
        """
        mode_prompts = {
            "answer_only": """Дай только краткий ответ на задание. Без объяснений, только результат.
Пример: "Ответ: 42" или "Ответ: x = 5, y = 3".""",

            "brief": """Дай краткое объяснение решения (2-3 предложения) и ответ.
Формат:
Решение: [краткое объяснение ключевых шагов]
Ответ: [результат]""",

            "detailed": """Дай подробное пошаговое объяснение решения.
Формат:
1. [Первый шаг с объяснением почему]
2. [Второй шаг]
...
Ответ: [результат]

Объясняй так, чтобы школьник понял логику решения."""
        }

        system_prompt = f"""Ты — помощник по учёбе для школьников и студентов.
Твоя задача — помогать с домашними заданиями.
{f'Предмет: {subject}' if subject else ''}

{mode_prompts.get(mode, mode_prompts['brief'])}

Важно:
- Отвечай на русском языке
- Если задание неполное или непонятное — уточни что не хватает
- Не решай задания связанные с насилием, взломом, мошенничеством"""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Задание: {task_text}"}
                ],
                max_tokens=2000,
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"OpenAI solve_task error: {e}")
            return f"Произошла ошибка при генерации ответа. Попробуй ещё раз."

    async def answer_clarification(self, task_text: str, previous_answer: str, question: str) -> str:
        """Отвечает на уточняющий вопрос по заданию"""
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """Ты — помощник по учёбе. Пользователь задаёт уточняющий вопрос
по заданию, которое ты уже решил. Ответь кратко и понятно."""
                    },
                    {"role": "user", "content": f"Задание было: {task_text}"},
                    {"role": "assistant", "content": previous_answer},
                    {"role": "user", "content": question}
                ],
                max_tokens=1000,
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"OpenAI clarification error: {e}")
            return "Произошла ошибка. Попробуй задать вопрос ещё раз."

    async def analyze_text_task(self, text: str) -> dict:
        """Анализирует текстовое задание (без фото)"""
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """Проанализируй учебное задание.
Определи предмет и убедись что это учебное задание.

Ответь в формате:
УЧЕБНОЕ: ДА или НЕТ
ПРЕДМЕТ: [математика/физика/химия/русский/английский/история/информатика/другое]
ЗАДАНИЕ: [переформулированное задание если нужно, или оригинал]"""
                    },
                    {"role": "user", "content": text}
                ],
                max_tokens=500,
            )

            result_text = response.choices[0].message.content

            if "УЧЕБНОЕ: НЕТ" in result_text.upper():
                return {"success": False, "error": "not_educational"}

            # Парсим
            subject = ""
            task_text = text

            for line in result_text.split("\n"):
                if line.startswith("ПРЕДМЕТ:"):
                    subject = line.replace("ПРЕДМЕТ:", "").strip()
                elif line.startswith("ЗАДАНИЕ:"):
                    task_text = line.replace("ЗАДАНИЕ:", "").strip()

            return {
                "success": True,
                "task_text": task_text,
                "subject": subject,
            }

        except Exception as e:
            logger.error(f"OpenAI analyze_text error: {e}")
            return {"success": False, "error": str(e)}
