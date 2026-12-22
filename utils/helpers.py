import logging
from datetime import datetime

import pytz

from config import TIMEZONE

logger = logging.getLogger(__name__)


def get_current_time():
    timezone = pytz.timezone(TIMEZONE)
    return datetime.now(timezone)


def format_number(number):
    return f"{number:,}"


def format_duration(seconds):
    seconds = max(0, int(seconds))

    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    if hours:
        return f"{hours}h {minutes}m {seconds}s"

    if minutes:
        return f"{minutes}m {seconds}s"

    return f"{seconds}s"


def safe_username(username):
    if not username:
        return "No username"

    return f"@{username.lstrip('@')}"


def log_error(message, error):
    logger.error("%s: %s", message, error)