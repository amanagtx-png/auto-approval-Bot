

import logging

from pyrogram.errors import FloodWait, RPCError

logger = logging.getLogger(__name__)


async def get_pending_requests(client, chat_id, limit=100):

    pending_users = []

    try:
        async for request in client.get_chat_join_requests(chat_id):

            user = request.from_user

            pending_users.append({
                "user_id": user.id,
                "first_name": user.first_name or "Unknown",
                "username": user.username
            })

            if len(pending_users) >= limit:
                break

    except FloodWait as error:
        logger.warning(
            "Telegram FloodWait: %s seconds",
            error.value
        )

    except RPCError as error:
        logger.error(
            "Could not fetch pending requests for %s: %s",
            chat_id,
            error
        )

    return pending_users


async def count_pending_requests(client, chat_id):

    count = 0

    try:
        async for request in client.get_chat_join_requests(chat_id):
            count += 1

    except FloodWait as error:
        logger.warning(
            "Telegram FloodWait: %s seconds",
            error.value
        )

    except RPCError as error:
        logger.error(
            "Could not count pending requests for %s: %s",
            chat_id,
            error
        )

    return count
