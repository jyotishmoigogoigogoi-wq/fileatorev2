"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                          💾 YoriFile Database Module                         ║
║                        MongoDB Operations with Pooling                       ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import random
import string
import hashlib
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Tuple
import bcrypt
from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from pymongo.errors import PyMongoError, DuplicateKeyError, ConnectionFailure
from pymongo.collection import Collection
from pymongo.database import Database
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import config
try:
    from config import (
        MONGODB_URI, DB_NAME, COLLECTIONS, KEY_CHARSET, MAX_KEY_LENGTH,
        ADMIN_IDS, OWNER_ID, format_file_size
    )
except ImportError:
    from .config import (
        MONGODB_URI, DB_NAME, COLLECTIONS, KEY_CHARSET, MAX_KEY_LENGTH,
        ADMIN_IDS, OWNER_ID, format_file_size
    )

# ============================================================================ #
#                           DATABASE CONNECTION                                #
# ============================================================================ #

class DatabaseConnection:
    """Singleton database connection manager with connection pooling"""
    
    _instance = None
    _client = None
    _db = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self._connect()
    
    def _connect(self):
        """Establish MongoDB connection with retry logic"""
        max_retries = 5
        retry_delay = 1
        
        for attempt in range(max_retries):
            try:
                self._client = MongoClient(
                    MONGODB_URI,
                    maxPoolSize=50,
                    minPoolSize=10,
                    serverSelectionTimeoutMS=5000,
                    connectTimeoutMS=10000,
                    socketTimeoutMS=30000
                )
                # Test connection
                self._client.admin.command('ping')
                self._db = self._client[DB_NAME]
                logger.info("✅ MongoDB connected successfully")
                
                # Initialize collections and indexes
                self._setup_indexes()
                return
                
            except ConnectionFailure as e:
                logger.warning(f"⚠️ Connection attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay * (2 ** attempt))
                else:
                    logger.error("❌ Failed to connect to MongoDB after all retries")
                    raise
        
    def _setup_indexes(self):
        """Create necessary indexes for optimal performance"""
        try:
            # Files collection indexes
            files = self._db[COLLECTIONS["files"]]
            files.create_index("file_key", unique=True)
            files.create_index("uploader_id")
            files.create_index("created_at")
            files.create_index([("file_name", TEXT)])
            files.create_index([("tags", TEXT)])
            files.create_index("folder")
            files.create_index("is_favorite")
            files.create_index("is_pinned")
            files.create_index("expires_at")
            
            # Users collection indexes
            users = self._db[COLLECTIONS["users"]]
            users.create_index("user_id", unique=True)
            users.create_index("is_admin")
            users.create_index("is_banned")
            users.create_index("is_premium")
            users.create_index("joined_at")
            
            # Logs collection indexes
            logs = self._db[COLLECTIONS["logs"]]
            logs.create_index("timestamp")
            logs.create_index("user_id")
            logs.create_index("action_type")
            
            logger.info("✅ Database indexes created successfully")
            
        except PyMongoError as e:
            logger.error(f"❌ Failed to create indexes: {e}")
    
    @property
    def db(self) -> Database:
        """Get database instance"""
        if self._db is None:
            self._connect()
        return self._db
    
    def close(self):
        """Close database connection"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            logger.info("🔌 Database connection closed")

# Global database instance
_db_instance = None

def get_db() -> DatabaseConnection:
    """Get or create database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseConnection()
    return _db_instance

# ============================================================================ #
#                           KEY GENERATOR                                      #
# ============================================================================ #

def generate_unique_key(length: int = MAX_KEY_LENGTH) -> str:
    """Generate a unique random key"""
    db = get_db()
    max_attempts = 100
    
    for _ in range(max_attempts):
        key = ''.join(random.choices(KEY_CHARSET, k=length))
        
        # Check if key exists
        if not db.db[COLLECTIONS["files"]].find_one({"file_key": key}):
            return key
    
    # If all attempts failed, try with longer key
    return generate_unique_key(length + 1)

# ============================================================================ #
#                           PASSWORD HASHING                                   #
# ============================================================================ #

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash"""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False

# ============================================================================ #
#                           USER OPERATIONS                                    #
# ============================================================================ #

def create_user(user_data: Dict[str, Any]) -> bool:
    """Create a new user or update existing"""
    db = get_db()
    
    user_id = user_data.get("user_id")
    username = user_data.get("username", "")
    first_name = user_data.get("first_name", "User")
    
    user_doc = {
        "user_id": user_id,
        "username": username,
        "first_name": first_name,
        "is_admin": user_id in ADMIN_IDS,
        "is_owner": user_id == OWNER_ID,
        "is_banned": False,
        "is_premium": False,
        "premium_expires": None,
        "joined_at": datetime.utcnow(),
        "last_active": datetime.utcnow(),
        "upload_count": 0,
        "download_count": 0,
        "share_count": 0,
        "settings": {
            "notifications": True,
            "theme": "dark",
            "default_expiry": "24h"
        },
        "streak": {
            "current": 0,
            "longest": 0,
            "last_upload_date": None
        },
        "achievements": [],
        "total_size_uploaded": 0
    }
    
    try:
        db.db[COLLECTIONS["users"]].update_one(
            {"user_id": user_id},
            {"$set": user_doc, "$setOnInsert": {"joined_at": datetime.utcnow()}},
            upsert=True
        )
        return True
    except PyMongoError as e:
        logger.error(f"❌ Failed to create user: {e}")
        return False

def get_user(user_id: int) -> Optional[Dict[str, Any]]:
    """Get user by ID"""
    db = get_db()
    return db.db[COLLECTIONS["users"]].find_one({"user_id": user_id})

def update_user_activity(user_id: int) -> bool:
    """Update user's last active timestamp"""
    db = get_db()
    try:
        db.db[COLLECTIONS["users"]].update_one(
            {"user_id": user_id},
            {"$set": {"last_active": datetime.utcnow()}}
        )
        return True
    except PyMongoError:
        return False

def increment_user_stat(user_id: int, stat: str, amount: int = 1) -> bool:
    """Increment a user's statistic"""
    db = get_db()
    try:
        db.db[COLLECTIONS["users"]].update_one(
            {"user_id": user_id},
            {"$inc": {stat: amount}}
        )
        return True
    except PyMongoError:
        return False

def ban_user(user_id: int, reason: str = "") -> bool:
    """Ban a user"""
    db = get_db()
    try:
        db.db[COLLECTIONS["users"]].update_one(
            {"user_id": user_id},
            {"$set": {"is_banned": True, "ban_reason": reason, "banned_at": datetime.utcnow()}}
        )
        return True
    except PyMongoError:
        return False

def unban_user(user_id: int) -> bool:
    """Unban a user"""
    db = get_db()
    try:
        db.db[COLLECTIONS["users"]].update_one(
            {"user_id": user_id},
            {"$set": {"is_banned": False, "ban_reason": None, "banned_at": None}}
        )
        return True
    except PyMongoError:
        return False

def set_premium(user_id: int, expires: Optional[datetime] = None) -> bool:
    """Set user as premium"""
    db = get_db()
    try:
        db.db[COLLECTIONS["users"]].update_one(
            {"user_id": user_id},
            {"$set": {"is_premium": True, "premium_expires": expires}}
        )
        return True
    except PyMongoError:
        return False

def add_achievement(user_id: int, achievement_id: str) -> bool:
    """Add an achievement to user"""
    db = get_db()
    try:
        db.db[COLLECTIONS["users"]].update_one(
            {"user_id": user_id},
            {"$addToSet": {"achievements": achievement_id}}
        )
        return True
    except PyMongoError:
        return False

def get_all_users(skip: int = 0, limit: int = 50) -> List[Dict]:
    """Get all users with pagination"""
    db = get_db()
    try:
        return list(db.db[COLLECTIONS["users"]].find(
            {}, {"_id": 0}
        ).sort("joined_at", DESCENDING).skip(skip).limit(limit))
    except PyMongoError:
        return []

def get_user_count() -> int:
    """Get total user count"""
    db = get_db()
    try:
        return db.db[COLLECTIONS["users"]].count_documents({})
    except PyMongoError:
        return 0

def get_all_user_ids() -> List[int]:
    """Get all user IDs for broadcasting"""
    db = get_db()
    try:
        return [doc["user_id"] for doc in db.db[COLLECTIONS["users"]].find(
            {"is_banned": False}, {"user_id": 1}
        )]
    except PyMongoError:
        return []

# ============================================================================ #
#                           FILE OPERATIONS                                    #
# ============================================================================ #

def create_file(file_data: Dict[str, Any]) -> Optional[str]:
    """Create a new file entry and return the key"""
    db = get_db()
    
    file_key = generate_unique_key()
    
    file_doc = {
        "file_key": file_key,
        "file_id": file_data.get("file_id"),
        "file_name": file_data.get("file_name", "unknown"),
        "file_size": file_data.get("file_size", 0),
        "mime_type": file_data.get("mime_type", "unknown"),
        "uploader_id": file_data.get("uploader_id"),
        "uploader_name": file_data.get("uploader_name", "Unknown"),
        "created_at": datetime.utcnow(),
        "download_count": 0,
        "is_one_time": False,
        "used": False,
        "expires_at": None,
        "password_hash": None,
        "tags": [],
        "folder": None,
        "is_favorite": False,
        "is_pinned": False,
        "is_premium": False,
        "views": 0,
        "share_message": None
    }
    
    try:
        db.db[COLLECTIONS["files"]].insert_one(file_doc)
        
        # Update user stats
        increment_user_stat(file_data.get("uploader_id"), "upload_count")
        increment_user_stat(file_data.get("uploader_id"), "total_size_uploaded", file_data.get("file_size", 0))
        
        # Check achievements
        check_file_achievements(file_data.get("uploader_id"))
        
        return file_key
        
    except DuplicateKeyError:
        logger.warning(f"⚠️ Duplicate key generated, retrying...")
        return create_file(file_data)
    except PyMongoError as e:
        logger.error(f"❌ Failed to create file: {e}")
        return None

def get_file_by_key(file_key: str) -> Optional[Dict[str, Any]]:
    """Get file by its key"""
    db = get_db()
    return db.db[COLLECTIONS["files"]].find_one({"file_key": file_key})

def increment_file_download(file_key: str) -> bool:
    """Increment download count for a file"""
    db = get_db()
    try:
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            {"$inc": {"download_count": 1}}
        )
        
        # Get file info for user stats
        file_doc = get_file_by_key(file_key)
        if file_doc:
            increment_user_stat(file_doc.get("uploader_id"), "download_count")
        
        return result.modified_count > 0
    except PyMongoError:
        return False

