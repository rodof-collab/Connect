"""ВРЕМЕННОЕ хранилище анкет в памяти.

Нужно, пока нет моделей/репозиториев PostgreSQL. При перезапуске бота данные
пропадают. Методы асинхронные специально: позже этот модуль заменяется вызовами
services/repositories с теми же сигнатурами, а хендлеры почти не меняются.
"""

from typing import Any


class InMemoryStore:
    """Хранит всё в памяти. При перезапуске бота данные пропадают.

    Методы асинхронные специально: когда ребята дадут базу, этот класс заменится
    на репозиторий с теми же методами, а хендлеры менять не придётся.
    """

    def __init__(self) -> None:
        self.seekers: dict[int, dict[str, Any]] = {}
        self.teams: dict[int, dict[str, Any]] = {}
        # (от_кого, кому, тип): тип "invite" — капитан позвал соискателя,
        # "apply" — соискатель откликнулся на команду
        self.invites: set[tuple[int, int, str]] = set()
        # (кто смотрит, "t"|"s") -> id анкет, которые он уже просмотрел
        self.seen: dict[tuple[int, str], set[int]] = {}
        # (кто смотрит, "t"|"s") -> порядок просмотра (для кнопки «Назад»)
        self.history: dict[tuple[int, str], list[int]] = {}

    # --- анкеты ---
    async def save_seeker(self, user_id: int, profile: dict[str, Any]) -> None:
        self.seekers[user_id] = profile

    async def save_team(self, user_id: int, team: dict[str, Any]) -> None:
        self.teams[user_id] = team

    async def get_seeker(self, user_id: int) -> dict[str, Any] | None:
        return self.seekers.get(user_id)

    async def get_team(self, user_id: int) -> dict[str, Any] | None:
        return self.teams.get(user_id)

    async def teams_for(
        self, goal_key: str, city_norm: str, exclude_user_id: int
    ) -> list[dict[str, Any]]:
        """Команды с той же целью И из того же города."""
        return [
            t
            for uid, t in self.teams.items()
            if t["goal_key"] == goal_key and t["city_norm"] == city_norm and uid != exclude_user_id
        ]

    async def seekers_for(
        self, goal_key: str, city_norm: str, exclude_user_id: int
    ) -> list[dict[str, Any]]:
        """Соискатели с той же целью И из того же города."""
        return [
            s
            for uid, s in self.seekers.items()
            if s["goal_key"] == goal_key and s["city_norm"] == city_norm and uid != exclude_user_id
        ]

    # --- просмотренные анкеты ---
    async def mark_seen(self, user_id: int, kind: str, target_id: int) -> None:
        self.seen.setdefault((user_id, kind), set()).add(target_id)
        self.history.setdefault((user_id, kind), []).append(target_id)

    async def undo_seen(self, user_id: int, kind: str) -> int | None:
        """Возвращает последнюю просмотренную анкету обратно в очередь."""
        history = self.history.get((user_id, kind))
        if not history:
            return None
        target_id = history.pop()
        self.seen.get((user_id, kind), set()).discard(target_id)
        return target_id

    async def has_history(self, user_id: int, kind: str) -> bool:
        return bool(self.history.get((user_id, kind)))

    async def get_seen(self, user_id: int, kind: str) -> set[int]:
        return self.seen.get((user_id, kind), set())

    # --- приглашения и отклики ---
    async def add_invite(self, from_id: int, to_id: int, kind: str) -> bool:
        """Возвращает False, если такое приглашение уже было."""
        key = (from_id, to_id, kind)
        if key in self.invites:
            return False
        self.invites.add(key)
        return True

    async def has_invite(self, from_id: int, to_id: int, kind: str) -> bool:
        return (from_id, to_id, kind) in self.invites

    async def reset_activity(self, user_id: int, kind: str) -> None:
        """Только для тестов: сбрасывает просмотры и приглашения, чтобы листать заново."""
        label = "invite" if kind == "s" else "apply"
        self.seen.pop((user_id, kind), None)
        self.history.pop((user_id, kind), None)
        self.invites = {i for i in self.invites if not (i[0] == user_id and i[2] == label)}


store = InMemoryStore()
