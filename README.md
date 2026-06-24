# 🎯 YoriFile Bot
## The ULTIMATE Telegram File Store & Share Solution

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/Flask-3.0.0-green.svg" alt="Flask">
  <img src="https://img.shields.io/badge/MongoDB-Atlas-orange.svg" alt="MongoDB">
  <img src="https://img.shields.io/badge/Vercel-Deploy-black.svg" alt="Vercel">
</p>

---

## 🤖 About

**YoriFile** is the ultimate file storage solution for Telegram. Upload any file, generate shareable links, and manage your files with style!

### ✨ Features

- 📤 **Instant Upload** - Upload any file type instantly
- 🔗 **Shareable Links** - Generate unique, short links
- 🔒 **Password Protection** - Secure your files
- ⏰ **Expiring Links** - Set automatic expiry (1h to 90 days)
- 🎯 **One-Time Links** - Single-use download links
- 📂 **Folders** - Organize your files
- 🏷️ **Tags** - Label and categorize
- ⭐ **Favorites & Pinning** - Quick access to important files
- 🔍 **Search** - Find files instantly
- 📊 **Statistics** - Track uploads and downloads
- 🏆 **Achievements** - Gamified experience
- 👑 **Premium System** - Exclusive features for premium users

---

## 🚀 Quick Start

### Prerequisites

1. Python 3.11+
2. MongoDB Atlas account
3. Telegram Bot from @BotFather

### Installation

```bash
# Clone or download the project
cd yorifile-bot

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
```

### Configuration

Edit `.env` file with your credentials:

```env
BOT_TOKEN=your_bot_token_from_botfather
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/yorifile
WEBHOOK_URL=https://your-vercel-app.vercel.app
ADMIN_IDS=7728424218
SECRET_KEY=your-random-secret-key
```

### Local Development

```bash
# Set webhook locally (using ngrok)
ngrok http 5000

# Export webhook URL
export WEBHOOK_URL=https://your-ngrok-url.ngrok.io

# Run the bot
python -m flask --app api/webhook run --debug
```

### Deploy to Vercel

1. Push code to GitHub
2. Connect repo to Vercel
3. Add environment variables
4. Deploy!

### Set Webhook

```bash
curl -X POST "https://api.telegram.org/bot<YOUR_TOKEN>/setWebhook?url=<YOUR_VERCEL_URL>/webhook"
```

---

## 📁 Project Structure

```
yorifile-bot/
├── api/
│   └── webhook.py          # Main bot logic (Flask webhook handler)
├── config.py               # Configuration & constants
├── database.py             # MongoDB operations
├── requirements.txt        # Python dependencies
├── vercel.json            # Vercel configuration
└── README.md              # This file
```

---

## 🎨 Commands Reference

### User Commands

| Command | Description |
|---------|-------------|
| `/start` | Start the bot |
| `/help` | Show help |
| `/myfiles [page]` | List your files |
| `/search query` | Search files |
| `/mystats` | Your statistics |
| `/export` | Export all links |
| `/tag KEY tag1 tag2` | Add tags |
| `/folder [name]` | Manage folders |
| `/onetime KEY` | One-time link |
| `/expire KEY time` | Set expiry |
| `/password KEY pass` | Password protect |
| `/clone KEY` | Clone file |
| `/refresh KEY` | New key |
| `/pin KEY` | Pin file |
| `/favorite KEY` | Favorite file |
| `/rename KEY name` | Rename file |
| `/delete KEY` | Delete file |
| `/share KEY "msg"` | Share with message |
| `/range N` | Generate N keys |

### Admin Commands

| Command | Description |
|---------|-------------|
| `/admin stats` | System statistics |
| `/admin users [page]` | List users |
| `/admin logs` | Recent activity |
| `/broadcast message` | Send to all users |
| `/ban USER_ID reason` | Ban user |
| `/unban USER_ID` | Unban user |
| `/premium USER_ID` | Grant premium |

---

## 💾 Database Schema

### Files Collection

```json
{
  "file_key": "aB3xZ9",
  "file_id": "AgACAgUAA...",
  "file_name": "report.pdf",
  "file_size": 2048576,
  "mime_type": "application/pdf",
  "uploader_id": 7728424218,
  "uploader_name": "Yorichii",
  "created_at": "2026-06-24T10:30:00Z",
  "download_count": 0,
  "is_one_time": false,
  "used": false,
  "expires_at": null,
  "password_hash": null,
  "tags": [],
  "folder": null,
  "is_favorite": false,
  "is_pinned": false
}
```

### Users Collection

```json
{
  "user_id": 7728424218,
  "username": "YorichiiPrime",
  "first_name": "Yorichii",
  "is_admin": true,
  "is_banned": false,
  "is_premium": true,
  "joined_at": "2026-06-24T10:30:00Z",
  "upload_count": 0,
  "download_count": 0,
  "settings": {
    "notifications": true,
    "theme": "dark"
  },
  "streak": {
    "current": 0,
    "longest": 0
  },
  "achievements": []
}
```

---

## 🏆 Achievements

| Achievement | Icon | Description |
|-------------|------|-------------|
| First Steps | 🎯 | Upload your first file |
| Collector | 📂 | Upload 10 files |
| Vault Master | 🏆 | Upload 50 files |
| Elite Storer | 💎 | Upload 100 files |
| Downloader | 📥 | Download 10 files |
| Sharer | 📢 | Share 5 files |
| Organizer | 🗂️ | Create your first folder |
| Security Pro | 🔐 | Use password protection |
| Week Warrior | 🔥 | 7-day upload streak |
| Monthly Legend | ⚡ | 30-day upload streak |
| Royal User | 👑 | Become a premium user |
| Timekeeper | ⏰ | Create an expiring link |

---

## 🔧 Troubleshooting

### Common Issues

1. **Webhook not working**: Ensure your Vercel URL is accessible and HTTPS
2. **MongoDB connection failed**: Check your connection string
3. **Bot not responding**: Verify the bot token is correct

### Debug Mode

Enable debug logging by setting `DEBUG=True` in your environment.

---

## 📜 License

This project is created by **@YorichiiPrime** for the **@YoriFederation**.

All rights reserved © 2026

---

## 🤝 Contributing

Contributions are welcome! Please create a pull request or contact @YorichiiPrime.

---

<p align="center">
  Made with ❤️ by <a href="https://t.me/YorichiiPrime">@YorichiiPrime</a>
  <br>
  Part of <a href="https://t.me/YoriFederation">@YoriFederation</a>
</p>