from aiogram import Router

from utils.filters import IsAdmin

admin_router = Router(name="admin")
admin_router.callback_query.filter(IsAdmin())

from handlers.admin import root  # noqa: E402,F401
from handlers.admin import sections  # noqa: E402,F401
from handlers.admin import roles  # noqa: E402,F401
from handlers.admin import functions  # noqa: E402,F401
from handlers.admin import onboarding  # noqa: E402,F401
from handlers.admin import admins  # noqa: E402,F401
from handlers.admin import backup  # noqa: E402,F401

__all__ = ["admin_router"]
