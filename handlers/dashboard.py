from pyrogram import filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from config import DEFAULT_DM_MESSAGE
from database import (
    get_user_channels,
    get_statistics,
    get_dm_settings,
    clear_dm_settings,
    remove_channel,
)


def main_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("➕ Add Channel", callback_data="add_channel"),
            InlineKeyboardButton("📢 My Channels", callback_data="my_channels")
        ],
        [
            InlineKeyboardButton("📊 Statistics", callback_data="statistics"),
            InlineKeyboardButton("⚙️ DM Settings", callback_data="dm_settings")
        ],
        [
            InlineKeyboardButton("👥 Pending Requests", callback_data="pending_requests")
        ],
        [
            InlineKeyboardButton("❓ Help", callback_data="help_menu")
        ]
    ])


def back_keyboard():
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("⬅️ Back to Dashboard", callback_data="dashboard_home")
    ]])


def channel_settings_keyboard(chat_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✏️ Set DM Message", callback_data=f"dm_set_{chat_id}")],
        [InlineKeyboardButton("♻️ Reset Default Message", callback_data=f"dm_reset_{chat_id}")],
        [InlineKeyboardButton("🗑 Disconnect Channel", callback_data=f"channel_remove_{chat_id}")],
        [InlineKeyboardButton("⬅️ Back to Channels", callback_data="dm_settings")]
    ])


