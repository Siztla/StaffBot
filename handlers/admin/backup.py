import os
from datetime import datetime

from aiogram import F
from aiogram.types import CallbackQuery, FSInputFile

import config
from handlers.admin import admin_router
from keyboards.callback_data import AdminRootCB


@admin_router.callback_query(AdminRootCB.filter(F.action == "backup"))
async def cb_admin_backup(callback: CallbackQuery) -> None:
    if not os.path.exists(config.DB_PATH):
        await callback.answer("Файл базы данных не найден.", show_alert=True)
        return
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    await callback.message.answer_document(
        FSInputFile(config.DB_PATH, filename=f"staffbot_{stamp}.db"),
        caption=f"Резервная копия базы на {stamp}",
    )
    await callback.answer()
