from aiogram.filters.callback_data import CallbackData


class MainCB(CallbackData, prefix="mm"):
    action: str


class SectionCB(CallbackData, prefix="sc"):
    section: str
    action: str
    id: int = 0


class RoleCB(CallbackData, prefix="rl"):
    action: str
    id: int = 0


class FuncCB(CallbackData, prefix="fn"):
    action: str
    role_id: int = 0
    id: int = 0


class AdminRootCB(CallbackData, prefix="ar"):
    action: str


class AdminSectionCB(CallbackData, prefix="asc"):
    section: str
    action: str
    id: int = 0


class AdminRoleCB(CallbackData, prefix="agr"):
    action: str
    id: int = 0


class AdminFuncCB(CallbackData, prefix="af"):
    action: str
    role_id: int = 0
    id: int = 0


class AdminOnboardingCB(CallbackData, prefix="ao"):
    action: str


class AdminAdminsCB(CallbackData, prefix="aa"):
    action: str
    id: int = 0


ADMIN_CANCEL = "admin:cancel"
