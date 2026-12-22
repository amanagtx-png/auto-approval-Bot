from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def user_main_keyboard():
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


def back_button():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "⬅️ Back to Dashboard",
                callback_data="dashboard_home"
            )
        ]
    ])