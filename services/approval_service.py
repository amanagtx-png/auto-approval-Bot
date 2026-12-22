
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

    job = await get_approval_job(chat_id)

    if not job or job.get("status") not in ("running", "paused"):
        await save_approval_job(chat_id, owner_id, status="running")

    while True:

        job = await get_approval_job(chat_id)

        if not job:
            break

        status = job.get("status")

        if status == "paused":
            await asyncio.sleep(2)
            continue

        if status != "running":
            logger.info("Approval job ended: %s (%s)", chat_id, status)
            break

        processed = 0
        approved = 0

        try:
            async for request in client.get_chat_join_requests(chat_id):

                latest_job = await get_approval_job(chat_id)

                if not latest_job or latest_job.get("status") != "running":
                    break

                user_id = request.from_user.id
                processed += 1

                try:
                    await client.approve_chat_join_request(
                        chat_id=chat_id,
                        user_id=user_id
                    )

                    await increment_approved(chat_id)
                    approved += 1

                except FloodWait as error:
                    logger.warning(
                        "FloodWait for %s seconds in %s",
                        error.value,
                        chat_id
                    )
                    await asyncio.sleep(error.value + 1)

                    try:
                        await client.approve_chat_join_request(
                            chat_id=chat_id,
                            user_id=user_id
                        )
                        await increment_approved(chat_id)
                        approved += 1

                    except RPCError:
                        logger.exception("Approval retry failed for user %s", user_id)

                except RPCError:
                    logger.exception("Approval failed for user %s", user_id)

                if processed >= APPROVAL_BATCH_SIZE:
                    break

            latest_job = await get_approval_job(chat_id)

            if not latest_job or latest_job.get("status") != "running":
                continue

            if processed == 0:
                await update_job_status(chat_id, "completed")
                break

            if approved == 0:
                await update_job_status(chat_id, "failed")
                break

            logger.info(
                "Bulk approval batch completed: chat=%s approved=%s",
                chat_id,
                approved
            )

            await asyncio.sleep(APPROVAL_INTERVAL)

        except FloodWait as error:
            await asyncio.sleep(error.value + 1)

        except Exception:
            logger.exception("Bulk approval service error for %s", chat_id)
            await update_job_status(chat_id, "failed")
            break
