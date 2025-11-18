from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
from .config import settings

class Database:
    client: Optional[AsyncIOMotorClient] = None
    db = None

database = Database()

async def connect_to_mongo():
    """Connect to MongoDB."""
    try:
        database.client = AsyncIOMotorClient(settings.MONGODB_URL)
        database.db = database.client[settings.MONGODB_DB_NAME]

        # Test connection
        await database.client.admin.command('ping')
        print(f"✓ Connected to MongoDB: {settings.MONGODB_DB_NAME}")
    except Exception as e:
        print(f"✗ Failed to connect to MongoDB: {e}")
        print("  Running in no-database mode - logs will not be persisted")

async def close_mongo_connection():
    """Close MongoDB connection."""
    if database.client:
        database.client.close()
        print("✓ MongoDB connection closed")

def get_database():
    """Get database instance."""
    return database.db
