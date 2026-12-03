from database import db


async def is_admin(user_id: int) -> bool:
    return user_id in await db.get_admin_ids()
