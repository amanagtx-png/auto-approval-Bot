from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def settings_main_keyboard(chat_id):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "✏️ Set DM Message",
                callback_data=f"setdm_{chat_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "🔘 Manage Buttons",
                callback_data=f"manage_buttons_{chat_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "🖼 Welcome Media",
                callback_data=f"welcome_media_{chat_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "⬅️ Back",
                callback_data="dashboard_home"
            )
        ]
    ])