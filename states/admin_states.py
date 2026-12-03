from aiogram.fsm.state import State, StatesGroup


class AdminStates(StatesGroup):
    waiting_section_title = State()
    waiting_section_rename = State()
    waiting_section_description = State()
    waiting_section_photo = State()
    waiting_section_bulk_import = State()

    waiting_role_title = State()
    waiting_role_rename = State()
    waiting_role_description = State()
    waiting_role_photo = State()

    waiting_function_title = State()
    waiting_function_rename = State()
    waiting_function_description = State()
    waiting_function_photo = State()

    waiting_onboarding_text = State()
    waiting_onboarding_photo = State()

    waiting_admin_id_add = State()
