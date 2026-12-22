🤖 Auto Approval Bot

A Telegram Auto Approval Bot that automatically approves join requests in channels and groups and sends users an instant DM notification after successful approval.

Features

- Automatic join request approval
- Custom approval DM messages
- Multiple channel support
- Bulk approval service
- Pause, resume and stop bulk approval
- Approval statistics
- Owner broadcast system
- Daily owner notification
- MongoDB database support
- Render deployment support
- Health check endpoint

Requirements

- Python 3.10+
- Telegram API ID
- Telegram API Hash
- Telegram Bot Token
- MongoDB connection URL
- Telegram Owner ID

Environment Variables

Set these variables in Render:

- "API_ID"
- "API_HASH"
- "BOT_TOKEN"
- "OWNER_ID"
- "MONGO_URL"
- "DB_NAME"
- "TIMEZONE"
- "APPROVAL_BATCH_SIZE"
- "APPROVAL_INTERVAL"

Installation

pip install -r requirements.txt
python main.py

Deployment

This bot is configured for deployment on Render using "render.yaml".

Make sure all required environment variables are configured in Render before starting the bot.

Important

The bot must be an administrator in your channel or group with Invite Users permission.

Users must start the bot privately before it can send them direct messages.