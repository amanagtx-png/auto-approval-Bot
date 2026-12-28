
import logging

from pyrogram import filters

from database import (
    get_user_channels,
    save_dm_settings
)

logger = logging.getLogger(__name__)


def register_settings_handlers(app):

    @app.on_message(
        filters.command("setdm") & filters.private
    )
    async def set_dm_message(client, message):

        if not message.from_user:
            return

        if len(message.command) < 3:
            await message.reply_text(
                "❌ Incorrect format.\n\n"
                "Use:\n"
                "/setdm CHANNEL_ID Your welcome message"
            )
            return

        try:
            chat_id = int(message.command[1])

        except ValueError:
            await message.reply_text(
                "❌ Invalid Channel ID."
            )
            return

        owner_id = message.from_user.id

        dm_message = message.text.split(
            maxsplit=2
        )[2].strip()

        if not dm_message:
            await message.reply_text("❌ Please enter a DM message.")
            return

        if len(dm_message) > 4000:
            await message.reply_text(
                "❌ Message is too long. Please keep it under 4000 characters."
            )
            return

        channels = await get_user_channels(owner_id)

        channel_exists = any(
            channel["chat_id"] == chat_id
            for channel in channels
        )

        if not channel_exists:
            await message.reply_text(
                "❌ This channel is not connected to your account."
            )
            return

        try:
            saved = await save_dm_settings(
                chat_id=chat_id,
                owner_id=owner_id,
                message=dm_message
            )

            if saved:
                await message.reply_text(
                    "✅ **DM Message Updated!**\n\n"
                    f"📢 Channel ID: `{chat_id}`\n\n"
                    "Your new approval message has been saved.\\n"
                    "It will be sent only after automatic approval of new join requests."
                )

            else:
                await message.reply_text(
                    "❌ Could not save your DM message. "
                    "Please try again."
                )

        except Exception:
            logger.exception(
                "DM settings update failed for user %s",
                owner_id
            )

            await message.reply_text(
                "❌ Database error. Please try again later."
            )
