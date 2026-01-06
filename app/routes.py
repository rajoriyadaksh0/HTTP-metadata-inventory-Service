from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from app.models import MetadataRequest, MetadataResponse, ErrorResponse
from app.services import fetch_metadata, store_metadata, get_metadata_from_db, process_background_metadata_collection
from typing import Union

router = APIRouter()

@router.post("/metadata", response_model=MetadataResponse)
async def collect_metadata(request: MetadataRequest):
    """
    Collect headers, cookies & page source of the URL and store in MongoDB.
    """
    url_str = str(request.url)
    
    data = await fetch_metadata(url_str)
    if not data:
        raise HTTPException(status_code=400, detail=f"Failed to fetch metadata for {url_str}")
        
    await store_metadata(data)
    return data

@router.get("/metadata", response_model=Union[MetadataResponse, ErrorResponse])
async def get_metadata(
    background_tasks: BackgroundTasks,
    url: str = Query(..., description="The URL to retrieve metadata for")
):
    """
    Check if the URL exists in MongoDB.
    If exists: Return data.
    If not exists: Trigger background collection and return message.
    """
    existing_record = await get_metadata_from_db(url)
    
    if existing_record:
        return existing_record
    else:
        background_tasks.add_task(process_background_metadata_collection, url)
        return ErrorResponse(detail="Record doesn't exist & request has been logged to collect the metadata, please check later")
