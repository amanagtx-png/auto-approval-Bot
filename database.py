from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorClient

from config import MONGO_URL, DB_NAME


mongo_client = AsyncIOMotorClient(
    MONGO_URL,
    serverSelectionTimeoutMS=10000
)

db = mongo_client[DB_NAME]

users_col = db["users"]
channels_col = db["channels"]
jobs_col = db["approval_jobs"]
settings_col = db["settings"]


def current_time():
    return datetime.now(timezone.utc)


async def initialize_database():
    await mongo_client.admin.command("ping")

    await users_col.create_index("user_id", unique=True)
    await channels_col.create_index("chat_id", unique=True)
    await jobs_col.create_index("chat_id", unique=True)

    return True


async def add_user(user_id, username=None):
    await users_col.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "username": username,
                "updated_at": current_time()
            },
            "$setOnInsert": {
                "user_id": user_id,
                "created_at": current_time()
            }
        },
        upsert=True
    )


async def get_user(user_id):
    return await users_col.find_one({"user_id": user_id})


async def add_channel(chat_id, owner_id, title, username=None):
    await channels_col.update_one(
        {"chat_id": chat_id},
        {
            "$set": {
                "owner_id": owner_id,
                "title": title,
                "username": username,
                "active": True,
                "updated_at": current_time()
            },
            "$setOnInsert": {
                "created_at": current_time(),
                "auto_approved": 0
            }
        },
        upsert=True
    )


async def get_channel(chat_id):
    return await channels_col.find_one({"chat_id": chat_id})


async def get_user_channels(owner_id):
    cursor = channels_col.find({
        "owner_id": owner_id,
        "active": True
    })
    return await cursor.to_list(length=None)


async def remove_channel(chat_id, owner_id):
    result = await channels_col.update_one(
        {
            "chat_id": chat_id,
            "owner_id": owner_id
        },
        {
            "$set": {
                "active": False,
                "updated_at": current_time()
            }
        }
    )
    if result.matched_count > 0:
        await jobs_col.update_one(
            {"chat_id": chat_id, "owner_id": owner_id},
            {"$set": {"status": "stopped", "updated_at": current_time()}}
        )
        return True
    return False


async def save_dm_settings(chat_id, owner_id, message):
    result = await channels_col.update_one(
        {
            "chat_id": chat_id,
            "owner_id": owner_id
        },
        {
            "$set": {
                "dm_message": message,
                "updated_at": current_time()
            }
        }
    )
    return result.matched_count > 0


async def get_dm_settings(chat_id):
    channel = await get_channel(chat_id)
    if channel:
        return channel.get("dm_message")
    return None


async def clear_dm_settings(chat_id, owner_id):
    result = await channels_col.update_one(
        {"chat_id": chat_id, "owner_id": owner_id},
        {
            "$unset": {"dm_message": ""},
            "$set": {"updated_at": current_time()}
        }
    )
    return result.matched_count > 0


async def save_approval_job(chat_id, owner_id, status="running"):
    await jobs_col.update_one(
        {"chat_id": chat_id},
        {
            "$set": {
                "owner_id": owner_id,
                "status": status,
                "updated_at": current_time()
            },
            "$setOnInsert": {
                "approved": 0,
                "created_at": current_time()
            }
        },
        upsert=True
    )


async def update_job_status(chat_id, status):
    await jobs_col.update_one(
        {"chat_id": chat_id},
        {
            "$set": {
                "status": status,
                "updated_at": current_time()
            }
        }
    )


async def get_approval_job(chat_id):
    return await jobs_col.find_one({"chat_id": chat_id})


async def get_running_jobs():
    cursor = jobs_col.find({"status": "running"})
    return await cursor.to_list(length=None)


async def increment_approved(chat_id, count=1):
    await jobs_col.update_one(
        {"chat_id": chat_id},
        {
            "$inc": {"approved": count},
            "$set": {"updated_at": current_time()}
        }
    )


async def increment_auto_approved(chat_id, count=1):
    await channels_col.update_one(
        {"chat_id": chat_id},
        {
            "$inc": {"auto_approved": count},
            "$set": {"updated_at": current_time()}
        }
    )


async def get_statistics(owner_id):
    total_channels = await channels_col.count_documents({
        "owner_id": owner_id,
        "active": True
    })

    total_jobs = await jobs_col.count_documents({
        "owner_id": owner_id
    })

    bulk_result = await jobs_col.aggregate([
        {"$match": {"owner_id": owner_id}},
        {"$group": {"_id": None, "total": {"$sum": "$approved"}}}
    ]).to_list(length=1)

    auto_result = await channels_col.aggregate([
        {"$match": {"owner_id": owner_id}},
        {"$group": {"_id": None, "total": {"$sum": "$auto_approved"}}}
    ]).to_list(length=1)

    bulk_approved = bulk_result[0]["total"] if bulk_result else 0
    auto_approved = auto_result[0]["total"] if auto_result else 0

    return {
        "channels": total_channels,
        "jobs": total_jobs,
        "approved": bulk_approved + auto_approved
    }


async def close_database():
    mongo_client.close()
