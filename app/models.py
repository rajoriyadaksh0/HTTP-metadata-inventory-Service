from pydantic import BaseModel, HttpUrl, Field
from typing import Dict, Any, Optional
from datetime import datetime, timezone

class MetadataRequest(BaseModel):
    url: HttpUrl

class MetadataResponse(BaseModel):
    url: str
    headers: Dict[str, str]
    cookies: Dict[str, str]
    page_source: str = Field(..., description="HTML content of the page")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://example.com",
                "headers": {"Content-Type": "text/html"},
                "cookies": {"session": "123"},
                "page_source": "<html>...</html>",
                "created_at": "2023-10-27T10:00:00Z"
            }
        }

class ErrorResponse(BaseModel):
    detail: str
