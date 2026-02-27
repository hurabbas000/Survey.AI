from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
import os
from typing import Optional

# MongoDB connection
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://admin:password@localhost:27017/survey_platform?authSource=admin")
client: Optional[AsyncIOMotorClient] = None
database = None

async def get_database():
    """Get database instance"""
    global database
    if database is None:
        await init_db()
    return database

async def init_db():
    """Initialize database connection"""
    global client, database
    try:
        client = AsyncIOMotorClient(MONGODB_URL)
        # Test the connection
        await client.admin.command('ping')
        database = client.survey_platform
        print("✅ Connected to MongoDB successfully")
    except ConnectionFailure as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        raise

async def close_db():
    """Close database connection"""
    global client
    if client:
        client.close()
        print("✅ MongoDB connection closed")

# Collection helpers
def get_users_collection():
    """Get users collection"""
    return database.users

def get_surveys_collection():
    """Get surveys collection"""
    return database.surveys

def get_responses_collection():
    """Get responses collection"""
    return database.responses

def get_ai_insights_collection():
    """Get AI insights collection"""
    return database.ai_insights

def get_reports_collection():
    """Get reports collection"""
    return database.reports
