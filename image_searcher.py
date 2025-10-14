# image_searcher.py
import os
import logging
from googleapiclient.discovery import build

logger = logging.getLogger(__name__)

API_KEY = os.getenv("GOOGLE_API_KEY")
SEARCH_ENGINE_ID = os.getenv("SEARCH_ENGINE_ID")

def search_image(query: str) -> str | None:
    """Google Custom Search orqali rasm qidiradi va birinchi topilgan rasmning URL'ini qaytaradi."""
    try:
        service = build("customsearch", "v1", developerKey=API_KEY)
        res = service.cse().list(
            q=query,
            cx=SEARCH_ENGINE_ID,
            searchType='image',
            num=1,
            safe='high'
        ).execute()

        if 'items' in res and len(res['items']) > 0:
            return res['items'][0]['link']
        else:
            return None
    except Exception as e:
        logger.error(f"Google Image Search'da xatolik: {e}")
        return None