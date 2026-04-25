import logging
from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

from config import CHANNEL_USERNAME

logger = logging.getLogger(__name__)

# Telegram valid statuses
VALID_STATUSES = {"member", "administrator", "creator"}


async def check_user_subscribed(bot: Bot, user_id: int) -> bool:
    """
    Foydalanuvchi kanalga obuna ekanligini tekshiradi

    Returns:
        bool: True = obuna, False = obuna emas yoki xatolik
    """
    try:
        member = await bot.get_chat_member(
            chat_id=CHANNEL_USERNAME,
            user_id=user_id
        )

        status = member.status

        if status in VALID_STATUSES:
            return True

        # left / kicked / restricted
        logger.info(f"User not subscribed: {user_id}, status={status}")
        return False

    except TelegramForbiddenError:
        # bot kanalga admin emas
        logger.error("Bot kanalga admin emas yoki ruxsat yo‘q")
        return False

    except TelegramBadRequest as e:
        logger.warning(f"Bad request (user not found?): {user_id} | {e}")
        return False

    except Exception as e:
        logger.error(f"Subscription check error: {e}")
        return False