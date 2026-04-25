from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from config import CHANNEL_USERNAME, BOT_USERNAME


# =========================
# CALLBACK CONSTANTS
# =========================
class CB:
    HELP = "help"
    BACK = "back"
    TOP = "top"
    CHECK_SUB = "check_sub"


def cb(action: str, value: str = "") -> str:
    return f"{action}:{value}" if value else action


# =========================
# MAIN USER MENU
# =========================
def user_main_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="🎬 Kino olish"),
                KeyboardButton(text="ℹ️ Yordam")
            ],
            [
                KeyboardButton(text="🔥 Top kinolar"),
                KeyboardButton(text="📊 Statistika")
            ]
        ],
        resize_keyboard=True,
        input_field_placeholder="🔑 Kodni kiriting..."
    )


# =========================
# HELP INLINE (UPGRADED)
# =========================
def help_inline_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📌 Qanday ishlaydi?",
                    callback_data=CB.HELP
                )
            ],
            [
                InlineKeyboardButton(
                    text="📞 Admin bilan aloqa",
                    url=f"https://t.me/{BOT_USERNAME}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Ortga",
                    callback_data=CB.BACK
                )
            ]
        ]
    )


# =========================
# BACK BUTTON (REUSABLE)
# =========================
def back_to_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⬅️ Menyuga qaytish",
                    callback_data=CB.BACK
                )
            ]
        ]
    )


# =========================
# TOP MOVIES
# =========================
def top_movies_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔥 Eng mashhurlar",
                    callback_data=CB.TOP
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Ortga",
                    callback_data=CB.BACK
                )
            ]
        ]
    )


# =========================
# FORCE JOIN (SAFE)
# =========================
def join_channel_kb() -> InlineKeyboardMarkup:
    channel = CHANNEL_USERNAME.replace("@", "")

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📢 Kanalga obuna bo‘lish",
                    url=f"https://t.me/{channel}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="✅ Tekshirish",
                    callback_data=CB.CHECK_SUB
                )
            ]
        ]
    )


# =========================
# SHARE BUTTON (PRO VERSION)
# =========================
def share_kb(ref_code: str = None) -> InlineKeyboardMarkup:
    """
    Agar referral bo‘lsa linkga qo‘shiladi
    """
    if ref_code:
        link = f"https://t.me/{BOT_USERNAME}?start={ref_code}"
    else:
        link = f"https://t.me/{BOT_USERNAME}"

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📤 Do‘stlarga ulashish",
                    url=f"https://t.me/share/url?url={link}&text=🎬 Eng zo‘r kino bot!"
                )
            ]
        ]
    )