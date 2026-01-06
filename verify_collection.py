import asyncio
import os
import sys

# Add project root to path so we can import app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services import fetch_metadata

async def main():
    if len(sys.argv) < 2:
        print("Usage: python verify_collection.py <url>")
        print("Example: python verify_collection.py https://example.com")
        return

    url = sys.argv[1]
    print(f"Fetching metadata for: {url}...")
    
    try:
        data = await fetch_metadata(url)
        if data:
            print("\n----- Metadata Collected Successfully -----")
            print(f"URL: {data['url']}")
            print(f"Headers: {len(data['headers'])} found")
            print(f"Cookies: {len(data['cookies'])} found")
            print(f"Page Source Length: {len(data['page_source'])} characters")
            print("-------------------------------------------\n")
            print("Sample Headers:", list(data['headers'].keys())[:5])
        else:
            print("\nFailed to collect metadata. Check URL or internet connection.")
            
    except Exception as e:
        print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    asyncio.run(main())
