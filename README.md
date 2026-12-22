# auto-approval-Bot
A Telegram Auto Approval Bot that automatically approves join requests in channels and groups and sends users an instant DM notification after successful approval.

# 🤖 Auto Approval Bot

A Telegram bot designed to automatically approve join requests
in channels and groups.

## Features

- Automatic join request approval
- Custom approval DM messages
- Multiple channel support
- Bulk approval service
- Pending request service
- Approval statistics
- Owner broadcast system
- Daily owner notification
- MongoDB database support
- Render deployment support
- Health check endpoint

## Requirements

- Python 3.10+
- Telegram API ID
- Telegram API Hash
- Telegram Bot Token
- MongoDB connection URL
- Telegram Owner ID

## Environment Variables

Set these variables in Render:

- API_ID
- API_HASH
- BOT_TOKEN
- OWNER_ID
- MONGO_URL
- DB_NAME
- TIMEZONE

## Installation

```bash
pip install -r requirements.txt
python main.py