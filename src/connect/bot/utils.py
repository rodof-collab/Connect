"""Мелкие помощники: экранирование, чтение и проверка пользовательского ввода."""

import html
import re

from aiogram import Bot, types
from aiogram.exceptions import TelegramAPIError
from aiogram.types import InlineKeyboardMarkup

from connect.bot.constants import USERNAME_RE


def esc(value: object) -> str:
    """Экранирует пользовательский текст для parse_mode='HTML'."""
    return html.escape(str(value))


def clip(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def normalize_city(text: str) -> str:
    """Приводит город к виду для сравнения: «г. Благовещенск» == «благовещенск»."""
    t = text.strip().casefold().replace("ё", "е")
    t = re.sub(r"^(г\.?|город)\s+", "", t)
    t = re.sub(r"[-–—_.,]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


async def read_text(message: types.Message, max_len: int = 100, min_len: int = 1) -> str | None:
    """Достаёт текст сообщения и проверяет длину. При ошибке сам отвечает пользователю."""
    text = (message.text or "").strip()
    if not text:
        await message.answer("⚠️ Отправь, пожалуйста, текстом.")
        return None
    if len(text) < min_len:
        await message.answer(f"⚠️ Слишком коротко, напиши подробнее (минимум {min_len} символов).")
        return None
    if len(text) > max_len:
        await message.answer(f"⚠️ Слишком длинно, максимум {max_len} символов.")
        return None
    return text


async def read_int(message: types.Message, lo: int, hi: int) -> int | None:
    text = (message.text or "").strip()
    if not text.isdigit() or not lo <= int(text) <= hi:
        await message.answer(f"⚠️ Напиши число от {lo} до {hi}.")
        return None
    return int(text)


async def read_username(message: types.Message) -> str | None:
    """Возвращает username без знака @."""
    text = (message.text or "").strip().lstrip("@")
    if not USERNAME_RE.fullmatch(text):
        await message.answer(
            "⚠️ Username: 5–32 символа, только латиница, цифры и _. Например: ivan_dev"
        )
        return None
    return text


async def read_city(message: types.Message) -> str | None:
    """Читает название города (только буквы, до 60 символов)."""
    text = await read_text(message, max_len=60)
    if text is None:
        return None
    if not re.search(r"[A-Za-zА-Яа-яЁё]{2}", text):
        await message.answer("⚠️ Напиши название города буквами, например: Благовещенск")
        return None
    return text


async def safe_send(
    bot: Bot, user_id: int, text: str, reply_markup: InlineKeyboardMarkup | None = None
) -> None:
    """Отправляет сообщение, не падая, если пользователь заблокировал бота."""
    try:
        await bot.send_message(user_id, text, parse_mode="HTML", reply_markup=reply_markup)
    except TelegramAPIError:
        pass
