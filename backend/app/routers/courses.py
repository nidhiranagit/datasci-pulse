from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import rss_service
from app.services.source_manager import is_enabled, get_custom_rss_feeds

router = APIRouter()


@router.get("/courses")
async def get_courses(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
):
    if not is_enabled("rss"):
        return {"items": [], "total": 0, "page": page, "limit": limit, "is_stale": False, "category": "courses"}

    cached = cache.get("courses")
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        raw = await rss_service.fetch_items()
        # Also fetch custom RSS feeds
        custom_feeds = get_custom_rss_feeds()
        if custom_feeds:
            raw.extend(await rss_service.fetch_items(feed_urls=custom_feeds))
        items = rss_service.normalize_items(raw, category="courses")
        cache.set("courses", items, settings.cache_ttl_courses)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "courses",
    }
