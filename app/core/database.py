from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import Request
from app.core.config import settings

engine = create_engine(settings.postgres_url, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

mongo_client = AsyncIOMotorClient(settings.mongo_url)
mongo_db = mongo_client[settings.MONGO_DB]


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_mongodb(request: Request):
    """
    MongoDB database dependency
    Returns the MongoDB database from app state
    """
    return request.app.state.mongodb_db

async def get_mongo_db():
    """
    Direct MongoDB database access (not request-dependent)
    Used by background tasks and services
    """
    yield mongo_db


async def init_mongodb_indexes():
    from app.models.mongo import (
        create_gps_indexes,
        create_settings_indexes,
        create_notification_indexes,
        create_review_indexes,
        create_support_indexes,
        create_backup_indexes
    )
    
    await create_gps_indexes(mongo_db)
    await create_settings_indexes(mongo_db)
    await create_notification_indexes(mongo_db)
    await create_review_indexes(mongo_db)
    await create_support_indexes(mongo_db)
    await create_backup_indexes(mongo_db)


def create_tables():
    from app.models import Base
    Base.metadata.create_all(bind=engine)


async def health_check():
    status = {}
    
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            conn.commit()
        status["postgres"] = "healthy"
    except Exception:
        status["postgres"] = "unhealthy"
    
    try:
        await mongo_db.command("ping")
        status["mongodb"] = "healthy"
    except Exception:
        status["mongodb"] = "unhealthy"
    
    return status