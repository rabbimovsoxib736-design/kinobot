import asyncio
import logging
import sys
import signal

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from config import BOT_TOKEN
from database.db import db

# HANDLERS
from handlers import start, user, admin


# =========================
# LOGGING CONFIG
# =========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)


# =========================
# STARTUP
# =========================
async def on_startup(bot: Bot):
    logger.info("🚀 Bot ishga tushmoqda...")

    try:
        await db.init()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.critical(f"❌ DB init error: {e}")
        raise


# =========================
# SHUTDOWN
# =========================
async def on_shutdown(bot: Bot):
    logger.warning("🛑 Bot to‘xtatilmoqda...")

    try:
        await db.close()
        await bot.session.close()
        logger.info("✅ Resources yopildi")
    except Exception as e:
        logger.error(f"Shutdown error: {e}")


# =========================
# MAIN
# =========================
async def main():
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    dp = Dispatcher()

    # =========================
    # ROUTERS
    # =========================
    dp.include_router(start.router)
    dp.include_router(admin.router)
    dp.include_router(user.router)

    logger.info("✅ Routers yuklandi")

    # =========================
    # STARTUP
    # =========================
    await on_startup(bot)

    # =========================
    # SIGNAL HANDLER (FIXED 🔥)
    # =========================
    stop_event = asyncio.Event()

    def shutdown_signal():
        logger.warning("⚠️ Signal qabul qilindi (shutdown)")
        stop_event.set()

    loop = asyncio.get_running_loop()

    # 🔥 WINDOWS FIX
    if sys.platform != "win32":
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, shutdown_signal)

    # =========================
    # POLLING
    # =========================
    try:
        polling_task = asyncio.create_task(dp.start_polling(bot))

        # Windowsda CTRL+C ishlashi uchun fallback
        if sys.platform == "win32":
            await polling_task
        else:
            await stop_event.wait()
            polling_task.cancel()
            await polling_task

    except asyncio.CancelledError:
        logger.info("Polling cancelled")

    except Exception as e:
        logger.critical(f"❌ Bot crash: {e}")

    finally:
        await on_shutdown(bot)


# =========================
# RUN
# =========================
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.warning("❌ Bot majburan to‘xtatildi")