def set_file_expiry(file_key: str, hours: int) -> bool:
    """Set expiration time for a file"""
    db = get_db()
    try:
        expires_at = datetime.utcnow() + timedelta(hours=hours)
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            {"$set": {"expires_at": expires_at}}
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def set_file_password(file_key: str, password: str) -> bool:
    """Set password protection for a file"""
    db = get_db()
    try:
        hashed = hash_password(password)
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            {"$set": {"password_hash": hashed}}
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def check_file_password(file_key: str, password: str) -> bool:
    """Check if password is correct"""
    file_doc = get_file_by_key(file_key)
    if not file_doc or not file_doc.get("password_hash"):
        return True  # No password set
    return verify_password(password, file_doc["password_hash"])

def set_one_time(file_key: str, enabled: bool = True) -> bool:
    """Set file as one-time download"""
    db = get_db()
    try:
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            {"$set": {"is_one_time": enabled, "used": False}}
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def mark_file_used(file_key: str) -> bool:
    """Mark one-time file as used"""
    db = get_db()
    try:
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key, "is_one_time": True},
            {"$set": {"used": True}}
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def add_tags(file_key: str, tags: List[str]) -> bool:
    """Add tags to a file"""
    db = get_db()
    try:
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            {"$addToSet": {"tags": {"$each": tags}}}
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def remove_tag(file_key: str, tag: str) -> bool:
    """Remove a tag from file"""
    db = get_db()
    try:
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            {"$pull": {"tags": tag}}
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def move_to_folder(file_key: str, folder: Optional[str]) -> bool:
    """Move file to folder"""
    db = get_db()
    try:
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            {"$set": {"folder": folder}}
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def toggle_favorite(file_key: str) -> bool:
    """Toggle file favorite status"""
    db = get_db()
    try:
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            [{"$set": {"is_favorite": {"$not": "$is_favorite"}}}]
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def toggle_pin(file_key: str) -> bool:
    """Toggle file pinned status"""
    db = get_db()
    try:
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            [{"$set": {"is_pinned": {"$not": "$is_pinned"}}}]
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def rename_file(file_key: str, new_name: str) -> bool:
    """Rename a file"""
    db = get_db()
    try:
        # Sanitize filename
        safe_name = "".join(c for c in new_name if c.isalnum() or c in "._- ")
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            {"$set": {"file_name": safe_name}}
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def delete_file(file_key: str, user_id: int = None) -> bool:
    """Delete a file"""
    db = get_db()
    try:
        query = {"file_key": file_key}
        if user_id:
            query["uploader_id"] = user_id
        
        result = db.db[COLLECTIONS["files"]].delete_one(query)
        return result.deleted_count > 0
    except PyMongoError:
        return False

