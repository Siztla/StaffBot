from aiogram import F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from database import db
from handlers.admin import admin_router
from keyboards import admin_kb
from keyboards.callback_data import AdminAdminsCB, AdminRootCB
from states.admin_states import AdminStates
from utils.msg import edit_or_send

LIST_TITLE = (
    "Администраторы\n\n"
    "Нажмите ID, чтобы убрать доступ. Свой ID можно узнать у @userinfobot."
)


@admin_router.callback_query(AdminRootCB.filter(F.action == "admins"))
@admin_router.callback_query(AdminAdminsCB.filter(F.action == "list"))
async def cb_admins(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    ids = sorted(await db.get_admin_ids())
    await edit_or_send(callback, LIST_TITLE, admin_kb.admins_list_kb(ids))
    await callback.answer()


@admin_router.callback_query(AdminAdminsCB.filter(F.action == "add"))
async def cb_admins_add(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_admin_id_add)
    await edit_or_send(callback, "Пришлите числовой Telegram ID.", admin_kb.cancel_kb())
    await callback.answer()


@admin_router.callback_query(AdminAdminsCB.filter(F.action == "remove"))
async def cb_admins_remove(callback: CallbackQuery, callback_data: AdminAdminsCB) -> None:
    ids = await db.get_admin_ids()
    if len(ids) <= 1:
        await callback.answer("Нельзя удалить последнего администратора.", show_alert=True)
        return
    await db.remove_admin(callback_data.id)
    ids = sorted(await db.get_admin_ids())
    await edit_or_send(callback, "Администратор удалён.", admin_kb.admins_list_kb(ids))
    await callback.answer()


@admin_router.message(AdminStates.waiting_admin_id_add)
async def on_admin_id_add(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer("Нужен числовой Telegram ID.", reply_markup=admin_kb.cancel_kb())
        return
    await db.add_admin(int(raw))
    await state.clear()
    ids = sorted(await db.get_admin_ids())
    await message.answer(f"Пользователь {raw} добавлен ✅", reply_markup=admin_kb.admins_list_kb(ids))
