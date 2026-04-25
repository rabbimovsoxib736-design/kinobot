import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery

from database.db import db
from utils.subscription import check_user_subscribed
from keyboards.user_kb import user_main_kb, join_channel_kb
from utils.misc import is_valid_code

logger = logging.getLogger(__name__)
router = Router()


# =========================
# 🎬 KINO OLISH
# =========================
@router.message(F.text == "🎬 Kino olish")
async def kino_olish(message: Message):
    await message.answer(
        "🔑 Kino kodini yuboring\n\n"
        "Masalan: <code>A123</code>",
        parse_mode="HTML"
    )


# =========================
# ℹ️ YORDAM
# =========================
@router.message(F.text == "ℹ️ Yordam")
async def yordam(message: Message):
    await message.answer(
        "📌 <b>Qanday ishlaydi?</b>\n\n"
        "1️⃣ Sizga kod beriladi\n"
        "2️⃣ Shu kodni botga yozasiz\n"
        "3️⃣ Kino chiqadi 🎬\n\n"
        "🔑 Masalan: <code>A123</code>",
        parse_mode="HTML"
    )


# =========================
# 🔥 TOP KINOLAR
# =========================
@router.message(F.text == "🔥 Top kinolar")
async def top_kinolar(message: Message):
    await message.answer("🔥 Top kinolar tez orada qo‘shiladi")


# =========================
# 📊 STATISTIKA
# =========================
@router.message(F.text == "📊 Statistika")
async def statistika(message: Message):
    try:
        users = await db.get_users_count()
        movies = len(await db.get_all_movies())

        await message.answer(
            f"📊 <b>Statistika</b>\n\n"
            f"👥 Foydalanuvchilar: {users}\n"
            f"🎬 Kinolar soni: {movies}",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Statistika error: {e}")
        await message.answer("❌ Statistika olishda xatolik")


# =========================
# 🔑 KOD ORQALI KINO OLISH
# =========================
@router.message(F.text)
async def get_movie_by_code(message: Message, bot: Bot):
    text = message.text.strip()
    user_id = message.from_user.id

    # =========================
    # VALIDATION
    # =========================
    if not is_valid_code(text):
        return  # fallback ushlab oladi

    code = text.upper()

    # =========================
    # SUBSCRIPTION CHECK
    # =========================
    try:
        is_subscribed = await check_user_subscribed(bot, user_id)
    except Exception as e:
        logger.error(f"Subscription error: {e}")
        return await message.answer("❌ Server xatosi")

    if not is_subscribed:
        return await message.answer(
            "📢 Avval kanalga obuna bo‘ling!",
            reply_markup=join_channel_kb()
        )

    # =========================
    # GET MOVIE
    # =========================
    try:
        movie = await db.get_movie(code)
    except Exception as e:
        logger.error(f"DB error: {e}")
        return await message.answer("❌ Server xatosi")

    if not movie:
        return await message.answer(
            "❌ Bunday kod topilmadi!\n\n"
            "🔁 Kodni tekshirib qayta yuboring"
        )

    file_id = movie["file_id"]

    # =========================
    # SEND MOVIE (SAFE)
    # =========================
    try:
        await message.answer_video(
            video=file_id,
            caption=(
                "🎬 <b>Kino topildi!</b>\n"
                f"🔑 Kod: <code>{code}</code>"
            ),
            parse_mode="HTML"
        )
        logger.info(f"Movie sent: {code} -> {user_id}")

    except Exception:
        try:
            await message.answer_document(
                document=file_id,
                caption=(
                    "🎬 <b>Kino topildi!</b>\n"
                    f"🔑 Kod: <code>{code}</code>"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Send error: {e}")
            await message.answer("❌ Kino yuborib bo‘lmadi")


# =========================
# ❌ FALLBACK
# =========================
@router.message()
async def fallback(message: Message):
    await message.answer(
        "❌ Noto‘g‘ri buyruq!\n\n"
        "🔑 Kino kodi yuboring (A123)\n"
        "yoki menyudan foydalaning 👇",
        reply_markup=user_main_kb()
    )


# =========================
# ✅ SUBSCRIPTION CHECK BUTTON
# =========================
@router.callback_query(F.data == "check_sub")
async def check_sub(callback: CallbackQuery, bot: Bot):
    user_id = callback.from_user.id

    try:
        is_subscribed = await check_user_subscribed(bot, user_id)
    except Exception as e:
        logger.error(f"Check sub error: {e}")
        return await callback.answer("❌ Xatolik", show_alert=True)

    if is_subscribed:
        await callback.message.edit_text(
            "✅ Obuna tasdiqlandi!\n\n🔑 Endi kod yuboring"
        )
        await callback.message.answer(
            "🎬 Menyu 👇",
            reply_markup=user_main_kb()
        )
    else:
        await callback.answer(
            "❌ Hali obuna bo‘lmagansiz!",
            show_alert=True
        )