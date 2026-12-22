
from pyrogram import filters
from pyrogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from database import (
    get_user_channels,
    get_statistics
)


def main_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "➕ Add Channel",
                callback_data="add_channel"
            ),
            InlineKeyboardButton(
                "📢 My Channels",
                callback_data="my_channels"
            )
        ],
        [
            InlineKeyboardButton(
                "📊 Statistics",
                callback_data="statistics"
            ),
            InlineKeyboardButton(
                "⚙️ DM Settings",
                callback_data="dm_settings"
            )
        ],
        [
            InlineKeyboardButton(
                "👥 Pending Requests",
                callback_data="pending_requests"
            )
        ],
        [
            InlineKeyboardButton(
                "❓ Help",
                callback_data="help_menu"
            )
        ]
    ])


def back_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "⬅️ Back to Dashboard",
                callback_data="dashboard_home"
            )
        ]
    ])


def register_dashboard_handlers(app):

    @app.on_message(
        filters.command("dashboard") & filters.private
    )
    async def dashboard_command(client, message):

        await message.reply_text(
            "🤖 **Auto Approval Bot Dashboard**\n\n"
            "Welcome! Manage your connected channels "
            "using the buttons below.",
            reply_markup=main_keyboard()
        )

    @app.on_callback_query(
        filters.regex("^dashboard_home$")
    )
    async def dashboard_home(client, query):

        await query.answer()

        await query.message.edit_text(
            "🤖 **Auto Approval Bot Dashboard**\n\n"
            "Choose an option below:",
            reply_markup=main_keyboard()
        )

    @app.on_callback_query(
        filters.regex("^add_channel$")
    )
    async def add_channel_menu(client, query):

        await query.answer()

        await query.message.edit_text(
            "➕ **Add Your Channel or Group**\n\n"
            "1. Add this bot as administrator.\n"
            "2. Give it Invite Users permission.\n"
            "3. Send your Chat ID using this command:\n\n"
            "`/addchannel -1001234567890`\n\n"
            "Replace the example ID with your actual Chat ID.",
            reply_markup=back_keyboard()
        )

    @app.on_callback_query(
        filters.regex("^my_channels$")
    )
    async def my_channels_menu(client, query):

        await query.answer()

        channels = await get_user_channels(
            query.from_user.id
        )

        if not channels:
            await query.message.edit_text(
                "📢 **My Channels**\n\n"
                "You have not connected any channels yet.\n"
                "Use Add Channel to connect one.",
                reply_markup=back_keyboard()
            )
            return

        lines = ["📢 **Your Connected Channels**\n"]

        for number, channel in enumerate(channels, 1):
            lines.append(
                f"{number}. {channel.get('title', 'Unknown')}\n"
                f"ID: `{channel['chat_id']}`"
            )

        await query.message.edit_text(
            "\n\n".join(lines),
            reply_markup=back_keyboard()
        )

    @app.on_callback_query(
        filters.regex("^statistics$")
    )
    async def statistics_menu(client, query):

        await query.answer()

        stats = await get_statistics(
            query.from_user.id
        )

        await query.message.edit_text(
            "📊 **Your Statistics**\n\n"
            f"📢 Connected Channels: {stats['channels']}\n"
            f"⚙️ Approval Jobs: {stats['jobs']}\n"
            f"✅ Total Approved: {stats['approved']}",
            reply_markup=back_keyboard()
        )

    @app.on_callback_query(
        filters.regex("^dm_settings$")
    )
    async def dm_settings_menu(client, query):

        await query.answer()

        channels = await get_user_channels(
            query.from_user.id
        )

        if not channels:
            await query.message.edit_text(
                "⚙️ Connect a channel first to configure DM settings.",
                reply_markup=back_keyboard()
            )
            return

        buttons = []

        for channel in channels:
            buttons.append([
                InlineKeyboardButton(
                    channel.get("title", "Channel")[:40],
                    callback_data=f"dm_channel_{channel['chat_id']}"
                )
            ])

        buttons.append([
            InlineKeyboardButton(
                "⬅️ Back",
                callback_data="dashboard_home"
            )
        ])

        await query.message.edit_text(
            "⚙️ **DM Settings**\n\n"
            "Select a channel to configure its approval message.",
            reply_markup=InlineKeyboardMarkup(buttons)
        )

    @app.on_callback_query(
        filters.regex(r"^dm_channel_-?\d+$")
    )
    async def dm_channel_menu(client, query):

        await query.answer()

        chat_id = int(query.data.replace("dm_channel_", ""))

        channels = await get_user_channels(
            query.from_user.id
        )

        if not any(c["chat_id"] == chat_id for c in channels):
            await query.message.edit_text(
                "❌ This channel does not belong to your account.",
                reply_markup=back_keyboard()
            )
            return

        await query.message.edit_text(
            "✏️ **Set Approval DM Message**\n\n"
            "Send this command in the bot's private chat:\n\n"
            f"`/setdm {chat_id} Your welcome message`\n\n"
            "Replace the example text with your own message.",
            reply_markup=back_keyboard()
        )

    @app.on_callback_query(
        filters.regex("^pending_requests$")
    )
    async def pending_menu(client, query):

        await query.answer()

        await query.message.edit_text(
            "👥 **Pending Requests**\n\n"
            "Pending request management will be available "
            "after the pending approval controls are connected.",
            reply_markup=back_keyboard()
        )

    @app.on_callback_query(
        filters.regex("^help_menu$")
    )
    async def help_menu(client, query):

        await query.answer()

        await query.message.edit_text(
            "❓ **Bot Help**\n\n"
            "1. Add the bot as channel administrator.\n"
            "2. Give Invite Users permission.\n"
            "3. Connect your channel using Add Channel.\n"
            "4. Configure your DM message.\n\n"
            "Note: Users must start the bot privately "
            "before it can send them a DM.",
            reply_markup=back_keyboard()
        )
