import os
import logging
from typing import List

logger = logging.getLogger(__name__)

# =========================
# LOAD ENV
# =========================
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    logger.warning("dotenv o‘rnatilmagan (.env ishlamaydi)")


# =========================
# HELPERS
# =========================
def get_env(key: str, default=None, required: bool = False):
    value = os.getenv(key, default)

    if required and not value:
        raise ValueError(f"❌ {key} environment variable required")

    return value


def parse_bool(value: str) -> bool:
    return str(value).lower() in ("1", "true", "yes", "on")


def parse_int(value: str, default: int) -> int:
    try:
        return int(value)
    except Exception:
        return default


def parse_list(value: str) -> List[str]:
    return [x.strip() for x in value.split(",") if x.strip()]


def parse_int_list(value: str) -> List[int]:
    return [int(x) for x in parse_list(value)]


# =========================
# BOT CONFIG
# =========================
BOT_TOKEN: str = get_env("BOT_TOKEN", required=True)

BOT_NAME: str = get_env("BOT_NAME", "Movie Bot")
BOT_USERNAME: str = get_env("BOT_USERNAME", "your_bot_username")


# =========================
# ADMINS
# =========================
ADMINS: List[int] = parse_int_list(
    get_env("ADMINS", "")
)

if not ADMINS:
    logger.warning("⚠️ ADMINS ro‘yxati bo‘sh")


# =========================
# DATABASE
# =========================
DB_PATH: str = get_env("DB_PATH", "data/movies.db")


# =========================
# CHANNEL (FORCE JOIN)
# =========================
CHANNEL_USERNAME: str = get_env("CHANNEL_USERNAME", "")

if not CHANNEL_USERNAME:
    logger.warning("⚠️ CHANNEL_USERNAME belgilanmagan")


# =========================
# LIMITS
# =========================
MAX_FILE_SIZE_MB: int = parse_int(
    get_env("MAX_FILE_SIZE_MB", "2000"), 2000
)


# =========================
# REFERRAL
# =========================
REFERRAL_BONUS: int = parse_int(
    get_env("REFERRAL_BONUS", "1000"), 1000
)


# =========================
# DEBUG
# =========================
DEBUG: bool = parse_bool(get_env("DEBUG", "true"))


# =========================
# EXTRA SETTINGS (FUTURE READY)
# =========================
REDIS_URL: str = get_env("REDIS_URL", "")
PAYMENT_PROVIDER: str = get_env("PAYMENT_PROVIDER", "none")


# =========================
# FINAL VALIDATION
# =========================
if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN topilmadi!")

if CHANNEL_USERNAME and not CHANNEL_USERNAME.startswith("@"):
    raise ValueError("❌ CHANNEL_USERNAME '@' bilan boshlanishi kerak")