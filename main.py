
import asyncio
import logging
import os

from pyrogram import Client, idle
from aiohttp import web

from config import API_ID, API_HASH, BOT_TOKEN
from handlers.start import register_start_handlers
from handlers.dashboard import register_dashboard_handlers
from handlers.approval import register_approval_handlers
from handlers.settings import register_settings_handlers
from handlers.broadcast import register_broadcast_handlers
from handlers.owner import register_owner_handlers

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = Client(
    "auto_approval_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)


async def health_check(request):
    return web.Response(text="Auto Approval Bot is running!")


async def start_health_server():
    server = web.Application()
    server.router.add_get("/health", health_check)

    runner = web.AppRunner(server)
    await runner.setup()

    port = int(os.getenv("PORT", "10000"))
    site = web.TCPSite(runner, "0.0.0.0", port)

    await site.start()
    logging.info("Health server started on port %s", port)


async def main():
    await app.start()

    register_start_handlers(app)
    register_dashboard_handlers(app)
    register_approval_handlers(app)
    register_settings_handlers(app)
    register_broadcast_handlers(app)
    register_owner_handlers(app)

    await start_health_server()

    logging.info("Auto Approval Bot started successfully!")

    await idle()

    await app.stop()


if __name__ == "__main__":
    asyncio.run(main())
