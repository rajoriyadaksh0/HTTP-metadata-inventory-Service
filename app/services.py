import httpx
from datetime import datetime, timezone
from app.database import get_database
from app.models import MetadataResponse

async def fetch_metadata(url: str) -> dict:
    async with httpx.AsyncClient(follow_redirects=True) as client:
        try:
            response = await client.get(url)
            return {
                "url": str(url),
                "headers": dict(response.headers),
                "cookies": dict(response.cookies),
                "page_source": response.text,
                "created_at": datetime.now(timezone.utc)
            }
        except httpx.RequestError as e:
            print(f"Error fetching {url}: {e}")
            return None

async def store_metadata(data: dict):
    if not data:
        return
    db = get_database()
    collection = db.get_collection("metadata")
    await collection.update_one(
        {"url": data["url"]},
        {"$set": data},
        upsert=True
    )

async def get_metadata_from_db(url: str) -> dict:
    db = get_database()
    collection = db.get_collection("metadata")
    return await collection.find_one({"url": url}, {"_id": 0})

async def process_background_metadata_collection(url: str):
    """
    Background task to fetch and store metadata.
    """
    print(f"Starting background collection for {url}")
    data = await fetch_metadata(url)
    if data:
        await store_metadata(data)
        print(f"Completed background collection for {url}")
    else:
        print(f"Failed background collection for {url}")
