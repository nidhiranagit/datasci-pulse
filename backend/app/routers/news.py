from typing import Optional

from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import (
    hackernews_service, devto_service, reddit_service,
    googlenews_service, medium_service, openai_forum_service,
    msresearch_service, marktechpost_service,
)
from app.services.source_manager import is_enabled

router = APIRouter()


@router.get("/news")
async def get_news(
    source: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    days: int = Query(7, ge=1, le=30),
):
    cache_params = {"source": source, "days": days}
    cached = cache.get("news", cache_params)
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        items = []
        if (source is None or source == "hackernews") and is_enabled("hackernews"):
            raw = await hackernews_service.fetch_items(limit=30, days=days)
            items.extend(hackernews_service.normalize_items(raw))
        if (source is None or source == "devto") and is_enabled("devto"):
            raw = await devto_service.fetch_items(limit=30, days=days)
            items.extend(devto_service.normalize_items(raw))
        if (source is None or source == "reddit") and is_enabled("reddit"):
            raw = await reddit_service.fetch_items(limit=25, days=days)
            items.extend(reddit_service.normalize_items(raw))
        if (source is None or source == "googlenews") and is_enabled("googlenews"):
            raw = await googlenews_service.fetch_items()
            items.extend(googlenews_service.normalize_items(raw))
        if (source is None or source == "medium") and is_enabled("medium"):
            raw = await medium_service.fetch_items()
            items.extend(medium_service.normalize_items(raw))
        if (source is None or source == "openai_forum") and is_enabled("openai_forum"):
            raw = await openai_forum_service.fetch_items(limit=20)
            items.extend(openai_forum_service.normalize_items(raw))
        if (source is None or source == "msresearch") and is_enabled("msresearch"):
            raw = await msresearch_service.fetch_items(limit=15)
            items.extend(msresearch_service.normalize_items(raw))
        if (source is None or source == "marktechpost") and is_enabled("marktechpost"):
            raw = await marktechpost_service.fetch_items(limit=15)
            items.extend(marktechpost_service.normalize_items(raw))
        items.sort(key=lambda x: x.get("score") or 0, reverse=True)
        cache.set("news", items, settings.cache_ttl_news, cache_params)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "news",
    }
