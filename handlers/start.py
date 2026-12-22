
from pyrogram import filters
from pyrogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from database import add_user


def register_start_handlers(app):

    @app.on_message(filters.command("start") & filters.private)
    async def start_command(client, message: Message):

        user = message.from_user

        if not user:
            return

        await add_user(
            user_id=user.id,
            username=user.username
        )

        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "🚀 Open Dashboard",
                    callback_data="dashboard_home"
                )
            ],
            [
                InlineKeyboardButton(
                    "📖 Help",
                    callback_data="help_menu"
                )
            ]
        ])

        await message.reply_text(
            "👋 **Welcome to Auto Approval Bot!**\n\n"
            "🤖 I can automatically approve Telegram "
            "channel and group join requests.\n\n"
            "➕ Add me as an administrator to your channel "
            "or group with Invite Users permission.\n\n"
            "👇 Use the button below to manage your bot.",
            reply_markup=buttons
        )

    @app.on_message(filters.command("help") & filters.private)
    async def help_command(client, message: Message):

        await message.reply_text(
            "📖 **Auto Approval Bot Help**\n\n"
            "1. Add the bot as an administrator.\n"
            "2. Give it Invite Users permission.\n"
            "3. Open the dashboard using /start.\n"
            "4. Connect your channel using Add Channel.\n"
            "5. Configure your DM message from settings.\n\n"
            "⚠️ Users must start the bot privately "
            "before it can send them a DM."
        )
