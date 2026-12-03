from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from database import db
from handlers.admin import admin_router
from keyboards import admin_kb
from keyboards.callback_data import AdminFuncCB
from states.admin_states import AdminStates
from utils.htmlsafe import esc
from utils.msg import edit_or_send, send_card, show_card

CLEAR_WORDS = {"-", "—", "удалить", "очистить", "нет"}


def _list_title(role_title: str) -> str:
    return f"Функции — {esc(role_title)}\n\nВыберите функцию или добавьте новую:"


def _item_text(item) -> str:
    has_photo = "есть" if item["photo_file_id"] else "нет"
    desc = item["description"] or "(описание не заполнено)"
    return f"<b>{esc(item['title'])}</b>\n\n{desc}\n\n— — —\nФото: {has_photo}"


async def _send_function(message: Message, role_id: int, function_id: int) -> None:
    item = await db.get_function(function_id)
    await send_card(message, _item_text(item), item["photo_file_id"], admin_kb.function_card_kb(role_id, function_id))


@admin_router.callback_query(AdminFuncCB.filter(F.action == "list"))
async def cb_functions(callback: CallbackQuery, callback_data: AdminFuncCB, state: FSMContext) -> None:
    await state.clear()
    role = await db.get_role(callback_data.role_id)
    if role is None:
        await callback.answer("Должность не найдена.", show_alert=True)
        return
    functions = await db.get_functions(role["id"])
    await edit_or_send(callback, _list_title(role["title"]), admin_kb.functions_list_kb(functions, role["id"]))
    await callback.answer()


@admin_router.callback_query(AdminFuncCB.filter(F.action == "open"))
async def cb_function_open(callback: CallbackQuery, callback_data: AdminFuncCB, state: FSMContext) -> None:
    await state.clear()
    item = await db.get_function(callback_data.id)
    if item is None:
        await callback.answer("Функция не найдена.", show_alert=True)
        return
    await show_card(
        callback,
        _item_text(item),
        item["photo_file_id"],
        admin_kb.function_card_kb(item["role_id"], item["id"]),
    )
    await callback.answer()


@admin_router.callback_query(AdminFuncCB.filter(F.action == "add"))
async def cb_function_add(callback: CallbackQuery, callback_data: AdminFuncCB, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_function_title)
    await state.update_data(role_id=callback_data.role_id)
    await edit_or_send(callback, "Введите название функции:", admin_kb.cancel_kb())
    await callback.answer()


@admin_router.callback_query(AdminFuncCB.filter(F.action == "rename"))
async def cb_function_rename(callback: CallbackQuery, callback_data: AdminFuncCB, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_function_rename)
    await state.update_data(role_id=callback_data.role_id, function_id=callback_data.id)
    await edit_or_send(callback, "Введите новое название функции:", admin_kb.cancel_kb())
    await callback.answer()


@admin_router.callback_query(AdminFuncCB.filter(F.action == "edit_desc"))
async def cb_function_desc(callback: CallbackQuery, callback_data: AdminFuncCB, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_function_description)
    await state.update_data(role_id=callback_data.role_id, function_id=callback_data.id)
    await edit_or_send(callback, "Введите текст функции:", admin_kb.cancel_kb())
    await callback.answer()


@admin_router.callback_query(AdminFuncCB.filter(F.action == "edit_photo"))
async def cb_function_photo(callback: CallbackQuery, callback_data: AdminFuncCB, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_function_photo)
    await state.update_data(role_id=callback_data.role_id, function_id=callback_data.id)
    await edit_or_send(
        callback,
        "Пришлите фото функции.\nЧтобы убрать текущее фото — отправьте «-».",
        admin_kb.cancel_kb(),
    )
    await callback.answer()


@admin_router.callback_query(AdminFuncCB.filter(F.action == "delete"))
async def cb_function_delete(callback: CallbackQuery, callback_data: AdminFuncCB) -> None:
    item = await db.get_function(callback_data.id)
    role_id = item["role_id"] if item else callback_data.role_id
    if item:
        await db.delete_function(item["id"])
    role = await db.get_role(role_id)
    functions = await db.get_functions(role_id)
    title = role["title"] if role else "должность"
    await edit_or_send(callback, f"Функция удалена.\n\n{_list_title(title)}", admin_kb.functions_list_kb(functions, role_id))
    await callback.answer("Функция удалена")


@admin_router.message(AdminStates.waiting_function_title)
async def on_function_title(message: Message, state: FSMContext) -> None:
    title = (message.text or "").strip()
    if not title:
        await message.answer("Название не может быть пустым.", reply_markup=admin_kb.cancel_kb())
        return
    data = await state.get_data()
    function_id = await db.add_function(data["role_id"], title)
    await state.clear()
    await message.answer("Функция создана ✅")
    await _send_function(message, data["role_id"], function_id)


@admin_router.message(AdminStates.waiting_function_rename)
async def on_function_rename(message: Message, state: FSMContext) -> None:
    title = (message.text or "").strip()
    if not title:
        await message.answer("Название не может быть пустым.", reply_markup=admin_kb.cancel_kb())
        return
    data = await state.get_data()
    await db.update_function(data["function_id"], title=title)
    await state.clear()
    await message.answer("Название обновлено ✅")
    await _send_function(message, data["role_id"], data["function_id"])


@admin_router.message(AdminStates.waiting_function_description)
async def on_function_description(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    await db.update_function(data["function_id"], description=(message.html_text or message.text or "").strip())
    await state.clear()
    await message.answer("Текст обновлён ✅")
    await _send_function(message, data["role_id"], data["function_id"])


@admin_router.message(AdminStates.waiting_function_photo, F.photo)
async def on_function_photo(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    await db.update_function(data["function_id"], photo_file_id=message.photo[-1].file_id)
    await state.clear()
    await message.answer("Фото обновлено ✅")
    await _send_function(message, data["role_id"], data["function_id"])


@admin_router.message(AdminStates.waiting_function_photo, F.text)
async def on_function_photo_text(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip().lower() not in CLEAR_WORDS:
        await message.answer("Пришлите фото или «-», чтобы убрать текущее.", reply_markup=admin_kb.cancel_kb())
        return
    data = await state.get_data()
    await db.update_function(data["function_id"], photo_file_id=None)
    await state.clear()
    await message.answer("Фото удалено ✅")
    await _send_function(message, data["role_id"], data["function_id"])


@admin_router.message(AdminStates.waiting_function_photo)
async def on_function_photo_other(message: Message) -> None:
    await message.answer("Пришлите фото или «-», чтобы убрать текущее.", reply_markup=admin_kb.cancel_kb())
