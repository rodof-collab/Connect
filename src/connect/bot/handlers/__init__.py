"""Роутеры бота. Порядок важен: fallback должен быть последним."""

from aiogram import Router

from connect.bot.handlers import fallback, start

routers: list[Router] = [
    start.router,
    fallback.router,
]
