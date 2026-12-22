

import logging

from pyrogram import filters
from pyrogram.types import ChatJoinRequest, ChatMemberUpdated
from pyrogram.enums import ChatMemberStatus

from database import (
    get_channel,
    add_channel
)

logger = logging.getLogger(__name__)


def register_approval_handlers(app):

    @app.on_chat_member_updated()
    async def detect_bot_admin(client, update: ChatMemberUpdated):

        try:
            if not update.new_chat_member:
                return

            member = update.new_chat_member

            if member.user.id != (await client.get_me()).id:
                return

            if member.status != ChatMemberStatus.ADMINISTRATOR:
                return

            chat = update.chat

            await add_channel(
                chat_id=chat.id,
                owner_id=update.from_user.id,
                title=chat.title or "Telegram Chat",
                username=chat.username
            )

            logger.info(
                "Channel registered: %s by %s",
                chat.id,
                update.from_user.id
            )

            try:
                await client.send_message(
                    update.from_user.id,
                    f"✅ Successfully connected!\n\n"
                    f"Chat: {chat.title}\n"
                    f"ID: `{chat.id}`\n\n"
                    f"Join requests will now be monitored."
                )
            except Exception:
                logger.info("Could not DM the administrator.")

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

            dm_message = channel.get("dm_message")

            if dm_message:
                try:
                    await client.send_message(
                        chat_id=user_id,
                        text=dm_message
                    )
                except Exception as dm_error:
                    logger.warning(
                        "Could not DM user %s: %s",
                        user_id,
                        dm_error
                    )

        except Exception as error:
            logger.exception(
                "Join request approval failed: %s",
                error
            )
