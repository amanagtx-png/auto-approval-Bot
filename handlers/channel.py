import logging

from pyrogram import filters
from pyrogram.enums import ChatMemberStatus

from database import add_channel, get_channel

logger = logging.getLogger(__name__)


def register_channel_handlers(app):

    @app.on_message(filters.command("addchannel") & filters.private)
    async def add_channel_command(client, message):

        if not message.from_user:
            return

        if len(message.command) != 2:
            await message.reply_text(
                "❌ Usage:\n"
                "/addchannel -1001234567890"
            )
            return

        try:
            chat_id = int(message.command[1])
        except ValueError:
            await message.reply_text("❌ Invalid Chat ID.")
            return

        owner_id = message.from_user.id

        try:
            chat = await client.get_chat(chat_id)

            owner = await client.get_chat_member(
                chat_id,
                owner_id
            )

            bot = await client.get_chat_member(
                chat_id,
                "me"
            )

            if owner.status not in (
                ChatMemberStatus.OWNER,
                ChatMemberStatus.ADMINISTRATOR
            ):
                await message.reply_text(
                    "❌ You must be an administrator "
                    "of this channel or group."
                )
                return

            if bot.status != ChatMemberStatus.ADMINISTRATOR:
                await message.reply_text(
                    "❌ Make the bot an administrator first."
                )
                return

            if (
                not bot.privileges
                or not bot.privileges.can_invite_users
            ):
                await message.reply_text(
                    "❌ Give the bot Invite Users permission."
                )
                return

            existing = await get_channel(chat.id)
            if existing and existing.get("owner_id") != owner_id:
                await message.reply_text(
                    "❌ This channel is already connected to another account.\n"
                    "Ask the registered owner to manage it."
                )
                return

            await add_channel(
                chat_id=chat.id,
                owner_id=owner_id,
                title=chat.title or "Telegram Chat",
                username=chat.username
            )

            await message.reply_text(
                "✅ **Channel Connected Successfully!**\n\n"
                f"📢 Name: {chat.title}\n"
                f"🆔 ID: `{chat.id}`\n\n"
                "Your channel is now connected to the bot."
            )

        except Exception:
            logger.exception(
                "Channel connection failed for user %s",
                owner_id
            )

            await message.reply_text(
                "❌ Could not connect channel.\n\n"
                "Please check:\n"
                "1. Chat ID is correct.\n"
                "2. Bot is an administrator.\n"
                "3. Bot has Invite Users permission.\n"
                "4. You are an administrator."
            )
