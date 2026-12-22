import asyncio
import logging

from pyrogram.errors import FloodWait, RPCError

from database import (
    get_approval_job,
    save_approval_job,
    update_job_status,
    increment_approved
)
from config import APPROVAL_BATCH_SIZE, APPROVAL_INTERVAL

logger = logging.getLogger(__name__)


async def approve_pending_requests(client, chat_id, owner_id):
    await save_approval_job(chat_id, owner_id, status="running")

    while True:
        job = await get_approval_job(chat_id)

        if not job or job.get("status") != "running":
            break

        approved_this_batch = 0

        try:
            async for request in client.get_chat_join_requests(chat_id):
                latest_job = await get_approval_job(chat_id)

                if not latest_job or latest_job.get("status") != "running":
                    break

                try:
                    await client.approve_chat_join_request(
                        chat_id=chat_id,
                        user_id=request.user.id
                    )
                    await increment_approved(chat_id, 1)
                    approved_this_batch += 1

                except FloodWait as error:
                    logger.warning("Telegram FloodWait: %s seconds", error.value)
                    await asyncio.sleep(error.value + 1)

                except RPCError as error:
                    logger.warning(
                        "Could not approve user %s: %s",
                        request.user.id,
                        error
                    )

                if approved_this_batch >= APPROVAL_BATCH_SIZE:
                    break

            if approved_this_batch == 0:
                await update_job_status(chat_id, "completed")
                break

            await asyncio.sleep(APPROVAL_INTERVAL)

        except FloodWait as error:
            logger.warning("Telegram FloodWait: %s seconds", error.value)
            await asyncio.sleep(error.value + 1)

        except Exception:
            logger.exception("Bulk approval failed for chat %s", chat_id)
            await update_job_status(chat_id, "failed")
            break