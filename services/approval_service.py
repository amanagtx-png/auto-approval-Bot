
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

    await save_approval_job(
        chat_id,
        owner_id,
        status="running"
    )

    while True:

        job = await get_approval_job(chat_id)

        if not job or job.get("status") != "running":
            logger.info("Approval job stopped: %s", chat_id)
            break

        approved_this_batch = 0
        processed_this_batch = 0

        try:
            async for request in client.get_chat_join_requests(chat_id):

                latest_job = await get_approval_job(chat_id)

                if not latest_job or latest_job.get("status") != "running":
                    break

                user_id = request.from_user.id
                processed_this_batch += 1

                try:
                    await client.approve_chat_join_request(
                        chat_id=chat_id,
                        user_id=user_id
                    )

                    await increment_approved(chat_id, 1)
                    approved_this_batch += 1

                    logger.info(
                        "Approved user %s in chat %s",
                        user_id,
                        chat_id
                    )

                except FloodWait as error:
                    logger.warning(
                        "FloodWait: waiting %s seconds",
                        error.value
                    )

                    await asyncio.sleep(error.value + 1)

                    try:
                        await client.approve_chat_join_request(
                            chat_id=chat_id,
                            user_id=user_id
                        )

                        await increment_approved(chat_id, 1)
                        approved_this_batch += 1

                    except RPCError as retry_error:
                        logger.warning(
                            "Retry failed for user %s: %s",
                            user_id,
                            retry_error
                        )

                except RPCError as error:
                    logger.warning(
                        "Approval failed for user %s: %s",
                        user_id,
                        error
                    )

                if processed_this_batch >= APPROVAL_BATCH_SIZE:
                    break

            latest_job = await get_approval_job(chat_id)

            if not latest_job or latest_job.get("status") != "running":
                break

            if processed_this_batch == 0:
                await update_job_status(chat_id, "completed")
                logger.info("Bulk approval completed: %s", chat_id)
                break

            if approved_this_batch == 0:
                await update_job_status(chat_id, "failed")
                logger.error(
                    "No requests approved in batch for chat %s",
                    chat_id
                )
                break

            logger.info(
                "Batch finished: %s approved in chat %s",
                approved_this_batch,
                chat_id
            )

            await asyncio.sleep(APPROVAL_INTERVAL)

        except FloodWait as error:
            logger.warning(
                "Telegram FloodWait: %s seconds",
                error.value
            )
            await asyncio.sleep(error.value + 1)

        except Exception:
            logger.exception(
                "Bulk approval failed for chat %s",
                chat_id
            )
            await update_job_status(chat_id, "failed")
            break
