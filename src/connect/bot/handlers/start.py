"""Команда /start: приветствие и главное меню."""

from aiogram import F, Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from connect.bot.keyboards import get_main_keyboard
from connect.bot.utils import esc

router = Router(name="start")


@router.message(Command("start"))
@router.message(F.text == "▶️ Старт")
async def cmd_start(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        f"👋 Привет, {esc(message.from_user.first_name)}! "
        "Добро пожаловать в <b>Connect</b>!\n\n"
        "Мы — группа студентов, и этот бот — наш общий проект. "
        "Мы знаем, как непросто найти надёжных людей для хакатона, олимпиады "
        "или собственной идеи, поэтому создали место, где команды и тиммейты "
        "находят друг друга.\n\n"
        "🎯 <b>Наша цель — помочь тебе найти команду для:</b>\n"
        "🏆 турниров и олимпиад\n"
        "⚡ хакатонов\n"
        "🛠 пет-проектов\n\n"
        "✨ <b>Как это работает</b>\n"
        "🔍 <b>Ищешь команду?</b> Заполни короткую анкету — и мы покажем "
        "команды из твоего города с такой же целью.\n"
        "🚀 <b>Собираешь команду?</b> Расскажи о составе и о том, кого именно "
        "ищешь, — и мы найдём подходящих людей.\n\n"
        "Выбери, с чего начнём 👇",
        parse_mode="HTML",
        reply_markup=get_main_keyboard(),
    )
