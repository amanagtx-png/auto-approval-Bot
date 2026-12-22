
import os

# Telegram API Configuration
API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Bot Owner Configuration
OWNER_ID = int(os.getenv("OWNER_ID", "0"))

# Database Configuration
MONGO_URL = os.getenv("MONGO_URL", "")
DB_NAME = os.getenv("DB_NAME", "auto_approval_bot")

# Pending Request Approval Settings
APPROVAL_BATCH_SIZE = int(
    os.getenv("APPROVAL_BATCH_SIZE", "20")
)

APPROVAL_INTERVAL = int(
    os.getenv("APPROVAL_INTERVAL", "10")
)

# Timezone Configuration
TIMEZONE = os.getenv("TIMEZONE", "Asia/Kolkata")

# Render Configuration
PORT = int(os.getenv("PORT", "10000"))

# Default Messages
DEFAULT_DM_MESSAGE = (
    "🎉 Congratulations!\n\n"
    "Your join request has been approved successfully.\n"
    "Welcome!"
)

# Validate required configuration
def validate_config():
    missing = []

    if not API_ID:
        missing.append("API_ID")

    if not API_HASH:
        missing.append("API_HASH")

    if not BOT_TOKEN:
        missing.append("BOT_TOKEN")

    if not OWNER_ID:
        missing.append("OWNER_ID")

    if not MONGO_URL:
        missing.append("MONGO_URL")

    if missing:
        raise ValueError(
            "Missing environment variables: "
            + ", ".join(missing)
        )
