# scraping/serper_utils.py
import os
import requests
from dotenv import load_dotenv

load_dotenv()

SERPER_API_KEY = os.getenv("SERPER_API_KEY")
REQUEST_TIMEOUT = 10

def serper_search(query: str, max_results: int = 5) -> dict:
    """Perform search using Serper API"""
    headers = {
        'X-API-KEY': SERPER_API_KEY,
        'Content-Type': 'application/json'
    }
    payload = {
        "q": query,
        "gl": "us",
        "hl": "fr",
        "num": max_results
    }

    try:
        response = requests.post(
            "https://google.serper.dev/search",
            headers=headers,
            json=payload,
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"[Serper] Error: {e}")
        return {}