def set_share_message(file_key: str, message: str) -> bool:
    """Set custom share message"""
    db = get_db()
    try:
        result = db.db[COLLECTIONS["files"]].update_one(
            {"file_key": file_key},
            {"$set": {"share_message": message}}
        )
        return result.modified_count > 0
    except PyMongoError:
        return False

def clone_file(file_key: str, new_uploader_id: int, uploader_name: str) -> Optional[str]:
    """Clone a file with new key"""
    original = get_file_by_key(file_key)
    if not original:
        return None
    
    new_data = {
        "file_id": original.get("file_id"),
        "file_name": original.get("file_name"),
        "file_size": original.get("file_size"),
        "mime_type": original.get("mime_type"),
        "uploader_id": new_uploader_id,
        "uploader_name": uploader_name,
        "file_size": original.get("file_size"),
        "folder": None,
        "tags": [],
        "is_one_time": False,
        "used": False,
        "expires_at": None,
        "password_hash": None,
        "is_favorite": False,
        "is_pinned": False
    }
    
    return create_file(new_data)

def is_file_expired(file_key: str) -> bool:
    """Check if file has expired"""
    file_doc = get_file_by_key(file_key)
    if not file_doc:
        return True
    if file_doc.get("expires_at"):
        return datetime.utcnow() > file_doc["expires_at"]
    return False

