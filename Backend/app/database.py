from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import get_settings

_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None


async def connect_db() -> AsyncIOMotorDatabase:
    global _client, _db
    settings = get_settings()
    _client = AsyncIOMotorClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
    _db = _client[settings.MONGODB_DB]
    await _client.admin.command("ping")
    await ensure_indexes(_db)
    return _db


async def close_db() -> None:
    global _client, _db
    if _client is not None:
        _client.close()
    _client = None
    _db = None


def get_db() -> AsyncIOMotorDatabase:
    if _db is None:
        raise RuntimeError("Database is not initialized. Call connect_db() first.")
    return _db


async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    await db.users.create_index("email", unique=True)
    await db.career_twins.create_index("user_id", unique=True)
    await db.resumes.create_index([("user_id", 1), ("version_number", -1)])
    await db.job_readiness_reports.create_index([("user_id", 1), ("created_at", -1)])
    await db.project_recommendations.create_index([("user_id", 1), ("created_at", -1)])
    await db.interview_sessions.create_index([("user_id", 1), ("created_at", -1)])
    await db.career_roadmaps.create_index([("user_id", 1), ("created_at", -1)])
    await db.activity_logs.create_index([("user_id", 1), ("created_at", -1)])
    await db.built_resumes.create_index([("user_id", 1), ("updated_at", -1)])
