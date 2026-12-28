# 🤖 Telegram Auto Approval Bot

A multi-channel Telegram bot that automatically approves new join requests in channels and groups. It also provides a controlled bulk-approval manager for requests that were already pending.

## Features

- Automatically approve new join requests for connected channels and groups.
- Send a configurable welcome DM **only for newly auto-approved join requests**.
- Bulk-approve existing pending requests in batches.
- Default bulk speed: **20 requests per 10 seconds**.
- Pause, resume, stop, and refresh bulk-approval jobs.
- Per-owner channel dashboard and approval statistics.
- Set or reset the approval DM message for each channel.
- Disconnect a channel from the dashboard.
- Owner panel with bot statistics, user count, status, and broadcast.
- Daily owner message at 08:00 using the configured timezone.
- MongoDB persistence and startup recovery for running bulk jobs.
- Render health-check endpoint at `/health`.

## Important DM behavior

- Users must have started the bot privately before Telegram allows the bot to DM them.
- Bulk approval of old pending requests does **not** send DMs.
- The welcome DM is attempted only after a new join request is successfully approved.
- A failed DM does not undo a successful join-request approval.

## Requirements

- Python 3.10+
- Telegram API ID and API Hash
- Telegram Bot Token
- MongoDB connection URL
- Telegram Owner ID

## Environment variables

Configure these in Render. Existing variable names are retained.

| Variable | Required | Default / purpose |
|---|---:|---|
| `API_ID` | Yes | Telegram API ID |
| `API_HASH` | Yes | Telegram API Hash |
| `BOT_TOKEN` | Yes | Bot token |
| `OWNER_ID` | Yes | Telegram numeric owner ID |
| `MONGO_URL` | Yes | MongoDB connection string |
| `DB_NAME` | No | `auto_approval_bot` |
| `TIMEZONE` | No | `Asia/Kolkata` |
| `APPROVAL_BATCH_SIZE` | No | `20` pending requests per batch |
| `APPROVAL_INTERVAL` | No | `10` seconds between batches |
| `PORT` | No | `10000` (provided by Render) |

## Commands

| Command | Description |
|---|---|
| `/start` | Register and open the welcome screen |
| `/dashboard` or `/panel` | Open the dashboard |
| `/help` | Show setup help |
| `/addchannel CHAT_ID` | Connect a channel or group |
| `/setdm CHAT_ID message` | Set a custom approval DM |
| `/owner` | Open the owner panel (owner only) |
| Reply to a message with `/broadcast` | Broadcast the replied message (owner only) |

## Setup

1. Add the bot to your channel or group as an administrator.
2. Enable the **Invite Users** permission.
3. Open the bot privately and send `/start`.
4. Open **Add Channel** and connect the chat with its numeric ID.
5. Configure the welcome message in **DM Settings** if required.
6. Use **Pending Requests** to manage old pending requests separately.

## Local installation

```bash
pip install -r requirements.txt
python main.py
```

## Render deployment

The repository includes `render.yaml`. Create or update the Render service from the repository and set the required environment variables in the Render dashboard. The health endpoint is `/health`.

## Notes

- The bot must remain an administrator with Invite Users permission.
- The bot cannot DM a user who has not started it privately.
- Telegram API limits and FloodWait responses may affect bulk approval speed.
- Test the bot with a test channel and a small number of join requests before using it on a large channel.
- MongoDB and Telegram credentials must be kept private; never commit them to the repository.
