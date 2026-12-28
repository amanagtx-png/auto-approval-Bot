import asyncio
import logging

from pyrogram import filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from database import (
    get_user_channels,
    get_channel,
    get_approval_job,
    save_approval_job,
    update_job_status
)

from services.approval_service import approve_pending_requests
from services.pending_service import count_pending_requests

logger = logging.getLogger(__name__)

approval_tasks = {}


async def show_pending_channel(client, query, chat_id):
    channel = await get_channel(chat_id)

    if not channel or not channel.get("active", True):
        await query.answer("Channel is not connected.", show_alert=True)
        return

    job = await get_approval_job(chat_id)
    status = job.get("status", "not started") if job else "not started"
    approved = job.get("approved", 0) if job else 0
    pending = await count_pending_requests(client, chat_id)

    buttons = []

    if status == "running":
        buttons.append([
            InlineKeyboardButton(
                "⏸ Pause",
                callback_data=f"bulk_pause_{chat_id}"
            ),
            InlineKeyboardButton(
                "🛑 Stop",
                callback_data=f"bulk_stop_{chat_id}"
            )
        ])
    elif status == "paused":
        buttons.append([
            InlineKeyboardButton(
                "▶️ Resume",
                callback_data=f"bulk_resume_{chat_id}"
            ),
            InlineKeyboardButton(
                "🛑 Stop",
                callback_data=f"bulk_stop_{chat_id}"
            )
        ])
    else:
        buttons.append([
            InlineKeyboardButton(
                "🚀 Start Bulk Approval",
                callback_data=f"bulk_start_{chat_id}"
            )
        ])

    buttons.append([
        InlineKeyboardButton(
            "🔄 Refresh",
            callback_data=f"pending_channel_{chat_id}"
        ),
        InlineKeyboardButton(
            "🔙 Back",
            callback_data="pending_requests"
        )
    ])

    await query.message.edit_text(
        f"📨 **{channel.get('title', 'Channel')}**\n\n"
        f"📥 Pending Requests: `{pending}`\n"
        f"📊 Status: `{status}`\n"
        f"✅ Bulk Approved: `{approved}`\n\n"
        "Bulk approval धीरे-धीरे pending requests approve करेगा।",
        reply_markup=InlineKeyboardMarkup(buttons)
    )


def register_pending_handlers(app):

    @app.on_callback_query(filters.regex(r"^pending_requests$"))
    async def pending_menu(client, query):
        channels = await get_user_channels(query.from_user.id)

        if not channels:
            await query.answer(
                "पहले अपना चैनल add करें।",
                show_alert=True
            )
            return

        buttons = []

        for channel in channels:
            buttons.append([
                InlineKeyboardButton(
                    f"📨 {channel.get('title', 'Telegram Channel')}",
                    callback_data=f"pending_channel_{channel['chat_id']}"
                )
            ])

        buttons.append([
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="dashboard_home"
            )
        ])

        await query.message.edit_text(
            "📨 **Pending Requests Manager**\n\n"
            "जिस चैनल की requests manage करनी हैं, उसे चुनें:",
            reply_markup=InlineKeyboardMarkup(buttons)
        )
        await query.answer()

    @app.on_callback_query(
        filters.regex(r"^pending_channel_-?\d+$")
    )
    async def pending_channel(client, query):
        chat_id = int(query.data.replace("pending_channel_", ""))

        channel = await get_channel(chat_id)

        if not channel or not channel.get("active", True) or channel.get("owner_id") != query.from_user.id:
            await query.answer(
                "यह चैनल आपका नहीं है या disconnected है।",
                show_alert=True
            )
            return

        await show_pending_channel(client, query, chat_id)
        await query.answer()

    @app.on_callback_query(
        filters.regex(r"^bulk_(start|resume|pause|stop)_-?\d+$")
    )
    async def bulk_controls(client, query):
        action, chat_id_text = query.data.split("_", 2)[1:]
        chat_id = int(chat_id_text)
        owner_id = query.from_user.id

        channel = await get_channel(chat_id)

        if not channel or not channel.get("active", True) or channel.get("owner_id") != owner_id:
            await query.answer(
                "यह चैनल आपका नहीं है या disconnected है।",
                show_alert=True
            )
            return

        if action == "pause":
            await update_job_status(chat_id, "paused")
            await query.answer("Bulk approval paused.")

        elif action == "stop":
            await update_job_status(chat_id, "stopped")
            task = approval_tasks.pop(chat_id, None)
            if task and not task.done():
                task.cancel()
            await query.answer("Bulk approval stopped.")

        else:
            job = await get_approval_job(chat_id)

            if action == "start":
                if job and job.get("status") == "running":
                    await query.answer(
                        "Approval पहले से चल रहा है।",
                        show_alert=True
                    )
                    return

                await save_approval_job(
                    chat_id,
                    owner_id,
                    status="running"
                )

            elif action == "resume":
                await update_job_status(chat_id, "running")

            existing_task = approval_tasks.get(chat_id)

            if not existing_task or existing_task.done():
                task = asyncio.create_task(
                    approve_pending_requests(
                        client,
                        chat_id,
                        owner_id
                    )
                )
                approval_tasks[chat_id] = task

            await query.answer("Bulk approval started!")

        await show_pending_channel(client, query, chat_id)
