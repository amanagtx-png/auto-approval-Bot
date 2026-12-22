
from pyrogram import filters
from pyrogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from config import OWNER_ID
from database import users_col, channels_col, jobs_col


def owner_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "📊 Refresh Statistics",
                callback_data="owner_refresh"
            )
        ],
        [
            InlineKeyboardButton(
                "📢 Broadcast Help",
                callback_data="owner_broadcast_help"
            )
        ],
        [
            InlineKeyboardButton(
                "🔙 Close Panel",
                callback_data="owner_close"
            )
        ]
    ])


async def get_owner_text():
    total_users = await users_col.count_documents({})
    total_channels = await channels_col.count_documents({
        "active": True
    })
    total_jobs = await jobs_col.count_documents({})
    running_jobs = await jobs_col.count_documents({
        "status": "running"
    })

    return (
        "👑 **OWNER CONTROL PANEL**\n\n"
        f"👥 Total Users: `{total_users}`\n"
        f"📢 Active Channels: `{total_channels}`\n"
        f"⚙️ Total Approval Jobs: `{total_jobs}`\n"
        f"🚀 Running Jobs: `{running_jobs}`\n\n"
        "🤖 Auto Approval Bot is running!"
    )


def register_owner_handlers(app):

    @app.on_message(filters.command("owner") & filters.private)
    async def owner_panel(client, message: Message):

        if not message.from_user or message.from_user.id != OWNER_ID:
            await message.reply_text(
                "⛔ You are not authorized to access this panel."
            )
            return

        await message.reply_text(
            await get_owner_text(),
            reply_markup=owner_keyboard()
        )

    @app.on_callback_query(filters.regex(r"^owner_refresh$"))
    async def owner_refresh(client, query):

        if query.from_user.id != OWNER_ID:
            await query.answer("Not authorized!", show_alert=True)
            return

        await query.answer("Statistics refreshed!")

        await query.message.edit_text(
            await get_owner_text(),
            reply_markup=owner_keyboard()
        )

    @app.on_callback_query(filters.regex(r"^owner_broadcast_help$"))
    async def owner_broadcast_help(client, query):

        if query.from_user.id != OWNER_ID:
            await query.answer("Not authorized!", show_alert=True)
            return

        await query.answer()

        await query.message.edit_text(
            "📢 **OWNER BROADCAST**\n\n"
            "To broadcast a message:\n\n"
            "1. Send your announcement to the bot.\n"
            "2. Reply to that message with:\n\n"
            "`/broadcast`\n\n"
            "The bot will send the announcement to registered users.\n\n"
            "⚠️ Make sure your announcement is correct before sending.",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "⬅️ Back to Owner Panel",
                        callback_data="owner_refresh"
                    )
                ]
            ])
        )

    @app.on_callback_query(filters.regex(r"^owner_close$"))
    async def owner_close(client, query):

        if query.from_user.id != OWNER_ID:
            await query.answer("Not authorized!", show_alert=True)
            return

        await query.answer("Panel closed.")
        await query.message.edit_text(
            "👑 Owner Panel closed."
        )
