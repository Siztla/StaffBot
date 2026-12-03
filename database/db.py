"""SQLite StaffBot. Слой как у учебного бота: онбординг, разделы, дерево, админы."""

import os
import time
from typing import Optional

import aiosqlite

import config
from database.hall_service import HALL_SERVICE
from utils.htmlsafe import esc

SECTIONS = ("service", "policy")


def _now() -> int:
    return int(time.time())


async def get_conn() -> aiosqlite.Connection:
    folder = os.path.dirname(config.DB_PATH)
    if folder:
        os.makedirs(folder, exist_ok=True)
    conn = await aiosqlite.connect(config.DB_PATH)
    await conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = aiosqlite.Row
    return conn


def _one(row) -> Optional[dict]:
    return dict(row) if row else None


async def init_db() -> None:
    conn = await get_conn()
    try:
        await conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS onboarding (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                text TEXT NOT NULL,
                photo_file_id TEXT
            );
            CREATE TABLE IF NOT EXISTS section_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                section TEXT NOT NULL CHECK (section IN ('service', 'policy')),
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                photo_file_id TEXT,
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS roles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                photo_file_id TEXT,
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS role_functions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role_id INTEGER NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                photo_file_id TEXT,
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS admins (
                user_id INTEGER PRIMARY KEY,
                added_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
            )
        await _migrate(conn)
        cur = await conn.execute("SELECT COUNT(*) AS c FROM onboarding")
        if (await cur.fetchone())["c"] == 0:
            await conn.execute(
                "INSERT INTO onboarding (id, text, photo_file_id) VALUES (1, ?, NULL)",
                (
                    "Добро пожаловать в команду PokerSpot.\n\n"
                    "Дальше — должности и функции, стандарты сервиса и политика клуба.",
                ),
            )
        for admin_id in config.ADMIN_IDS:
            await conn.execute(
                "INSERT OR IGNORE INTO admins (user_id, added_at) VALUES (?, ?)",
                (admin_id, _now()),
            )
        cur = await conn.execute("SELECT value FROM meta WHERE key = 'seed_v1'")
        if await cur.fetchone() is None:
            cur = await conn.execute("SELECT COUNT(*) AS c FROM roles")
            if (await cur.fetchone())["c"] == 0:
                await _seed(conn)
            await conn.execute(
                "INSERT INTO meta (key, value) VALUES ('seed_v1', 'done') "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value"
            )
        await conn.commit()
    finally:
        await conn.close()


async def _migrate(conn: aiosqlite.Connection) -> None:
    """Старая плоская база: статьи в articles, у функций нет фото."""
    cur = await conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'articles'"
    )
    if await cur.fetchone():
        cur = await conn.execute("SELECT COUNT(*) AS c FROM section_items")
        if (await cur.fetchone())["c"] == 0:
            await conn.execute(
                """
                INSERT INTO section_items
                    (section, title, description, photo_file_id, sort_order, created_at)
                SELECT section, title, body, photo_file_id, sort_order, created_at
                FROM articles
                """
            )
        await conn.execute("DROP TABLE articles")
    cur = await conn.execute("PRAGMA table_info(role_functions)")
    columns = {row["name"] for row in await cur.fetchall()}
    if "photo_file_id" not in columns:
        await conn.execute("ALTER TABLE role_functions ADD COLUMN photo_file_id TEXT")


