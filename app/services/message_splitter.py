from typing import List

MAX_MESSAGE_LENGTH = 4000  # Оставляем запас от 4096


def split_message(text: str) -> List[str]:
    """
    Разбивает длинное сообщение на части для Telegram.
    Разбивает по абзацам, не режет слова.
    """
    if len(text) <= MAX_MESSAGE_LENGTH:
        return [text]

    parts = []
    current_part = ""

    # Разбиваем по абзацам
    paragraphs = text.split("\n\n")

    for paragraph in paragraphs:
        # Если абзац сам по себе слишком длинный
        if len(paragraph) > MAX_MESSAGE_LENGTH:
            # Сначала добавляем текущую часть если есть
            if current_part:
                parts.append(current_part.strip())
                current_part = ""

            # Разбиваем длинный абзац по предложениям/строкам
            lines = paragraph.split("\n")
            for line in lines:
                if len(current_part) + len(line) + 1 <= MAX_MESSAGE_LENGTH:
                    current_part += line + "\n"
                else:
                    if current_part:
                        parts.append(current_part.strip())
                    current_part = line + "\n"

        # Обычный абзац
        elif len(current_part) + len(paragraph) + 2 <= MAX_MESSAGE_LENGTH:
            current_part += paragraph + "\n\n"
        else:
            parts.append(current_part.strip())
            current_part = paragraph + "\n\n"

    # Добавляем последнюю часть
    if current_part.strip():
        parts.append(current_part.strip())

    return parts
