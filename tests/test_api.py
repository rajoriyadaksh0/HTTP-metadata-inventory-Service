import sys
import os
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.models import MetadataResponse

client = TestClient(app)

@pytest.fixture
def mock_db_funcs():
    with patch("app.routes.fetch_metadata", new_callable=AsyncMock) as mock_fetch, \
         patch("app.routes.store_metadata", new_callable=AsyncMock) as mock_store, \
         patch("app.routes.get_metadata_from_db", new_callable=AsyncMock) as mock_get_db, \
         patch("app.routes.process_background_metadata_collection", new_callable=AsyncMock) as mock_bg:
        yield mock_fetch, mock_store, mock_get_db, mock_bg

def test_collect_metadata_success(mock_db_funcs):
    mock_fetch, mock_store, _, _ = mock_db_funcs
    
    mock_data = {
        "url": "https://example.com",
        "headers": {"Content-Type": "text/html"},
        "cookies": {},
        "page_source": "<html></html>",
        "created_at": "2023-01-01T00:00:00"
    }
    mock_fetch.return_value = mock_data
    
    response = client.post("/metadata", json={"url": "https://example.com"})
    
    assert response.status_code == 200
    assert response.json()["url"] == "https://example.com"
    mock_fetch.assert_called_once()
    mock_store.assert_called_once_with(mock_data)

def test_get_metadata_exists(mock_db_funcs):
    _, _, mock_get_db, _ = mock_db_funcs
    
    mock_data = {
        "url": "https://example.com",
        "headers": {"Content-Type": "text/html"},
        "cookies": {},
        "page_source": "<html></html>",
        "created_at": "2023-01-01T00:00:00"
    }
    mock_get_db.return_value = mock_data
    
    response = client.get("/metadata", params={"url": "https://example.com"})
    
    assert response.status_code == 200
    assert response.json()["url"] == "https://example.com"

def test_get_metadata_not_exists(mock_db_funcs):
    _, _, mock_get_db, mock_bg = mock_db_funcs
    
    mock_get_db.return_value = None
    
    response = client.get("/metadata", params={"url": "https://newsite.com"})
    
    assert response.status_code == 200
    assert "Record doesn't exist" in response.json()["detail"]

if __name__ == "__main__":
    pytest.main([__file__])
