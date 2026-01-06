import os
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional, Dict, Any

class MockCollection:
    def __init__(self):
        self._data = {}

    async def update_one(self, filter_dict: dict, update_dict: dict, upsert: bool = False):
        url = filter_dict.get("url")
        if not url:
            return
        
        data_to_set = update_dict.get("$set", {})
        
        if url in self._data:
            self._data[url].update(data_to_set)
        elif upsert:
             self._data[url] = data_to_set

    async def find_one(self, filter_dict: dict, projection: dict = None):
        url = filter_dict.get("url")
        return self._data.get(url)

class Database:
    client: Optional[AsyncIOMotorClient] = None
    db_name: str = os.getenv("MONGO_DB_NAME", "metadata_db")
    mongo_url: str = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    use_mock: bool = os.getenv("USE_MOCK_DB", "false").lower() == "true"
    mock_collections: Dict[str, MockCollection] = {}

    def connect(self):
        if self.use_mock:
            print("Using In-Memory Mock Database")
            return
        self.client = AsyncIOMotorClient(self.mongo_url)
        print(f"Connected to MongoDB at {self.mongo_url}")

    def close(self):
        if self.client:
            self.client.close()
            print("Closed MongoDB connection")

    def get_collection(self, collection_name: str):
        if self.use_mock:
            if collection_name not in self.mock_collections:
                self.mock_collections[collection_name] = MockCollection()
            return self.mock_collections[collection_name]
            
        if self.client is None:
             self.connect()
        return self.client[self.db_name][collection_name]

db = Database()

def get_database():
    return db
