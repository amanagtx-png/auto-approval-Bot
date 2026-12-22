from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def owner_main_keyboard():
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