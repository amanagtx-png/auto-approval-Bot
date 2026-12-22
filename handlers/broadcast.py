
import asyncio
import logging

from pyrogram import filters
from pyrogram.types import Message
from pyrogram.errors import FloodWait, RPCError

from config import OWNER_ID
from database import users_col

logger = logging.getLogger(__name__)


def register_broadcast_handlers(app):

    @app.on_message(
        filters.command("broadcast") & filters.private
    )
    async def broadcast_command(client, message: Message):

        if not message.from_user or message.from_user.id != OWNER_ID:
            return

        if not message.reply_to_message:
            await message.reply_text(
                "❌ Reply to a message with /broadcast "
                "to send it to all bot users."
            )
            return

        sent = 0
        failed = 0
        skipped = 0

        status_message = await message.reply_text(
            "📢 Broadcast started...\n\n"
            "Please wait while messages are being sent."
        )

        async for user in users_col.find({}):

            user_id = user.get("user_id")

            if not user_id:
                skipped += 1
                continue

            try:
                while True:
                    try:
                        await message.reply_to_message.copy(
                            chat_id=user_id
                        )
                        sent += 1
                        break

                    except FloodWait as error:
                        logger.warning(
                            "Broadcast FloodWait: %s seconds",
                            error.value
                        )
                        await asyncio.sleep(error.value + 1)

                    except RPCError as error:
                        logger.warning(
                            "Broadcast failed for %s: %s",
                            user_id,
                            error
                        )
                        failed += 1
                        break

                    except Exception:
                        logger.exception(
                            "Unexpected broadcast error for %s",
                            user_id
                        )
                        failed += 1
                        break

                await asyncio.sleep(0.05)

            except Exception:
                logger.exception(
                    "Broadcast processing error for %s",
                    user_id
                )
                failed += 1

        await status_message.edit_text(
            "✅ **Broadcast Completed!**\n\n"
            f"📨 Successfully Sent: `{sent}`\n"
            f"❌ Failed: `{failed}`\n"
            f"⏭ Skipped: `{skipped}`"
        )
