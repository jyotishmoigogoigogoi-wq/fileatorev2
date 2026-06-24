"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                          🎯 YoriFile Bot Configuration                       ║
║                          Ultimate File Store Solution                        ║
║                              by @YorichiiPrime                               ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================================ #
#                            CORE CONFIGURATION                                #
# ============================================================================ #

# Bot Token from @BotFather
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# MongoDB Atlas Connection URI
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb+srv://username:password@cluster.mongodb.net/yorifile")

# Webhook URL for Vercel deployment
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "https://your-domain.vercel.app")

# Flask Secret Key for sessions
SECRET_KEY = os.getenv("SECRET_KEY", "yorifile-super-secret-key-2026")

# ============================================================================ #
#                            ADMIN CONFIGURATION                               #
# ============================================================================ #

# Primary Owner
OWNER_ID = 7728424218

# Additional Admin IDs (comma-separated in env)
ADMIN_IDS = [OWNER_ID]
admin_ids_str = os.getenv("ADMIN_IDS", str(OWNER_ID))
if admin_ids_str:
    try:
        ADMIN_IDS = [int(x.strip()) for x in admin_ids_str.split(",") if x.strip()]
    except ValueError:
        ADMIN_IDS = [OWNER_ID]

# ============================================================================ #
#                            BOT SETTINGS                                      #
# ============================================================================ #

# Bot Information
BOT_USERNAME = "YorichiiFileBot"  # Update after creating bot via @BotFather
BOT_NAME = "YoriFile"
BOT_VERSION = "3.0.0"

# File Storage Settings
MAX_FILE_SIZE = 2097152000  # 2GB (Telegram limit)
MAX_FILES_PER_USER = 500
MAX_KEY_LENGTH = 8
KEY_CHARSET = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789"  # Removed confusing chars

# Pagination
FILES_PER_PAGE = 10
USERS_PER_PAGE = 15
SEARCH_RESULTS_PER_PAGE = 15

# ============================================================================ #
#                            LINK SETTINGS                                     #
# ============================================================================ #

# Expiry Options (in hours)
EXPIRY_OPTIONS = {
    "1h": 1,
    "6h": 6,
    "12h": 12,
    "24h": 24,
    "7d": 24 * 7,
    "30d": 24 * 30,
    "90d": 24 * 90
}

# Default expiry for non-premium users (24 hours)
DEFAULT_EXPIRY_HOURS = 24

# Rate Limiting
RATE_LIMIT_REQUESTS = 30
RATE_LIMIT_WINDOW = 60  # seconds

# ============================================================================ #
#                            PREMIUM SETTINGS                                  #
# ============================================================================ #

PREMIUM_FEATURES = {
    "unlimited_expiry": True,
    "custom_branding": True,
    "batch_100_links": True,
    "priority_support": True,
    "custom_domain": True,
    "no_ads": True,
    "extended_storage": True
}

# ============================================================================ #
#                            DATABASE CONFIGURATION                            #
# ============================================================================ #

# MongoDB Settings
DB_NAME = "yorifile_bot"
COLLECTIONS = {
    "files": "files",
    "users": "users",
    "logs": "activity_logs",
    "achievements": "achievements"
}

# ============================================================================ #
#                            UI/UX CONFIGURATION                               #
# ============================================================================ #

# Button Colors (Hex codes for reference)
BUTTON_COLORS = {
    "primary": "🔵",
    "success": "🟢",
    "danger": "🔴",
    "warning": "🟡",
    "info": "ℹ️",
    "star": "⭐",
    "purple": "🟣"
}

# Emoji Library
EMOJIS = {
    "file": "📁",
    "upload": "📤",
    "download": "📥",
    "link": "🔗",
    "key": "🔑",
    "star": "⭐",
    "target": "🎯",
    "stats": "📊",
    "trophy": "🏆",
    "folder": "📂",
    "search": "🔍",
    "delete": "🗑️",
    "edit": "✏️",
    "share": "📲",
    "clock": "⏰",
    "lock": "🔒",
    "unlock": "🔓",
    "pin": "📌",
    "heart": "❤️",
    "check": "✅",
    "cross": "❌",
    "warning": "⚠️",
    "info": "💡",
    "fire": "🔥",
    "gem": "💎",
    "rocket": "🚀",
    "sparkles": "✨",
    "crown": "👑",
    "medal": "🎖️",
    "bolt": "⚡",
    "shield": "🛡️",
    "wizard": "🧙",
    "user": "👤",
    "users": "👥",
    "ban": "🚫",
    "unban": "✅",
    "broadcast": "📢",
    "premium": "👑",
    "settings": "⚙️",
    "back": "◀️",
    "next": "▶️",
    "refresh": "🔄",
    "copy": "📋",
    "clone": "🪄",
    "eye": "👁️",
    "chart": "📈",
    "calendar": "📅",
    "tag": "🏷️",
    "gift": "🎁",
    "magic": "🪄"
}

