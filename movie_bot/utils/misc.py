import re
import random
import string
import logging
from datetime import datetime, timezone
from typing import Optional

from aiogram.types import Message

logger = logging.getLogger(__name__)

# =========================
# CONSTANTS
# =========================
CODE_PATTERN = re.compile(r"^[A-Z]{1,2}\d{2,5}$")


# =========================
# CODE VALIDATION
# =========================
def is_valid_code(code: str) -> bool:
    if not code:
        return False
    return bool(CODE_PATTERN.match(code.strip().upper()))


def normalize_code(code: str) -> str:
    code = str(code).strip().upper()

    if not code:
        raise ValueError("Code cannot be empty")

    return code


# =========================
# CLEAN TEXT
# =========================
def clean_text(text: Optional[str]) -> str:
    return text.strip() if text else ""


# =========================
# RANDOM CODE GENERATION
# =========================
def generate_random_code(prefix: str = "K", length: int = 4) -> str:
    """
    Flexible random code (K1234)
    """
    prefix = prefix.upper()
    number = ''.join(random.choices(string.digits, k=length))
    return f"{prefix}{number}"


# =========================
# FILE HELPERS
# =========================
def is_video_or_document(message: Message) -> bool:
    return bool(message.video or message.document)


def extract_file_id(message: Message) -> Optional[str]:
    try:
        if message.video:
            return message.video.file_id

        if message.document:
            return message.document.file_id

    except Exception as e:
        logger.error(f"extract_file_id error: {e}")

    return None


# =========================
# TIME UTILS (UTC SAFE)
# =========================
def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def format_time(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


# =========================
# TEXT UTILS
# =========================
def short_text(text: str, length: int = 30) -> str:
    if not text:
        return ""

    return text if len(text) <= length else text[:length] + "..."


# =========================
# REFERRAL SYSTEM
# =========================
def generate_ref_code(user_id: int) -> str:
    """
    REF123456ABC format
    """
    random_part = ''.join(random.choices(string.ascii_uppercase, k=3))
    return f"REF{user_id}{random_part}"


def parse_command_args(text: str) -> Optional[str]:
    if not text:
        return None

    parts = text.split(maxsplit=1)
    return parts[1] if len(parts) > 1 else None


# =========================
# LOGGER WRAPPER
# =========================
def log_info(msg: str):
    logger.info(msg)


def log_error(msg: str):
    logger.error(msg)