import logging
from aiogram import Router, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart

from config import ADMINS
from database.db import db
from keyboards.user_kb import user_main_kb, join_channel_kb
from keyboards.admin_kb import admin_main_kb
from utils.subscription import check_user_subscribed

logger = logging.getLogger(__name__)
router = Router()


# =========================
# START COMMAND
# =========================
@router.message(CommandStart())
async def start_handler(message: Message, bot: Bot):
    user_id = message.from_user.id
    full_name = message.from_user.full_name

    # =========================
    # SAVE USER
    # =========================
    try:
        await db.add_user(user_id)
    except Exception as e:
        logger.error(f"User save error: {e}")

    # =========================
    # SUBSCRIPTION CHECK
    # =========================
    try:
        is_subscribed = await check_user_subscribed(bot, user_id)
    except Exception as e:
        logger.error(f"Subscription error: {e}")
        return await message.answer("❌ Xatolik yuz berdi")

    if not is_subscribed:
        return await message.answer(
            "📢 Kanalga obuna bo‘ling!",
            reply_markup=join_channel_kb()
        )

    # =========================
    # 🔥 ADMIN PANEL
    # =========================
    if user_id in ADMINS:
        await message.answer(
            f"👑 Salom admin, <b>{full_name}</b>!",
            reply_markup=admin_main_kb(),
            parse_mode="HTML"
        )
        logger.info(f"Admin started: {user_id}")
        return

    # =========================
    # USER PANEL
    # =========================
    text = (
        f"👋 Salom, <b>{full_name}</b>!\n\n"
        "🎬 Kino botga xush kelibsiz!\n\n"
        "📌 Kod yuboring (masalan: A123)"
    )

    await message.answer(
        text,
        reply_markup=user_main_kb(),
        parse_mode="HTML"
    )

    logger.info(f"User started: {user_id}")