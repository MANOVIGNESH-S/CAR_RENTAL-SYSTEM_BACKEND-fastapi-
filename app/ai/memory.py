from langgraph.checkpoint.mongodb import MongoDBSaver
from pymongo import MongoClient
from app.core. config import settings

mongo_client = MongoClient(settings.mongo_url)

checkpointer = MongoDBSaver(
    client=mongo_client,
    db_name=settings.MONGO_DB
)