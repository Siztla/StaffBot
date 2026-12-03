from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboards.callback_data import (
    ADMIN_CANCEL,
    AdminAdminsCB,
    AdminFuncCB,
    AdminOnboardingCB,
    AdminRoleCB,
    AdminRootCB,
    AdminSectionCB,
)

BACK = "⬅️ Назад"


def cancel_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="❌ Отмена", callback_data=ADMIN_CANCEL))
    return builder.as_markup()


def admin_root_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Должности", callback_data=AdminRootCB(action="roles"))
    builder.button(text="Сервис", callback_data=AdminRootCB(action="service"))
    builder.button(text="Политика", callback_data=AdminRootCB(action="policy"))
    builder.button(text="Онбординг", callback_data=AdminRootCB(action="onboarding"))
    builder.button(text="Администраторы", callback_data=AdminRootCB(action="admins"))
    builder.button(text="Резервная копия базы", callback_data=AdminRootCB(action="backup"))
    builder.button(text="Выйти из админки", callback_data=AdminRootCB(action="exit"))
    builder.adjust(1)
    return builder.as_markup()


def section_list_kb(section: str, items) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in items:
        builder.button(
            text=item["title"][:60],
            callback_data=AdminSectionCB(section=section, action="open", id=item["id"]),
        )
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="➕ Добавить пункт", callback_data=AdminSectionCB(section=section, action="add").pack()))
    builder.row(InlineKeyboardButton(text="📥 Массовый импорт", callback_data=AdminSectionCB(section=section, action="bulk_import").pack()))
    builder.row(InlineKeyboardButton(text=BACK, callback_data=AdminRootCB(action="root").pack()))
    return builder.as_markup()


def section_item_kb(section: str, item_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Название", callback_data=AdminSectionCB(section=section, action="rename", id=item_id))
    builder.button(text="Текст", callback_data=AdminSectionCB(section=section, action="edit_desc", id=item_id))
    builder.button(text="Фото", callback_data=AdminSectionCB(section=section, action="edit_photo", id=item_id))
    builder.button(text="Удалить", callback_data=AdminSectionCB(section=section, action="delete", id=item_id))
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text=BACK, callback_data=AdminSectionCB(section=section, action="list").pack()))
    return builder.as_markup()


def roles_list_kb(roles) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for role in roles:
        builder.button(text=role["title"][:60], callback_data=AdminRoleCB(action="open", id=role["id"]))
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="➕ Добавить должность", callback_data=AdminRoleCB(action="add").pack()))
    builder.row(InlineKeyboardButton(text=BACK, callback_data=AdminRootCB(action="root").pack()))
    return builder.as_markup()


def role_card_kb(role_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Функции", callback_data=AdminFuncCB(action="list", role_id=role_id))
    builder.button(text="Название", callback_data=AdminRoleCB(action="rename", id=role_id))
    builder.button(text="Описание", callback_data=AdminRoleCB(action="edit_desc", id=role_id))
    builder.button(text="Фото", callback_data=AdminRoleCB(action="edit_photo", id=role_id))
    builder.button(text="Удалить должность", callback_data=AdminRoleCB(action="delete", id=role_id))
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text=BACK, callback_data=AdminRoleCB(action="list").pack()))
    return builder.as_markup()


def functions_list_kb(functions, role_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in functions:
        builder.button(
            text=item["title"][:60],
            callback_data=AdminFuncCB(action="open", role_id=role_id, id=item["id"]),
        )
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="➕ Добавить функцию", callback_data=AdminFuncCB(action="add", role_id=role_id).pack()))
    builder.row(InlineKeyboardButton(text=BACK, callback_data=AdminRoleCB(action="open", id=role_id).pack()))
    return builder.as_markup()


def function_card_kb(role_id: int, function_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Название", callback_data=AdminFuncCB(action="rename", role_id=role_id, id=function_id))
    builder.button(text="Текст", callback_data=AdminFuncCB(action="edit_desc", role_id=role_id, id=function_id))
    builder.button(text="Фото", callback_data=AdminFuncCB(action="edit_photo", role_id=role_id, id=function_id))
    builder.button(text="Удалить", callback_data=AdminFuncCB(action="delete", role_id=role_id, id=function_id))
    builder.adjust(2)
    builder.row(InlineKeyboardButton(text=BACK, callback_data=AdminFuncCB(action="list", role_id=role_id).pack()))
    return builder.as_markup()


def onboarding_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Изменить текст", callback_data=AdminOnboardingCB(action="edit_text"))
    builder.button(text="Изменить фото", callback_data=AdminOnboardingCB(action="edit_photo"))
    builder.button(text=BACK, callback_data=AdminRootCB(action="root"))
    builder.adjust(1)
    return builder.as_markup()


def admins_list_kb(admin_ids: list[int]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for admin_id in admin_ids:
        builder.button(text=f"Убрать {admin_id}", callback_data=AdminAdminsCB(action="remove", id=admin_id))
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="➕ Добавить по ID", callback_data=AdminAdminsCB(action="add").pack()))
    builder.row(InlineKeyboardButton(text=BACK, callback_data=AdminRootCB(action="root").pack()))
    return builder.as_markup()
