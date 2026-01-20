import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class BotConfig:
    token: str


@dataclass
class OpenAIConfig:
    api_key: str
    model: str = "gpt-4o"


@dataclass
class DatabaseConfig:
    url: str


@dataclass
class YooKassaConfig:
    shop_id: str
    secret_key: str


@dataclass
class Config:
    bot: BotConfig
    openai: OpenAIConfig
    database: DatabaseConfig
    yookassa: YooKassaConfig


def load_config() -> Config:
    return Config(
        bot=BotConfig(
            token=os.getenv("BOT_TOKEN", ""),
        ),
        openai=OpenAIConfig(
            api_key=os.getenv("OPENAI_API_KEY", ""),
        ),
        database=DatabaseConfig(
            url=os.getenv("DATABASE_URL", ""),
        ),
        yookassa=YooKassaConfig(
            shop_id=os.getenv("YOOKASSA_SHOP_ID", ""),
            secret_key=os.getenv("YOOKASSA_SECRET_KEY", ""),
        ),
    )
