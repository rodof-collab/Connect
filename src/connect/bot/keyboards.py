"""Клавиатуры бота."""

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from connect.bot.constants import GOALS, LANGUAGES, LEVELS, TOPICS


def get_main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔍 Ищу команду")],
            [KeyboardButton(text="🚀 Набираю команду")],
            [KeyboardButton(text="👀 Смотреть анкеты")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выбери режим...",
    )


def get_start_keyboard() -> ReplyKeyboardMarkup:
    """Одна-единственная кнопка «Старт» (для тех, кто потерялся или ещё не начал)."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="▶️ Старт")]],
        resize_keyboard=True,
        input_field_placeholder="Нажми «Старт»",
    )


def get_goal_keyboard(prefix: str) -> InlineKeyboardMarkup:
    """prefix: 'goal' для соискателя, 'rgoal' для команды."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=title, callback_data=f"{prefix}_{key}")]
            for key, title in GOALS.items()
        ]
    )


def get_level_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=level, callback_data=f"level_{i}")]
            for i, level in enumerate(LEVELS)
        ]
    )


def get_multi_keyboard(
    items: list[str], selected: list[str], prefix: str, custom_text: str
) -> InlineKeyboardMarkup:
    """Клавиатура мультивыбора. В callback_data уходит индекс, а не текст (лимит 64 байта)."""
    buttons = [
        InlineKeyboardButton(
            text=f"{'✅ ' if item in selected else ''}{item}",
            callback_data=f"{prefix}_{i}",
        )
        for i, item in enumerate(items)
    ]
    rows = [buttons[i : i + 2] for i in range(0, len(buttons), 2)]
    rows.append(
        [
            InlineKeyboardButton(text=custom_text, callback_data=f"{prefix}_custom"),
            InlineKeyboardButton(text="Готово ▶️", callback_data=f"{prefix}_done"),
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def get_languages_keyboard(selected: list[str]) -> InlineKeyboardMarkup:
    return get_multi_keyboard(LANGUAGES, selected, "lang", "➕ Добавить свой")


def get_topics_keyboard(selected: list[str]) -> InlineKeyboardMarkup:
    return get_multi_keyboard(TOPICS, selected, "topic", "➕ Добавить свою")


def get_confirm_keyboard(prefix: str) -> InlineKeyboardMarkup:
    """prefix: 'confirm' для соискателя, 'rconfirm' для команды."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Да, опубликовать", callback_data=f"{prefix}_yes"),
                InlineKeyboardButton(text="❌ Нет, отмена", callback_data=f"{prefix}_no"),
            ]
        ]
    )


def get_swipe_keyboard(kind: str, target_id: int, can_back: bool = False) -> InlineKeyboardMarkup:
    """kind 's' — команда смотрит соискателей, 't' — соискатель смотрит команды."""
    choose_text = "✅ Позвать в команду" if kind == "s" else "✅ Хочу в эту команду"
    bottom: list[InlineKeyboardButton] = []
    if can_back:
        bottom.append(InlineKeyboardButton(text="⬅️ Назад", callback_data=f"sw:{kind}:back:0"))
    bottom.append(InlineKeyboardButton(text="🏠 Закончить", callback_data="br_close"))
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=choose_text, callback_data=f"sw:{kind}:inv:{target_id}"),
                InlineKeyboardButton(
                    text="➡️ Пропустить", callback_data=f"sw:{kind}:skip:{target_id}"
                ),
            ],
            bottom,
        ]
    )


def get_skip_photo_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⏭ Пропустить", callback_data="team_photo_skip")]
        ]
    )


def get_reset_keyboard(kind: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Смотреть сначала", callback_data=f"br_reset:{kind}")],
            [InlineKeyboardButton(text="🏠 Закрыть", callback_data="br_close")],
        ]
    )
