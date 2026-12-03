"""Карточки StaffBot. Заголовок экранируется, текст пункта хранится как HTML."""

from utils.htmlsafe import esc


def format_section_item(item) -> str:
    title = esc(item["title"])
    description = item["description"] or "Описание пока не добавлено."
    return f"<b>{title}</b>\n\n{description}"


def format_role(role, functions) -> str:
    lines = [f"<b>{esc(role['title'])}</b>", "", role["description"] or "Описание пока не добавлено."]
    if functions:
        lines.extend(["", "<b>Функции</b>"])
        lines.extend(f"{index}. {esc(item['title'])}" for index, item in enumerate(functions, 1))
        lines.append("\nОткройте функцию, чтобы прочитать, как её выполнять.")
    return "\n".join(lines)


def format_function(item, role_title: str) -> str:
    body = item["description"] or "Описание пока не добавлено."
    return f"<b>{esc(item['title'])}</b>\n<i>{esc(role_title)}</i>\n\n{body}"