def is_file_available(file_key: str) -> Tuple[bool, str]:
    """Check if file is available for download"""
    file_doc = get_file_by_key(file_key)
    
    if not file_doc:
        return False, "❌ File not found or has been deleted."
    
    if is_file_expired(file_key):
        return False, "⏰ This file has expired and is no longer available."
    
    if file_doc.get("is_one_time") and file_doc.get("used"):
        return False, "🚫 This one-time link has already been used."
    
    return True, ""

# ============================================================================ #
#                           QUERY OPERATIONS                                   #
# ============================================================================ #

def get_user_files(
    user_id: int,
    page: int = 1,
    per_page: int = 10,
    folder: Optional[str] = None,
    favorites_only: bool = False
) -> Tuple[List[Dict], int]:
    """Get user's files with pagination"""
    db = get_db()
    
    query = {"uploader_id": user_id}
    
    if folder is not None:
        query["folder"] = folder if folder else None
    
    if favorites_only:
        query["is_favorite"] = True
    
    try:
        total = db.db[COLLECTIONS["files"]].count_documents(query)
        skip = (page - 1) * per_page
        
        files = list(db.db[COLLECTIONS["files"]].find(
            query,
            {"_id": 0}
        ).sort([
            ("is_pinned", DESCENDING),
            ("created_at", DESCENDING)
        ]).skip(skip).limit(per_page))
        
        return files, total
        
    except PyMongoError:
        return [], 0

