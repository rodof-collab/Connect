"""Карточки анкет (HTML для Telegram) и сборка анкет из данных FSM."""

from typing import Any

from aiogram import types
from aiogram.types import InlineKeyboardMarkup

from connect.bot.utils import clip, esc, normalize_city


def seeker_card(p: dict[str, Any], header: str | None = None) -> str:
    lines: list[str] = []
    if header:
        lines.append(f"{header}\n")
    lines += [
        f"👤 <b>{esc(p['full_name'])}</b>, {p['age']}",
        f"🏙️ {esc(p['city'])} · 🎓 {esc(p['university'])}",
        f"🎯 <b>Цель:</b> {esc(p['goal'])}",
        f"📊 <b>Уровень:</b> {esc(p['level'])}",
        f"💻 <b>Языки:</b> {esc(', '.join(p['languages']))}",
        f"🧠 <b>Сильные темы:</b> {esc(', '.join(p['topics']))}",
        f"🏆 <b>Достижения:</b> {esc(clip(p['achievements'], 300))}",
        f"📱 <b>Связь:</b> {esc(p['contact'])}",
    ]
    return "\n".join(lines)


def team_card(t: dict[str, Any], header: str | None = None, compact: bool = False) -> str:
    """compact=True — короче, чтобы влезть в подпись к фото (лимит Telegram 1024 символа)."""
    lines: list[str] = []
    if header:
        lines.append(f"{header}\n")
    lines += [
        f"👥 <b>{esc(t['team_name'])}</b>",
        f"🎯 <b>Цель:</b> {esc(t['goal'])}",
        f"📍 <b>Город:</b> {esc(t['city'])}",
        f"➕ <b>Ищем:</b> {t['need_count']} чел.",
        "",
        "<b>Состав команды:</b>",
    ]
    for i, m in enumerate(t["members"], start=1):
        crown = "👑 " if i == 1 else ""
        lines.append(
            f"{i}. {crown}<b>{esc(m['name'])}</b> — {esc(m['city'])}, {m['age']} лет\n"
            f"    💪 {esc(clip(m['strengths'], 100) if compact else m['strengths'])}"
        )
    looking_for = clip(t["looking_for"], 300) if compact else t["looking_for"]
    lines += [
        "",
        f"🧩 <b>Кого ищем:</b>\n{esc(looking_for)}",
        "",
        f"📱 <b>Связь:</b> {esc(t['contact'])}",
    ]
    return "\n".join(lines)


def build_seeker(data: dict[str, Any], user_id: int) -> dict[str, Any]:
    return {
        "user_id": user_id,
        "goal_key": data["goal_key"],
        "goal": data["goal"],
        "full_name": data["full_name"],
        "contact": data["telegram"],
        "photo_file_id": data.get("photo_file_id"),
        "age": data["age"],
        "city": data["city"],
        "city_norm": normalize_city(data["city"]),
        "university": data["university"],
        "level": data["level"],
        "languages": data.get("selected_languages", []),
        "topics": data.get("selected_topics", []),
        "achievements": data["achievements"],
    }


def build_team(data: dict[str, Any], user_id: int) -> dict[str, Any]:
    return {
        "user_id": user_id,
        "goal_key": data["goal_key"],
        "goal": data["goal"],
        "team_name": data["team_name"],
        "need_count": data["need_count"],
        "members": data["members"],
        "looking_for": data["looking_for"],
        "contact": data["contact"],
        "photo_file_id": data.get("team_photo_id"),
        # город команды = город капитана (первый участник)
        "city": data["members"][0]["city"],
        "city_norm": normalize_city(data["members"][0]["city"]),
    }


async def send_team_card(
    target: types.Message,
    team: dict[str, Any],
    header: str | None = None,
    footer: str = "",
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    """Показывает карточку команды: с фото (если есть и влезает в подпись) или текстом."""
    photo_id = team.get("photo_file_id")
    if photo_id:
        compact = team_card(team, header, compact=True) + footer
        if len(compact) <= 1024:
            await target.answer_photo(
                photo=photo_id, caption=compact, parse_mode="HTML", reply_markup=reply_markup
            )
            return
    await target.answer(
        team_card(team, header) + footer, parse_mode="HTML", reply_markup=reply_markup
    )
