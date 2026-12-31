"""Ответ на всё, что не распознали другие роутеры. Подключается ПОСЛЕДНИМ."""

from aiogram import Router, types

from connect.bot.keyboards import get_start_keyboard

router = Router(name="fallback")


@router.message()
async def unknown_message(message: types.Message) -> None:
    await message.answer(
        "Не совсем понял тебя 🤔\nНажми «▶️ Старт», чтобы открыть меню.",
        reply_markup=get_start_keyboard(),
    )


@router.callback_query()
async def stale_callback(callback: types.CallbackQuery) -> None:
    """Кнопка из старого сообщения (например, после перезапуска бота)."""
    await callback.answer(
        "Эта кнопка устарела. Нажми /start, чтобы начать заново.", show_alert=True
    )