# Welcome Message Template
WELCOME_MESSAGE = """
🎉 *Welcome to {bot_name}!*

Your *ULTIMATE* file storage solution on Telegram! 🚀

━━━━━━━━━━━━━━━━━━━━
✨ *What I can do:*
• 📤 Upload any file instantly
• 🔗 Generate shareable links
• 🔒 Password protect files
• ⏰ Set expiry timers
• 📂 Organize with folders
• ⭐ Mark favorites & pin important
• 🔍 Search your files easily
━━━━━━━━━━━━━━━━━━━━

🏆 *Creator:* @{creator}
📯 *Federation:* {federation}

Click below to get started!
"""

# ============================================================================ #
#                            ACHIEVEMENT DEFINITIONS                           #
# ============================================================================ #

ACHIEVEMENTS = {
    "first_upload": {"name": "🎯 First Steps", "desc": "Upload your first file", "icon": "🎯"},
    "upload_10": {"name": "📁 Collector", "desc": "Upload 10 files", "icon": "📂"},
    "upload_50": {"name": "🏆 Vault Master", "desc": "Upload 50 files", "icon": "🏆"},
    "upload_100": {"name": "💎 Elite Storer", "desc": "Upload 100 files", "icon": "💎"},
    "download_10": {"name": "📥 Downloader", "desc": "Download 10 files", "icon": "📥"},
    "share_5": {"name": "📢 Sharer", "desc": "Share 5 files", "icon": "📢"},
    "folder_creator": {"name": "🗂️ Organizer", "desc": "Create your first folder", "icon": "🗂️"},
    "first_password": {"name": "🔐 Security Pro", "desc": "Use password protection", "icon": "🔐"},
    "streak_7": {"name": "🔥 Week Warrior", "desc": "7-day upload streak", "icon": "🔥"},
    "streak_30": {"name": "⚡ Monthly Legend", "desc": "30-day upload streak", "icon": "⚡"},
    "premium_user": {"name": "👑 Royal User", "desc": "Become a premium user", "icon": "👑"},
    "first_expire_link": {"name": "⏰ Timekeeper", "desc": "Create an expiring link", "icon": "⏰"}
}

# ============================================================================ #
#                            HELPER FUNCTIONS                                  #
# ============================================================================ #

def get_file_link(key: str) -> str:
    """Generate the shareable link for a file key"""
    return f"https://t.me/{BOT_USERNAME}?start={key}"

def format_file_size(size_bytes: int) -> str:
    """Format bytes to human readable size"""
    if size_bytes < 1024:
        return f"{size_bytes}B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f}KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024 ** 2):.1f}MB"
    else:
        return f"{size_bytes / (1024 ** 3):.2f}GB"

def is_admin(user_id: int) -> bool:
    """Check if user is admin"""
    return user_id in ADMIN_IDS

def is_owner(user_id: int) -> bool:
    """Check if user is the owner"""
    return user_id == OWNER_ID

def get_owner_username() -> str:
    """Get the bot creator's username"""
    return "YorichiiPrime"

def get_federation_link() -> str:
    """Get the federation link"""
    return "@YoriFederation"

# ============================================================================ #
#                            EXPORT CONFIG                                     #
# ============================================================================ #

__all__ = [
    "BOT_TOKEN", "MONGODB_URI", "WEBHOOK_URL", "SECRET_KEY",
    "OWNER_ID", "ADMIN_IDS", "BOT_USERNAME", "BOT_NAME", "BOT_VERSION",
    "MAX_FILE_SIZE", "MAX_FILES_PER_USER", "MAX_KEY_LENGTH", "KEY_CHARSET",
    "FILES_PER_PAGE", "USERS_PER_PAGE", "SEARCH_RESULTS_PER_PAGE",
    "EXPIRY_OPTIONS", "DEFAULT_EXPIRY_HOURS", "RATE_LIMIT_REQUESTS", "RATE_LIMIT_WINDOW",
    "PREMIUM_FEATURES", "DB_NAME", "COLLECTIONS", "BUTTON_COLORS", "EMOJIS",
    "WELCOME_MESSAGE", "ACHIEVEMENTS", "get_file_link", "format_file_size",
    "is_admin", "is_owner", "get_owner_username", "get_federation_link"
]