def register_dashboard_handlers(app):

    @app.on_message(filters.command(["dashboard", "panel"]) & filters.private)
    async def dashboard_command(client, message):
        await message.reply_text(
            "🤖 **Auto Approval Bot Dashboard**\\n\\nChoose an option below:",
            reply_markup=main_keyboard()
        )

    @app.on_callback_query(filters.regex(r"^dashboard_home$"))
    async def dashboard_home(client, query):
        await query.answer()
        await query.message.edit_text(
            "🤖 **Auto Approval Bot Dashboard**\\n\\nChoose an option below:",
            reply_markup=main_keyboard()
        )

    @app.on_callback_query(filters.regex(r"^add_channel$"))
    async def add_channel_menu(client, query):
        await query.answer()
        await query.message.edit_text(
            "➕ **Add Your Channel or Group**\\n\\n"
            "1. Add this bot as an administrator.\\n"
            "2. Enable **Invite Users** permission.\\n"
            "3. Send this command in the bot's private chat:\\n\\n"
            "`/addchannel -1001234567890`\\n\\n"
            "Use your own channel/group ID. The bot must be able to access the chat.",
            reply_markup=back_keyboard()
        )

    @app.on_callback_query(filters.regex(r"^my_channels$"))
    async def my_channels_menu(client, query):
        await query.answer()
        channels = await get_user_channels(query.from_user.id)

        if not channels:
            await query.message.edit_text(
                "📢 **My Channels**\\n\\nNo connected channels found.",
                reply_markup=back_keyboard()
            )
            return

        buttons = []
        for channel in channels:
            title = channel.get("title", "Telegram Chat")[:40]
            chat_id = channel["chat_id"]
            buttons.append([
                InlineKeyboardButton(
                    f"📢 {title}",
                    callback_data=f"dm_channel_{chat_id}"
                )
            ])
        buttons.append([InlineKeyboardButton("⬅️ Back", callback_data="dashboard_home")])

        await query.message.edit_text(
            "📢 **My Connected Channels**\\n\\nSelect a channel to view its settings:",
            reply_markup=InlineKeyboardMarkup(buttons)
        )

    @app.on_callback_query(filters.regex(r"^statistics$"))
    async def statistics_menu(client, query):
        await query.answer()
        stats = await get_statistics(query.from_user.id)
        await query.message.edit_text(
            "📊 **Your Statistics**\\n\\n"
            f"📢 Connected Channels: `{stats['channels']}`\\n"
            f"⚙️ Approval Jobs: `{stats['jobs']}`\\n"
            f"✅ Total Approved: `{stats['approved']}`",
            reply_markup=back_keyboard()
        )

    @app.on_callback_query(filters.regex(r"^dm_settings$"))
    async def dm_settings_menu(client, query):
        await query.answer()
        channels = await get_user_channels(query.from_user.id)

        if not channels:
            await query.message.edit_text(
                "⚙️ **DM Settings**\\n\\nConnect a channel first.",
                reply_markup=back_keyboard()
            )
            return

        buttons = [
            [InlineKeyboardButton(
                channel.get("title", "Channel")[:40],
                callback_data=f"dm_channel_{channel['chat_id']}"
            )]
            for channel in channels
        ]
        buttons.append([InlineKeyboardButton("⬅️ Back", callback_data="dashboard_home")])
        await query.message.edit_text(
            "⚙️ **DM Settings**\\n\\nChoose the channel whose approval message you want to configure:",
            reply_markup=InlineKeyboardMarkup(buttons)
        )

    @app.on_callback_query(filters.regex(r"^dm_channel_-?\\d+$"))
    async def dm_channel_menu(client, query):
        chat_id = int(query.data.replace("dm_channel_", ""))
        channel = await __import__("database").get_channel(chat_id)

        if not channel or channel.get("owner_id") != query.from_user.id:
            await query.answer("This channel is not connected to your account.", show_alert=True)
            return

        current = await get_dm_settings(chat_id) or DEFAULT_DM_MESSAGE
        await query.answer()
        await query.message.edit_text(
            "⚙️ **Approval DM Settings**\\n\\n"
            f"**Current message:**\\n{current}\\n\\n"
            "Use the button below to set a custom message, or reset it to the default.",
            reply_markup=channel_settings_keyboard(chat_id)
        )

    @app.on_callback_query(filters.regex(r"^dm_set_-?\\d+$"))
    async def dm_set_help(client, query):
        chat_id = int(query.data.replace("dm_set_", ""))
        channels = await get_user_channels(query.from_user.id)
        if not any(c["chat_id"] == chat_id for c in channels):
            await query.answer("Channel access denied.", show_alert=True)
            return
        await query.answer()
        await query.message.edit_text(
            "✏️ **Set Custom Approval Message**\\n\\n"
            "Send this command in the bot's private chat:\\n\\n"
            f"`/setdm {chat_id} Your welcome message`\\n\\n"
            "The custom message is sent only after a new join request is approved. "
            "Bulk pending approvals do not send DMs.",
            reply_markup=channel_settings_keyboard(chat_id)
        )

    @app.on_callback_query(filters.regex(r"^dm_reset_-?\\d+$"))
    async def dm_reset(client, query):
        chat_id = int(query.data.replace("dm_reset_", ""))
        channels = await get_user_channels(query.from_user.id)
        if not any(c["chat_id"] == chat_id for c in channels):
            await query.answer("Channel access denied.", show_alert=True)
            return
        await clear_dm_settings(chat_id, query.from_user.id)
        await query.answer("Default message restored.")
        await query.message.edit_text(
            "♻️ **Default approval DM restored.**\\n\\n"
            "Newly approved join-request users will receive the default welcome message.",
            reply_markup=channel_settings_keyboard(chat_id)
        )

    @app.on_callback_query(filters.regex(r"^channel_remove_-?\\d+$"))
    async def channel_remove(client, query):
        chat_id = int(query.data.replace("channel_remove_", ""))
        removed = await remove_channel(chat_id, query.from_user.id)
        if not removed:
            await query.answer("Channel not found or access denied.", show_alert=True)
            return
        await query.answer("Channel disconnected.")
        await query.message.edit_text(
            "🗑 **Channel disconnected.**\\n\\nThe bot will no longer process new join requests for this channel.",
            reply_markup=back_keyboard()
        )

    @app.on_callback_query(filters.regex(r"^help_menu$"))
    async def help_menu(client, query):
        await query.answer()
        await query.message.edit_text(
            "❓ **Auto Approval Bot Help**\\n\\n"
            "1. Add the bot as an administrator.\\n"
            "2. Enable Invite Users permission.\\n"
            "3. Open **Add Channel** and connect your chat.\\n"
            "4. Use **DM Settings** to set or reset the welcome message.\\n"
            "5. Use **Pending Requests** for slow bulk approval.\\n\\n"
            "ℹ️ Telegram only allows the bot to DM users who have started it privately.",
            reply_markup=back_keyboard()
        )