async def _seed(conn: aiosqlite.Connection) -> None:
    draft = esc(
        "Черновик PokerSpot. Замените текст в админ-панели на утверждённый материал клуба."
    )
    roles = [
        (
            "Администратор клуба",
            "Ведёт смену и отвечает за соблюдение политики PokerSpot.",
            [
                ("Открытие смены", "Проверяет зал и кассу до прихода гостей."),
                ("Контроль сервиса", "Следит, чтобы стандарты сервиса держались всю смену."),
                ("Закрытие смены", "Принимает кассу и передаёт смену."),
            ],
        ),
        (
            "Сотрудник зала",
            "Встречает гостя и ведёт его по визиту.",
            [
                ("Встреча гостя", "Приветствует и провожает к месту."),
                ("Сопровождение", "Остаётся на связи с гостем во время визита."),
                ("Сложный вопрос", "Если вопрос вне функций — зовёт администратора."),
            ],
        ),
        (
            "Кассир",
            "Принимает оплаты и сдаёт кассовую смену.",
            [
                ("Приём оплаты", "Проводит оплату и называет сумму гостю."),
                ("Сверка наличных", "Сверяет наличные с отчётом смены."),
                ("Отчёт смены", "Передаёт цифры в кассовый учёт."),
            ],
        ),
    ]
    now = _now()
    for index, (title, description, functions) in enumerate(roles):
        cur = await conn.execute(
            "INSERT INTO roles (title, description, sort_order, created_at) VALUES (?, ?, ?, ?)",
            (title, esc(description) + "\n\n" + draft, index, now),
        )
        role_id = cur.lastrowid
        for fn_index, (fn_title, fn_body) in enumerate(functions):
            await conn.execute(
                """
                INSERT INTO role_functions (role_id, title, description, sort_order, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (role_id, fn_title, esc(fn_body) + "\n\n" + draft, fn_index, now),
            )
    for index, (title, description) in enumerate(HALL_SERVICE):
        await conn.execute(
            """
            INSERT INTO section_items (section, title, description, sort_order, created_at)
            VALUES ('service', ?, ?, ?, ?)
            """,
            (title, description, index, now),
        )
    policies = [
        ("Правила для сотрудников", "Что в клубе обязательно и что запрещено."),
        ("Оплаты и отсрочки", "Как оформляется документ на оплату. Учёт ведёт DNBot."),
        ("Кассовая дисциплина", "Как закрывается смена. Учёт ведёт CashACC."),
    ]
    for index, (title, body) in enumerate(policies):
        await conn.execute(
            """
            INSERT INTO section_items (section, title, description, sort_order, created_at)
            VALUES ('policy', ?, ?, ?, ?)
            """,
            (title, esc(body) + "\n\n" + draft, index, now),
        )


async def get_onboarding() -> dict:
    conn = await get_conn()
    try:
        cur = await conn.execute("SELECT text, photo_file_id FROM onboarding WHERE id = 1")
        return _one(await cur.fetchone())
    finally:
        await conn.close()


async def update_onboarding(**fields) -> None:
    await _update("onboarding", 1, {"text", "photo_file_id"}, fields)


async def get_section_items(section: str) -> list[dict]:
    return await _list(
        "SELECT * FROM section_items WHERE section = ? ORDER BY sort_order, id",
        (section,),
    )


async def get_section_item(item_id: int) -> Optional[dict]:
    return await _get("SELECT * FROM section_items WHERE id = ?", (item_id,))


async def add_section_item(section: str, title: str, description: str = "") -> int:
    if section not in SECTIONS:
        raise ValueError(section)
    conn = await get_conn()
    try:
        cur = await conn.execute(
            "SELECT COALESCE(MAX(sort_order), -1) AS m FROM section_items WHERE section = ?",
            (section,),
        )
        sort_order = (await cur.fetchone())["m"] + 1
        cur = await conn.execute(
            """
            INSERT INTO section_items (section, title, description, sort_order, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (section, title, description, sort_order, _now()),
        )
        await conn.commit()
        return cur.lastrowid
    finally:
        await conn.close()


async def update_section_item(item_id: int, **fields) -> None:
    await _update("section_items", item_id, {"title", "description", "photo_file_id"}, fields)


async def delete_section_item(item_id: int) -> None:
    await _delete("section_items", item_id)


async def get_roles() -> list[dict]:
    return await _list("SELECT * FROM roles ORDER BY sort_order, id")


async def get_role(role_id: int) -> Optional[dict]:
    return await _get("SELECT * FROM roles WHERE id = ?", (role_id,))


async def add_role(title: str, description: str = "") -> int:
    conn = await get_conn()
    try:
        cur = await conn.execute("SELECT COALESCE(MAX(sort_order), -1) AS m FROM roles")
        sort_order = (await cur.fetchone())["m"] + 1
        cur = await conn.execute(
            "INSERT INTO roles (title, description, sort_order, created_at) VALUES (?, ?, ?, ?)",
            (title, description, sort_order, _now()),
        )
        await conn.commit()
        return cur.lastrowid
    finally:
        await conn.close()


async def update_role(role_id: int, **fields) -> None:
    await _update("roles", role_id, {"title", "description", "photo_file_id"}, fields)


async def delete_role(role_id: int) -> None:
    await _delete("roles", role_id)


async def get_functions(role_id: int) -> list[dict]:
    return await _list(
        "SELECT * FROM role_functions WHERE role_id = ? ORDER BY sort_order, id",
        (role_id,),
    )


async def get_function(function_id: int) -> Optional[dict]:
    return await _get("SELECT * FROM role_functions WHERE id = ?", (function_id,))


async def add_function(role_id: int, title: str, description: str = "") -> int:
    conn = await get_conn()
    try:
        cur = await conn.execute(
            "SELECT COALESCE(MAX(sort_order), -1) AS m FROM role_functions WHERE role_id = ?",
            (role_id,),
        )
        sort_order = (await cur.fetchone())["m"] + 1
        cur = await conn.execute(
            """
            INSERT INTO role_functions (role_id, title, description, sort_order, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (role_id, title, description, sort_order, _now()),
        )
        await conn.commit()
        return cur.lastrowid
    finally:
        await conn.close()


async def update_function(function_id: int, **fields) -> None:
    await _update("role_functions", function_id, {"title", "description", "photo_file_id"}, fields)


async def delete_function(function_id: int) -> None:
    await _delete("role_functions", function_id)


async def get_admin_ids() -> set[int]:
    conn = await get_conn()
    try:
        cur = await conn.execute("SELECT user_id FROM admins")
        return {row["user_id"] for row in await cur.fetchall()}
    finally:
        await conn.close()


async def add_admin(user_id: int) -> None:
    conn = await get_conn()
    try:
        await conn.execute(
            "INSERT OR IGNORE INTO admins (user_id, added_at) VALUES (?, ?)",
            (user_id, _now()),
        )
        await conn.commit()
    finally:
        await conn.close()


async def remove_admin(user_id: int) -> None:
    conn = await get_conn()
    try:
        await conn.execute("DELETE FROM admins WHERE user_id = ?", (user_id,))
        await conn.commit()
    finally:
        await conn.close()


async def _list(query: str, args: tuple = ()) -> list[dict]:
    conn = await get_conn()
    try:
        cur = await conn.execute(query, args)
        return [dict(row) for row in await cur.fetchall()]
    finally:
        await conn.close()


async def _get(query: str, args: tuple) -> Optional[dict]:
    conn = await get_conn()
    try:
        cur = await conn.execute(query, args)
        return _one(await cur.fetchone())
    finally:
        await conn.close()


async def _update(table: str, row_id: int, allowed: set[str], fields: dict) -> None:
    keys = [key for key in fields if key in allowed]
    if not keys:
        return
    sets = ", ".join(f"{key} = ?" for key in keys)
    values = [fields[key] for key in keys]
    conn = await get_conn()
    try:
        await conn.execute(f"UPDATE {table} SET {sets} WHERE id = ?", (*values, row_id))
        await conn.commit()
    finally:
        await conn.close()


async def _delete(table: str, row_id: int) -> None:
    conn = await get_conn()
    try:
        await conn.execute(f"DELETE FROM {table} WHERE id = ?", (row_id,))
        await conn.commit()
    finally:
        await conn.close()
