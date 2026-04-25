import logging
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command, CommandObject
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from config import ADMINS
from database.db import db
from keyboards.admin_kb import admin_main_kb

logger = logging.getLogger(__name__)
router = Router()


# =========================
# ADMIN CHECK
# =========================
def is_admin(user_id: int) -> bool:
    return user_id in ADMINS


def admin_only(func):
    async def wrapper(message: Message, *args, **kwargs):
        if not is_admin(message.from_user.id):
            await message.answer("⛔ Siz admin emassiz")
            return
        return await func(message, *args, **kwargs)
    return wrapper


# =========================
# FSM STATES
# =========================
class AddMovie(StatesGroup):
    waiting_for_video = State()
    waiting_for_code = State()


# =========================
# VALIDATION
# =========================
def validate_code(code: str) -> str:
    code = code.strip().upper()

    if len(code) < 3 or len(code) > 10:
        raise ValueError("Kod uzunligi noto‘g‘ri")

    if not code.isalnum():
        raise ValueError("Kod faqat harf va raqamdan iborat bo‘lishi kerak")

    return code


# =========================
# ADMIN PANEL (BUTTON)
# =========================
@router.message(F.text == "👑 Admin panel")
@admin_only
async def admin_panel(message: Message):
    await message.answer("👑 Admin panel", reply_markup=admin_main_kb())


# =========================
# ADD MOVIE (BUTTON)
# =========================
@router.message(F.text == "➕ Kino qo‘shish")
@admin_only
async def add_movie_button(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(AddMovie.waiting_for_video)

    await message.answer(
        "🎬 Kinoni yuboring (video yoki file)\n\n"
        "❌ Bekor qilish: /cancel"
    )


# =========================
# ADD MOVIE (COMMAND)
# =========================
@router.message(Command("add_movie"))
@admin_only
async def add_movie_start(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(AddMovie.waiting_for_video)

    await message.answer(
        "🎬 Kinoni yuboring (video yoki file)\n\n"
        "❌ Bekor qilish: /cancel"
    )


# =========================
# GET VIDEO
# =========================
@router.message(AddMovie.waiting_for_video, F.video | F.document)
@admin_only
async def get_video(message: Message, state: FSMContext):
    file_id = None

    if message.video:
        file_id = message.video.file_id
    elif message.document:
        file_id = message.document.file_id

    if not file_id:
        return await message.answer("❌ Noto‘g‘ri fayl")

    await state.update_data(file_id=file_id)
    await state.set_state(AddMovie.waiting_for_code)

    await message.answer("🔑 Kod kiriting (masalan: A123)")


# =========================
# INVALID INPUT
# =========================
@router.message(AddMovie.waiting_for_video)
@admin_only
async def invalid_video(message: Message):
    await message.answer("❗ Iltimos video yoki file yuboring")


# =========================
# SAVE MOVIE
# =========================
@router.message(AddMovie.waiting_for_code)
@admin_only
async def get_code(message: Message, state: FSMContext):
    try:
        code = validate_code(message.text)
    except Exception as e:
        return await message.answer(f"❗ Xatolik: {e}")

    data = await state.get_data()
    file_id = data.get("file_id")

    if not file_id:
        await state.clear()
        return await message.answer("❌ Session yo‘qolgan")

    try:
        success = await db.add_movie(code, file_id)

        if success:
            await message.answer(
                f"✅ Kino saqlandi!\n\n🔑 Kod: {code}",
                reply_markup=admin_main_kb()
            )
            logger.info(f"Movie added: {code}")
        else:
            await message.answer("⚠️ Bu kod mavjud!")

    except Exception as e:
        logger.error(f"DB error: {e}")
        await message.answer("❌ Server xatosi")

    await state.clear()


# =========================
# CANCEL
# =========================
@router.message(Command("cancel"))
@router.message(F.text == "❌ Bekor qilish")
@admin_only
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Bekor qilindi", reply_markup=admin_main_kb())


# =========================
# LIST MOVIES
# =========================
@router.message(F.text == "📋 Kinolar ro‘yxati")
@router.message(Command("movies"))
@admin_only
async def list_movies(message: Message):
    try:
        movies = await db.get_all_movies()
    except Exception as e:
        logger.error(e)
        return await message.answer("❌ DB xatosi")

    if not movies:
        return await message.answer("📭 Hali kino yo‘q")

    text = "🎬 Kinolar:\n\n"

    for m in movies:
        text += f"🔑 {m['code']}\n"

    await message.answer(text)


# =========================
# DELETE MOVIE (COMMAND)
# =========================
@router.message(Command("delete"))
@admin_only
async def delete_movie(message: Message, command: CommandObject):
    if not command.args:
        return await message.answer("❗ Format: /delete A123")

    try:
        code = validate_code(command.args)
    except Exception as e:
        return await message.answer(f"❗ Xatolik: {e}")

    deleted = await db.delete_movie(code)

    if deleted:
        await message.answer(f"🗑 O‘chirildi: {code}")
    else:
        await message.answer("❌ Kod topilmadi")


# =========================
# DELETE (BUTTON)
# =========================
@router.message(F.text == "🗑 Kino o‘chirish")
@admin_only
async def delete_prompt(message: Message):
    await message.answer("🔑 O‘chirish uchun kod yozing (masalan: A123)")


@router.message()
@admin_only
async def delete_by_code(message: Message):
    text = message.text.strip().upper()

    if len(text) < 3:
        return

    deleted = await db.delete_movie(text)

    if deleted:
        await message.answer(f"🗑 O‘chirildi: {text}")
    else:
        await message.answer("❌ Kod topilmadi")