def get_user_folders(user_id: int) -> List[str]:
    """Get all folders for a user"""
    db = get_db()
    try:
        folders = db.db[COLLECTIONS["files"]].distinct(
            "folder",
            {"uploader_id": user_id, "folder": {"$ne": None}}
        )
        return [f for f in folders if f]
    except PyMongoError:
        return []

def search_files(user_id: int, query: str, page: int = 1, per_page: int = 15) -> Tuple[List[Dict], int]:
    """Search user's files"""
    db = get_db()
    
    search_query = {
        "uploader_id": user_id,
        "$or": [
            {"file_name": {"$regex": query, "$options": "i"}},
            {"tags": {"$regex": query, "$options": "i"}}
        ]
    }
    
    try:
        total = db.db[COLLECTIONS["files"]].count_documents(search_query)
        skip = (page - 1) * per_page
        
        files = list(db.db[COLLECTIONS["files"]].find(
            search_query,
            {"_id": 0}
        ).sort("created_at", DESCENDING).skip(skip).limit(per_page))
        
        return files, total
        
    except PyMongoError:
        return [], 0

def get_recent_files(limit: int = 10) -> List[Dict]:
    """Get recently uploaded files (admin)"""
    db = get_db()
    try:
        return list(db.db[COLLECTIONS["files"]].find(
            {},
            {"_id": 0}
        ).sort("created_at", DESCENDING).limit(limit))
    except PyMongoError:
        return []

def get_file_stats() -> Dict[str, Any]:
    """Get overall file statistics"""
    db = get_db()
    try:
        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "total_files": {"$sum": 1},
                    "total_size": {"$sum": "$file_size"},
                    "total_downloads": {"$sum": "$download_count"},
                    "avg_size": {"$avg": "$file_size"}
                }
            }
        ]
        result = list(db.db[COLLECTIONS["files"]].aggregate(pipeline))
        
        if result:
            stats = result[0]
            return {
                "total_files": stats.get("total_files", 0),
                "total_size": stats.get("total_size", 0),
                "total_downloads": stats.get("total_downloads", 0),
                "avg_size": int(stats.get("avg_size", 0))
            }
        
        return {"total_files": 0, "total_size": 0, "total_downloads": 0, "avg_size": 0}
        
    except PyMongoError:
        return {"total_files": 0, "total_size": 0, "total_downloads": 0, "avg_size": 0}

def get_user_stats(user_id: int) -> Dict[str, Any]:
    """Get user's personal statistics"""
    user = get_user(user_id)
    if not user:
        return {}
    
    files, total = get_user_files(user_id, page=1, per_page=1000)
    
    return {
        "upload_count": user.get("upload_count", 0),
        "download_count": user.get("download_count", 0),
        "share_count": user.get("share_count", 0),
        "total_files": len(files),
        "total_size": user.get("total_size_uploaded", 0),
        "streak": user.get("streak", {}),
        "achievements": user.get("achievements", []),
        "is_premium": user.get("is_premium", False),
        "is_admin": user.get("is_admin", False),
        "joined_at": user.get("joined_at", datetime.utcnow())
    }

