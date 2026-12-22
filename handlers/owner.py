
from pyrogram import filters
from pyrogram.types import Message

from config import OWNER_ID
from database import users_col, channels_col


def register_owner_handlers(app):

    @app.on_message(
        filters.command("owner") & filters.private
    )
    async def owner_panel(client, message: Message):

        if message.from_user.id != OWNER_ID:
            await message.reply_text(
                "⛔ You are not authorized to access this panel."
            )
            return

        total_users = await users_col.count_documents({})
        total_channels = await channels_col.count_documents(
            {"active": True}
        )

        await message.reply_text(
            "👑 **OWNER PANEL**\n\n"
            f"👥 Total Users: `{total_users}`\n"
            f"📢 Active Channels: `{total_channels}`\n\n"
            "🤖 Auto Approval Bot is running!"
        )
