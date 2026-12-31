"""FSM-состояния анкет."""

from aiogram.fsm.state import State, StatesGroup


class SeekerForm(StatesGroup):
    goal = State()
    full_name = State()
    telegram = State()
    photo = State()
    age = State()
    city = State()
    university = State()
    level = State()
    languages = State()
    languages_custom = State()
    topics = State()
    topics_custom = State()
    achievements = State()
    confirm = State()


class RecruiterForm(StatesGroup):
    goal = State()
    team_name = State()
    photo = State()
    members_count = State()
    member_name = State()
    member_city = State()
    member_age = State()
    member_strengths = State()
    need_count = State()
    looking_for = State()
    contact = State()
    confirm = State()