def export_user_links(user_id: int) -> str:
    """Export all user's file links as text"""
    files, _ = get_user_files(user_id, page=1, per_page=1000)
    
    from config import get_file_link, format_file_size
    
    lines = ["📋 Your YoriFile Links Export", "=" * 40, ""]
    
    for file in files:
        link = get_file_link(file["file_key"])
        size = format_file_size(file.get("file_size", 0))
        name = file.get("file_name", "Unknown")
        lines.append(f"📄 {name}")
        lines.append(f"   🔗 {link}")
        lines.append(f"   📊 {size} • {file.get('download_count', 0)} downloads")
        lines.append("")
    
    return "\n".join(lines)

# ============================================================================ #
#                           LOGGING OPERATIONS                                 #
# ============================================================================ #

def log_activity(
    user_id: int,
    action: str,
    details: Dict[str, Any] = None
) -> bool:
    """Log user activity"""
    db = get_db()
    
    log_entry = {
        "user_id": user_id,
        "action": action,
        "details": details or {},
        "timestamp": datetime.utcnow()
    }
    
    try:
        db.db[COLLECTIONS["logs"]].insert_one(log_entry)
        return True
    except PyMongoError:
        return False

def get_recent_logs(limit: int = 50) -> List[Dict]:
    """Get recent activity logs"""
    db = get_db()
    try:
        return list(db.db[COLLECTIONS["logs"]].find(
            {},
            {"_id": 0}
        ).sort("timestamp", DESCENDING).limit(limit))
    except PyMongoError:
        return []

# ============================================================================ #
#                           ACHIEVEMENT CHECKING                               #
# ============================================================================ #

def check_file_achievements(user_id: int):
    """Check and award file-related achievements"""
    user = get_user(user_id)
    if not user:
        return
    
    achievements = user.get("achievements", [])
    upload_count = user.get("upload_count", 0)
    
    to_award = []
    
    if upload_count >= 1 and "first_upload" not in achievements:
        to_award.append("first_upload")
    if upload_count >= 10 and "upload_10" not in achievements:
        to_award.append("upload_10")
    if upload_count >= 50 and "upload_50" not in achievements:
        to_award.append("upload_50")
    if upload_count >= 100 and "upload_100" not in achievements:
        to_award.append("upload_100")
    
    for achievement in to_award:
        add_achievement(user_id, achievement)
        log_activity(user_id, "achievement_unlocked", {"achievement": achievement})

# ============================================================================ #
#                           RATE LIMITING                                      #
# ============================================================================ #

_rate_limit_store = {}

def check_rate_limit(user_id: int, max_requests: int = 30, window: int = 60) -> bool:
    """Check if user is within rate limit"""
    now = time.time()
    key = f"rate_{user_id}"
    
    if key not in _rate_limit_store:
        _rate_limit_store[key] = []
    
    # Clean old entries
    _rate_limit_store[key] = [
        t for t in _rate_limit_store[key]
        if now - t < window
    ]
    
    if len(_rate_limit_store[key]) >= max_requests:
        return False
    
    _rate_limit_store[key].append(now)
    return True

# ============================================================================ #
#                           EXPORTS                                            #
# ============================================================================ #

__all__ = [
    "get_db", "DatabaseConnection",
    "generate_unique_key", "hash_password", "verify_password",
    "create_user", "get_user", "update_user_activity", "increment_user_stat",
    "ban_user", "unban_user", "set_premium", "add_achievement",
    "get_all_users", "get_user_count", "get_all_user_ids",
    "create_file", "get_file_by_key", "increment_file_download",
    "set_file_expiry", "set_file_password", "check_file_password",
    "set_one_time", "mark_file_used", "add_tags", "remove_tag",
    "move_to_folder", "toggle_favorite", "toggle_pin", "rename_file",
    "delete_file", "set_share_message", "clone_file",
    "is_file_expired", "is_file_available",
    "get_user_files", "get_user_folders", "search_files",
    "get_recent_files", "get_file_stats", "get_user_stats", "export_user_links",
    "log_activity", "get_recent_logs",
    "check_rate_limit"
]