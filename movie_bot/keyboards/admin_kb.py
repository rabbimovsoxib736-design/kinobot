from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

# =========================
# CALLBACK CONSTANTS
# =========================
class CB:
    DELETE = "del"
    CONFIRM_DELETE = "del_c"
    CANCEL_DELETE = "del_x"
    PAGE = "pg"
    BACK = "back"
    CANCEL = "cancel"
    NOOP = "noop"


def cb(action: str, value: str = "") -> str:
    return f"{action}:{value}" if value else action


# =========================
# ADMIN MAIN MENU (REPLY)
# =========================
def admin_main_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="Kino qo‘shish"),
                KeyboardButton(text="Kinolar")
            ],
            [
                KeyboardButton(text="O‘chirish"),
                KeyboardButton(text="Statistika")
            ],
            [
                KeyboardButton(text="Bekor qilish")
            ]
        ],
        resize_keyboard=True,
        input_field_placeholder="Admin menyu 👇"
    )


# =========================
# DELETE BUTTON (INLINE)
# =========================
def delete_movie_inline_kb(code: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🗑 O‘chirish",
                    callback_data=cb(CB.DELETE, code)
                )
            ]
        ]
    )


# =========================
# CONFIRM DELETE
# =========================
def confirm_delete_kb(code: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Ha",
                    callback_data=cb(CB.CONFIRM_DELETE, code)
                ),
                InlineKeyboardButton(
                    text="❌ Yo‘q",
                    callback_data=CB.CANCEL_DELETE
                )
            ]
        ]
    )


# =========================
# CANCEL INLINE
# =========================
def cancel_inline_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="❌ Bekor qilish",
                    callback_data=CB.CANCEL
                )
            ]
        ]
    )


# =========================
# PAGINATION (ADVANCED)
# =========================
def movies_pagination_kb(page: int, total_pages: int) -> InlineKeyboardMarkup:
    buttons = []

    nav_row = []

    # PREV
    if page > 1:
        nav_row.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=cb(CB.PAGE, str(page - 1))
            )
        )

    # CURRENT PAGE
    nav_row.append(
        InlineKeyboardButton(
            text=f"{page}/{total_pages}",
            callback_data=CB.NOOP
        )
    )

    # NEXT
    if page < total_pages:
        nav_row.append(
            InlineKeyboardButton(
                text="➡️",
                callback_data=cb(CB.PAGE, str(page + 1))
            )
        )

    buttons.append(nav_row)

    # BACK
    buttons.append([
        InlineKeyboardButton(
            text="⬅️ Ortga",
            callback_data=CB.BACK
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


# =========================
# BACK BUTTON
# =========================
def back_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⬅️ Ortga",
                    callback_data=CB.BACK
                )
            ]
        ]
    )