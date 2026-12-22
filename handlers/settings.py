
from pyrogram import filters
from pyrogram.types import Message

from database import save_dm_settings, get_user_channels


def register_settings_handlers(app):

    @app.on_message(
        filters.command("setdm") & filters.private
    )
    async def set_dm_command(client, message: Message):

        if len(message.command) < 3:
            await message.reply_text(
                "❌ Wrong format!\n\n"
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

        channels = await get_user_channels(owner_id)

        if not any(c["chat_id"] == chat_id for c in channels):
            await message.reply_text(
                "❌ This channel is not registered to you."
            )
            return

        dm_message = " ".join(message.command[2:])

        await save_dm_settings(
            chat_id=chat_id,
            owner_id=owner_id,
            message=dm_message
        )

        await message.reply_text(
            "✅ Your DM welcome message has been saved!\n\n"
            f"Message:\n{dm_message}"
        )
