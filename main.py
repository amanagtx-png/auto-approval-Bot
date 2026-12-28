
import asyncio
import logging
import os

from aiohttp import web
from pyrogram import Client, idle

from config import (
    API_ID,
    API_HASH,
    BOT_TOKEN,
    OWNER_ID,
    validate_config
)

from database import (
    initialize_database,
    get_running_jobs,
    close_database
)

from handlers.start import register_start_handlers
from handlers.dashboard import register_dashboard_handlers
from handlers.approval import register_approval_handlers
from handlers.settings import register_settings_handlers
from handlers.broadcast import register_broadcast_handlers
from handlers.owner import register_owner_handlers
from handlers.channel import register_channel_handlers
from handlers.pending import (
    register_pending_handlers,
    approval_tasks
)

from services.approval_service import approve_pending_requests
from services.scheduler import start_scheduler, scheduler


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

app = Client(
    "auto_approval_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)


async def health_check(request):
    return web.Response(
        text="Auto Approval Bot is running!"
    )


async def start_health_server():

    server = web.Application()

    server.router.add_get(
        "/health",
        health_check
    )

    runner = web.AppRunner(server)

    await runner.setup()

    port = int(os.getenv("PORT", "10000"))

    site = web.TCPSite(
        runner,
        "0.0.0.0",
        port
    )

    await site.start()

    logger.info(
        "Health server started on port %s",
        port
    )

    return runner


async def main():

    validate_config()

    tasks = []
    runner = None
    database_ready = False

    try:

        await initialize_database()

        database_ready = True

        logger.info("MongoDB connected.")

        await app.start()

        register_start_handlers(app)
        register_dashboard_handlers(app)
        register_approval_handlers(app)
        register_settings_handlers(app)
        register_broadcast_handlers(app)
        register_owner_handlers(app)
        register_channel_handlers(app)
        register_pending_handlers(app)

        runner = await start_health_server()

        start_scheduler(app, OWNER_ID)

        running_jobs = await get_running_jobs()

        for job in running_jobs:

            chat_id = job["chat_id"]
            owner_id = job["owner_id"]

            task = asyncio.create_task(
                approve_pending_requests(
                    app,
                    chat_id,
                    owner_id
                )
            )

            tasks.append(task)

            # Register startup tasks in the pending handler manager.
            approval_tasks[chat_id] = task

            logger.info(
                "Resumed approval job for chat %s",
                chat_id
            )

        logger.info(
            "Auto Approval Bot started successfully!"
        )

        await idle()

    except Exception:

        logger.exception(
            "Bot startup failed."
        )

        raise

    finally:

        all_approval_tasks = set(tasks) | set(approval_tasks.values())

        for task in all_approval_tasks:
            if not task.done():
                task.cancel()

        if all_approval_tasks:
            await asyncio.gather(
                *all_approval_tasks,
                return_exceptions=True
            )

        approval_tasks.clear()

        if scheduler.running:
            scheduler.shutdown(wait=False)

        if runner:
            await runner.cleanup()

        if app.is_connected:
            await app.stop()

        if database_ready:
            await close_database()


if __name__ == "__main__":
    asyncio.run(main())
