import logging
from datetime import datetime

import pytz
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import TIMEZONE

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(timezone=TIMEZONE)


async def send_daily_owner_message(client, owner_id):
    message = (
        "😂 Good Morning Boss!\n\n"
        "🤖 Your Auto Approval Bot is still working hard!\n"
        "☕ Have a great day!"
    )

    try:
        await client.send_message(
            chat_id=owner_id,
            text=message
        )
        logger.info("Daily owner message sent.")
    except Exception as error:
        logger.error("Daily message failed: %s", error)


def start_scheduler(client, owner_id):
    if scheduler.running:
        return

    scheduler.add_job(
        send_daily_owner_message,
        trigger="cron",
        hour=8,
        minute=0,
        timezone=pytz.timezone(TIMEZONE),
        args=[client, owner_id],
        id="daily_owner_message",
        replace_existing=True
    )

    scheduler.start()
    logger.info("Daily scheduler started.")