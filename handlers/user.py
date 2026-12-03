"""Обучающая часть: онбординг, должности, сервис, политика."""

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message

from database import db
from keyboards import user_kb
from keyboards.callback_data import FuncCB, MainCB, RoleCB, SectionCB
from utils.formatting import format_function, format_role, format_section_item
from utils.msg import edit_or_send, send_card, show_card

router = Router(name="user")

SECTION_TITLES = {"service": "Сервис", "policy": "Политика клуба"}


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    onboarding = await db.get_onboarding()
    await send_card(message, onboarding["text"], onboarding["photo_file_id"], user_kb.main_menu_kb())


@router.callback_query(MainCB.filter(F.action == "root"))
async def cb_main_root(callback: CallbackQuery) -> None:
    onboarding = await db.get_onboarding()
    if onboarding["photo_file_id"]:
        await show_card(callback, onboarding["text"], onboarding["photo_file_id"], user_kb.main_menu_kb())
    else:
        await edit_or_send(callback, onboarding["text"], user_kb.main_menu_kb())
    await callback.answer()


@router.callback_query(MainCB.filter(F.action.in_({"service", "policy"})))
async def cb_open_section(callback: CallbackQuery, callback_data: MainCB) -> None:
    section = callback_data.action
    items = await db.get_section_items(section)
    header = SECTION_TITLES[section]
    text = f"<b>{header}</b>\n\nВыберите пункт:" if items else f"<b>{header}</b>\n\nРаздел пока пуст."
    await edit_or_send(callback, text, user_kb.section_list_kb(section, items))
    await callback.answer()


@router.callback_query(SectionCB.filter(F.action == "list"))
async def cb_section_list(callback: CallbackQuery, callback_data: SectionCB) -> None:
    section = callback_data.section
    items = await db.get_section_items(section)
    header = SECTION_TITLES[section]
    text = f"<b>{header}</b>\n\nВыберите пункт:" if items else f"<b>{header}</b>\n\nРаздел пока пуст."
    await edit_or_send(callback, text, user_kb.section_list_kb(section, items))
    await callback.answer()


@router.callback_query(SectionCB.filter(F.action == "view"))
async def cb_section_view(callback: CallbackQuery, callback_data: SectionCB) -> None:
    item = await db.get_section_item(callback_data.id)
    if item is None:
        await callback.answer("Пункт не найден, возможно он был удалён.", show_alert=True)
        return
    await show_card(callback, format_section_item(item), item["photo_file_id"], user_kb.section_item_kb(callback_data.section))
    await callback.answer()


@router.callback_query(MainCB.filter(F.action == "roles"))
@router.callback_query(RoleCB.filter(F.action == "list"))
async def cb_roles(callback: CallbackQuery) -> None:
    roles = await db.get_roles()
    text = "<b>Должности</b>\n\nВыберите должность:" if roles else "<b>Должности</b>\n\nСписок пока пуст."
    await edit_or_send(callback, text, user_kb.roles_kb(roles))
    await callback.answer()


@router.callback_query(RoleCB.filter(F.action == "open"))
async def cb_role(callback: CallbackQuery, callback_data: RoleCB) -> None:
    role = await db.get_role(callback_data.id)
    if role is None:
        await callback.answer("Должность не найдена.", show_alert=True)
        return
    functions = await db.get_functions(role["id"])
    await show_card(callback, format_role(role, functions), role["photo_file_id"], user_kb.role_kb(role["id"], functions))
    await callback.answer()


@router.callback_query(FuncCB.filter(F.action == "open"))
async def cb_function(callback: CallbackQuery, callback_data: FuncCB) -> None:
    item = await db.get_function(callback_data.id)
    if item is None:
        await callback.answer("Функция не найдена.", show_alert=True)
        return
    role = await db.get_role(item["role_id"])
    title = role["title"] if role else "Должность"
    await show_card(callback, format_function(item, title), item["photo_file_id"], user_kb.function_kb(item["role_id"]))
    await callback.answer()
