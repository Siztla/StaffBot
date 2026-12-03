from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from database import db
from handlers.admin import admin_router
from keyboards import admin_kb
from keyboards.callback_data import AdminRoleCB, AdminRootCB
from states.admin_states import AdminStates
from utils.htmlsafe import esc
from utils.msg import edit_or_send, send_card, show_card

CLEAR_WORDS = {"-", "—", "удалить", "очистить", "нет"}
LIST_TITLE = "Должности — управление\n\nВыберите должность или добавьте новую:"


def _role_text(role) -> str:
    has_photo = "есть" if role["photo_file_id"] else "нет"
    desc = role["description"] or "(описание не заполнено)"
    return f"<b>{esc(role['title'])}</b>\n\n{desc}\n\n— — —\nФото: {has_photo}"


async def _send_role(message: Message, role_id: int) -> None:
    role = await db.get_role(role_id)
    await send_card(message, _role_text(role), role["photo_file_id"], admin_kb.role_card_kb(role_id))


@admin_router.callback_query(AdminRootCB.filter(F.action == "roles"))
@admin_router.callback_query(AdminRoleCB.filter(F.action == "list"))
async def cb_roles_list(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    roles = await db.get_roles()
    await edit_or_send(callback, LIST_TITLE, admin_kb.roles_list_kb(roles))
    await callback.answer()


@admin_router.callback_query(AdminRoleCB.filter(F.action == "open"))
async def cb_role_open(callback: CallbackQuery, callback_data: AdminRoleCB, state: FSMContext) -> None:
    await state.clear()
    role = await db.get_role(callback_data.id)
    if role is None:
        await callback.answer("Должность не найдена.", show_alert=True)
        return
    await show_card(callback, _role_text(role), role["photo_file_id"], admin_kb.role_card_kb(role["id"]))
    await callback.answer()


@admin_router.callback_query(AdminRoleCB.filter(F.action == "add"))
async def cb_role_add(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_role_title)
    await edit_or_send(callback, "Введите название должности:", admin_kb.cancel_kb())
    await callback.answer()


@admin_router.callback_query(AdminRoleCB.filter(F.action == "rename"))
async def cb_role_rename(callback: CallbackQuery, callback_data: AdminRoleCB, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_role_rename)
    await state.update_data(role_id=callback_data.id)
    await edit_or_send(callback, "Введите новое название должности:", admin_kb.cancel_kb())
    await callback.answer()


@admin_router.callback_query(AdminRoleCB.filter(F.action == "edit_desc"))
async def cb_role_desc(callback: CallbackQuery, callback_data: AdminRoleCB, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_role_description)
    await state.update_data(role_id=callback_data.id)
    await edit_or_send(callback, "Введите описание должности:", admin_kb.cancel_kb())
    await callback.answer()


@admin_router.callback_query(AdminRoleCB.filter(F.action == "edit_photo"))
async def cb_role_photo(callback: CallbackQuery, callback_data: AdminRoleCB, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_role_photo)
    await state.update_data(role_id=callback_data.id)
    await edit_or_send(
        callback,
        "Пришлите фото должности.\nЧтобы убрать текущее фото — отправьте «-».",
        admin_kb.cancel_kb(),
    )
    await callback.answer()


@admin_router.callback_query(AdminRoleCB.filter(F.action == "delete"))
async def cb_role_delete(callback: CallbackQuery, callback_data: AdminRoleCB) -> None:
    await db.delete_role(callback_data.id)
    roles = await db.get_roles()
    await edit_or_send(callback, f"Должность удалена.\n\n{LIST_TITLE}", admin_kb.roles_list_kb(roles))
    await callback.answer("Должность удалена")


@admin_router.message(AdminStates.waiting_role_title)
async def on_role_title(message: Message, state: FSMContext) -> None:
    title = (message.text or "").strip()
    if not title:
        await message.answer("Название не может быть пустым.", reply_markup=admin_kb.cancel_kb())
        return
    role_id = await db.add_role(title)
    await state.clear()
    await message.answer("Должность создана ✅")
    await _send_role(message, role_id)


@admin_router.message(AdminStates.waiting_role_rename)
async def on_role_rename(message: Message, state: FSMContext) -> None:
    title = (message.text or "").strip()
    if not title:
        await message.answer("Название не может быть пустым.", reply_markup=admin_kb.cancel_kb())
        return
    data = await state.get_data()
    await db.update_role(data["role_id"], title=title)
    await state.clear()
    await message.answer("Название обновлено ✅")
    await _send_role(message, data["role_id"])


@admin_router.message(AdminStates.waiting_role_description)
async def on_role_description(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    await db.update_role(data["role_id"], description=(message.html_text or message.text or "").strip())
    await state.clear()
    await message.answer("Описание обновлено ✅")
    await _send_role(message, data["role_id"])


@admin_router.message(AdminStates.waiting_role_photo, F.photo)
async def on_role_photo(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    await db.update_role(data["role_id"], photo_file_id=message.photo[-1].file_id)
    await state.clear()
    await message.answer("Фото обновлено ✅")
    await _send_role(message, data["role_id"])


@admin_router.message(AdminStates.waiting_role_photo, F.text)
async def on_role_photo_text(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip().lower() not in CLEAR_WORDS:
        await message.answer("Пришлите фото или «-», чтобы убрать текущее.", reply_markup=admin_kb.cancel_kb())
        return
    data = await state.get_data()
    await db.update_role(data["role_id"], photo_file_id=None)
    await state.clear()
    await message.answer("Фото удалено ✅")
    await _send_role(message, data["role_id"])


@admin_router.message(AdminStates.waiting_role_photo)
async def on_role_photo_other(message: Message) -> None:
    await message.answer("Пришлите фото или «-», чтобы убрать текущее.", reply_markup=admin_kb.cancel_kb())
