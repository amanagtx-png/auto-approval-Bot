
import logging

from pyrogram import filters
from pyrogram.types import ChatJoinRequest

from database import get_channel

logger = logging.getLogger(__name__)


def register_approval_handlers(app):

    @app.on_chat_join_request()
    async def auto_approve(client, request: ChatJoinRequest):

        chat_id = request.chat.id
        user_id = request.from_user.id

        try:
            channel = await get_channel(chat_id)

            # Approve the new join request
            await client.approve_chat_join_request(
                chat_id=chat_id,
                user_id=user_id
            )

            logger.info(
                "Approved join request from %s in %s",
                user_id,
                chat_id
            )

            # Send DM only if channel is registered
            if channel and channel.get("dm_message"):
                try:
                    await client.send_message(
                        chat_id=user_id,
                        text=channel["dm_message"]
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
