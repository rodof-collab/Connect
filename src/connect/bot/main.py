"""Точка входа Telegram-бота (long polling).

Запуск из корня репозитория:  python -m connect.bot.main
"""

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramAPIError
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from connect.bot.constants import BOT_DESCRIPTION, BOT_SHORT_DESCRIPTION
from connect.bot.handlers import routers
from connect.core.config import settings

logger = logging.getLogger(__name__)


async def setup_bot_profile(bot: Bot) -> None:
    """Обновляет описание бота (текст над кнопкой START) и меню команд."""
    try:
        await bot.set_my_commands([BotCommand(command="start", description="Запустить бота")])
        await bot.set_my_description(BOT_DESCRIPTION)
        await bot.set_my_short_description(BOT_SHORT_DESCRIPTION)
        logger.info("Описание бота обновлено (видно новым пользователям над кнопкой START)")
    except TelegramAPIError:
        logger.warning("Не удалось обновить описание бота", exc_info=True)


async def main() -> None:
    logging.basicConfig(level=logging.INFO)

    # ВАЖНО: проверь имя поля токена в connect/core/config.py
    # (BOT_TOKEN / bot_token; если SecretStr — используй .get_secret_value()).
    bot = Bot(token=settings.bot_token)
    # TODO: заменить MemoryStorage на RedisStorage, когда будет REDIS_URL в конфиге.
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_routers(*routers)

    await setup_bot_profile(bot)
    logger.info("Бот запущен. Нажми Ctrl+C, чтобы остановить.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
