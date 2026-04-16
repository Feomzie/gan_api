from motor.motor_asyncio import AsyncIOMotorClient
from app.config.settings import settings

MONGO_URL = settings.MONGO_URL

client = AsyncIOMotorClient(MONGO_URL)
database = client[settings.MONGO_DB_NAME]

profile_collection = database.profiles