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
                "📊 Bot Statistics",
                callback_data="owner_stats"
            )
        ],
        [
            InlineKeyboardButton(
                "📢 Broadcast",
                callback_data="owner_broadcast"
            )
        ],
        [
            InlineKeyboardButton(
                "👥 Total Users",
                callback_data="owner_users"
            )
        ],
        [
            InlineKeyboardButton(
                "📡 Bot Status",
                callback_data="owner_status"
            )
        ],
        [
            InlineKeyboardButton(
                "❌ Close",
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

    @app.on_callback_query(filters.regex(r"^owner_(stats|refresh)$"))
    async def owner_stats(client, query):
        if query.from_user.id != OWNER_ID:
            await query.answer("Not authorized!", show_alert=True)
            return

        await query.answer("Statistics refreshed!")
        await query.message.edit_text(
            await get_owner_text(),
            reply_markup=owner_keyboard()
        )

    @app.on_callback_query(
        filters.regex(r"^owner_(broadcast|broadcast_help)$")
    )
    async def owner_broadcast(client, query):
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
            "⚠️ Check your announcement before sending.",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "⬅️ Back to Owner Panel",
                        callback_data="owner_stats"
                    )
                ]
            ])
        )

    @app.on_callback_query(filters.regex(r"^owner_users$"))
    async def owner_users(client, query):
        if query.from_user.id != OWNER_ID:
            await query.answer("Not authorized!", show_alert=True)
            return

        total_users = await users_col.count_documents({})
        await query.answer()
        await query.message.edit_text(
            "👥 **TOTAL USERS**\n\n"
            f"Registered users: `{total_users}`",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "⬅️ Back to Owner Panel",
                        callback_data="owner_stats"
                    )
                ]
            ])
        )

    @app.on_callback_query(filters.regex(r"^owner_status$"))
    async def owner_status(client, query):
        if query.from_user.id != OWNER_ID:
            await query.answer("Not authorized!", show_alert=True)
            return

        try:
            me = await client.get_me()
            connected = bool(client.is_connected)
            status = "🟢 Online" if connected else "🔴 Offline"
            username = f"@{me.username}" if me.username else "Not set"
        except Exception:
            status = "🔴 Status unavailable"
            username = "Unavailable"

        await query.answer()
        await query.message.edit_text(
            "📡 **BOT STATUS**\n\n"
            f"Status: {status}\n"
            f"Username: {username}",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "⬅️ Back to Owner Panel",
                        callback_data="owner_stats"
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
        await query.message.edit_text("👑 Owner Panel closed.")
