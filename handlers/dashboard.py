
from pyrogram import filters
from pyrogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from database import get_user_channels


def main_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "➕ Add Channel",
                callback_data="add_channel"
            )
        ],
        [
            InlineKeyboardButton(
                "📢 My Channels",
                callback_data="my_channels"
            ),
            InlineKeyboardButton(
                "📊 Statistics",
                callback_data="statistics"
            )
        ],
        [
            InlineKeyboardButton(
                "⚙️ DM Settings",
                callback_data="dm_settings"
            )
        ],
        [
            InlineKeyboardButton(
                "❓ Help",
                callback_data="help_menu"
            )
        ]
    ])


def register_dashboard_handlers(app):

    @app.on_message(
        filters.command("dashboard") & filters.private
    )
    async def dashboard_command(client, message: Message):
        await message.reply_text(
            "🤖 **AUTO APPROVAL BOT DASHBOARD**\n\n"
            "Welcome! Select an option below:",
            reply_markup=main_keyboard()
        )

    @app.on_callback_query(
        filters.regex("^my_channels$")
    )
    async def my_channels(client, query: CallbackQuery):
        channels = await get_user_channels(query.from_user.id)

        if not channels:
            await query.answer(
                "No channels added yet!",
                show_alert=True
            )
            return

        text = "📢 **YOUR CHANNELS**\n\n"

        for channel in channels:
            text += (
                f"• {channel.get('title', 'Unknown')}\n"
                f"  ID: `{channel['chat_id']}`\n\n"
            )

        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "🔙 Back",
                        callback_data="dashboard_home"
                    )
                ]
            ])
        )

        await query.answer()

    @app.on_callback_query(
        filters.regex("^dashboard_home$")
    )
    async def dashboard_home(client, query: CallbackQuery):
        await query.message.edit_text(
            "🤖 **AUTO APPROVAL BOT DASHBOARD**\n\n"
            "Select an option:",
            reply_markup=main_keyboard()
        )
        await query.answer()

    @app.on_callback_query(
        filters.regex("^(add_channel|dm_settings|statistics|help_menu)$")
    )
    async def dashboard_options(client, query: CallbackQuery):
        messages = {
            "add_channel": (
                "➕ **ADD CHANNEL**\n\n"
                "Add this bot as an administrator to your "
                "channel or group with invite-user permission."
            ),
            "dm_settings": (
                "⚙️ **DM SETTINGS**\n\n"
                "DM message configuration will be available "
                "through the settings commands."
            ),
            "statistics": (
                "📊 **STATISTICS**\n\n"
                "Your channel statistics will be available "
                "after connecting a channel."
            ),
            "help_menu": (
                "❓ **HELP**\n\n"
                "Add the bot as an administrator and give it "
                "permission to invite users."
            )
        }

        await query.message.edit_text(
            messages[query.data],
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "🔙 Back",
                        callback_data="dashboard_home"
                    )
                ]
            ])
        )
        await query.answer()
