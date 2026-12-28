import logging

from pyrogram.types import ChatJoinRequest, ChatMemberUpdated
from pyrogram.enums import ChatMemberStatus

from config import DEFAULT_DM_MESSAGE
from database import (
    get_channel,
    add_channel,
    increment_auto_approved
)

logger = logging.getLogger(__name__)


def register_approval_handlers(app):

    @app.on_chat_member_updated()
    async def detect_bot_admin(client, update: ChatMemberUpdated):
        try:
            if not update.new_chat_member:
                return

            member = update.new_chat_member
            bot_user = await client.get_me()

            if member.user.id != bot_user.id:
                return

            if member.status != ChatMemberStatus.ADMINISTRATOR:
                return

            privileges = member.privileges
            if not privileges or not privileges.can_invite_users:
                logger.warning(
                    "Bot was promoted without Invite Users permission in %s",
                    update.chat.id
                )
                return

            chat = update.chat
            admin_user = update.from_user

            if not admin_user:
                logger.warning(
                    "Admin update has no actor for chat %s",
                    chat.id
                )
                return

            existing = await get_channel(chat.id)
            if existing and existing.get("owner_id") != admin_user.id:
                logger.info(
                    "Channel %s is already registered to owner %s",
                    chat.id,
                    existing.get("owner_id")
                )
                return

            await add_channel(
                chat_id=chat.id,
                owner_id=admin_user.id,
                title=chat.title or "Telegram Chat",
                username=chat.username
            )

            logger.info(
                "Channel registered: %s by %s",
                chat.id,
                admin_user.id
            )

            try:
                await client.send_message(
                    admin_user.id,
                    "✅ **Successfully Connected!**\n\n"
                    f"📢 Chat: {chat.title}\n"
                    f"🆔 ID: `{chat.id}`\n\n"
                    "Join requests will now be monitored."
                )
            except Exception as dm_error:
                logger.info(
                    "Could not DM administrator %s: %s",
                    admin_user.id,
                    dm_error
                )

        except Exception:
            logger.exception("Channel registration failed.")

    @app.on_chat_join_request()
    async def auto_approve(client, request: ChatJoinRequest):
        chat_id = request.chat.id
        user_id = request.from_user.id

        try:
            channel = await get_channel(chat_id)

            if not channel or not channel.get("active", True):
                return

            await client.approve_chat_join_request(
                chat_id=chat_id,
                user_id=user_id
            )

            logger.info(
                "Approved join request from %s in %s",
                user_id,
                chat_id
            )

        except Exception:
            logger.exception(
                "Join request approval failed for user %s in chat %s",
                user_id,
                chat_id
            )
            return

        try:
            await increment_auto_approved(chat_id)
        except Exception:
            logger.exception(
                "Could not update approval statistics for chat %s",
                chat_id
            )

        dm_message = channel.get("dm_message") or DEFAULT_DM_MESSAGE

        if dm_message:
            try:
                await client.send_message(
                    chat_id=user_id,
                    text=dm_message,
                    parse_mode=None
                )
            except Exception as dm_error:
                logger.warning(
                    "Could not DM user %s: %s",
                    user_id,
                    dm_error
                )
