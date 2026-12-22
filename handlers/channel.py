
from pyrogram import filters
from pyrogram.enums import ChatMemberStatus

from database import add_channel


def register_channel_handlers(app):

    @app.on_message(filters.command("addchannel") & filters.private)
    async def add_channel_command(client, message):

        if len(message.command) != 2:
            await message.reply_text(
                "❌ Usage:\n/addchannel -1001234567890\n\n"
                "Send your channel or group ID."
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
                    "❌ You must be an admin of this channel or group."
                )
                return

            if bot.status != ChatMemberStatus.ADMINISTRATOR:
                await message.reply_text(
                    "❌ Please make the bot an administrator first."
                )
                return

            if not bot.privileges or not bot.privileges.can_invite_users:
                await message.reply_text(
                    "❌ Give the bot Invite Users permission."
                )
                return

            await add_channel(
                chat_id=chat.id,
                owner_id=owner_id,
                title=chat.title or "Telegram Chat",
                username=chat.username
            )

            await message.reply_text(
                f"✅ Channel connected successfully!\n\n"
                f"Name: {chat.title}\n"
                f"ID: `{chat.id}`"
            )

        except Exception as error:
            await message.reply_text(
                "❌ Could not connect this channel.\n"
                "Check the Chat ID and bot permissions."
            )
