from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def approval_control_keyboard(chat_id):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "▶️ Resume",
                callback_data=f"resume_{chat_id}"
            ),
            InlineKeyboardButton(
                "⏸ Pause",
                callback_data=f"pause_{chat_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "⏹ Stop",
                callback_data=f"stop_{chat_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "🔄 Refresh",
                callback_data=f"refresh_{chat_id}"
            )
        ]
    ])