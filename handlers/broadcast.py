
import logging

from pyrogram import filters
from pyrogram.types import Message

from config import OWNER_ID
from database import users_col

logger = logging.getLogger(__name__)


def register_broadcast_handlers(app):

    @app.on_message(
        filters.command("broadcast") & filters.private
    )
    async def broadcast_command(client, message: Message):

        if message.from_user.id != OWNER_ID:
            return

        if not message.reply_to_message:
            await message.reply_text(
                "❌ Reply to a message with /broadcast "
                "to send it to all bot users."
            )
            return

        sent = 0
        failed = 0

        await message.reply_text(
            "📢 Broadcast started..."
        )

        async for user in users_col.find({}):
            user_id = user.get("user_id")

            if not user_id:
                continue

            try:
                await message.reply_to_message.copy(
                    chat_id=user_id
                )
                sent += 1

            except Exception as error:
                logger.warning(
                    "Broadcast failed for %s: %s",
                    user_id,
                    error
                )
                failed += 1

        await message.reply_text(
            "✅ Broadcast completed!\n\n"
            f"📨 Sent: {sent}\n"
            f"❌ Failed: {failed}"
        )
