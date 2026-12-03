from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboards.callback_data import FuncCB, MainCB, RoleCB, SectionCB

BTN_BACK = "⬅️ Назад"


def main_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Должности", callback_data=MainCB(action="roles"))
    builder.button(text="Сервис", callback_data=MainCB(action="service"))
    builder.button(text="Политика клуба", callback_data=MainCB(action="policy"))
    builder.adjust(1)
    return builder.as_markup()


def section_list_kb(section: str, items) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in items:
        builder.button(
            text=item["title"][:60],
            callback_data=SectionCB(section=section, action="view", id=item["id"]),
        )
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=MainCB(action="root").pack()))
    return builder.as_markup()


def section_item_kb(section: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=BTN_BACK, callback_data=SectionCB(section=section, action="list"))
    return builder.as_markup()


def roles_kb(roles) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for role in roles:
        builder.button(text=role["title"][:60], callback_data=RoleCB(action="open", id=role["id"]))
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text=BTN_BACK, callback_data=MainCB(action="root").pack()))
    return builder.as_markup()


def role_kb(role_id: int, functions) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in functions:
        builder.button(
            text=item["title"][:60],
            callback_data=FuncCB(action="open", role_id=role_id, id=item["id"]),
        )
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="К должностям", callback_data=RoleCB(action="list").pack()))
    return builder.as_markup()


def function_kb(role_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="К должности", callback_data=RoleCB(action="open", id=role_id))
    return builder.as_markup()
