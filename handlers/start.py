
from pyrogram import filters
from pyrogram.types import Message

from database import add_user


def register_start_handlers(app):

    @app.on_message(filters.command("start") & filters.private)
    async def start_command(client, message: Message):

        user = message.from_user

        await add_user(
            user_id=user.id,
            username=user.username
        )

        await message.reply_text(
            "👋 Welcome to Auto Approval Bot!\n\n"
            "🤖 I can automatically approve Telegram "
            "channel and group join requests.\n\n"
            "➕ Add me as an administrator to your channel "
            "or group with invite-user permission.\n\n"
            "Use /help to learn more."
        )

    @app.on_message(filters.command("help") & filters.private)
    async def help_command(client, message: Message):

        await message.reply_text(
            "📖 Auto Approval Bot Help\n\n"
            "1. Add the bot as an administrator.\n"
            "2. Give it permission to invite users.\n"
            "3. Open the dashboard using /start.\n\n"
            "⚙️ Configure your channel settings "
            "from the dashboard."
        )
