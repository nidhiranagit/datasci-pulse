from typing import Optional

from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import semantic_scholar_service
from app.services.source_manager import is_enabled

router = APIRouter()


@router.get("/researchers")
async def get_researchers(
    query: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
):
    if not is_enabled("semanticscholar"):
        return {"items": [], "total": 0, "page": page, "limit": limit, "is_stale": False, "category": "researchers"}

    cache_params = {"query": query}
    cached = cache.get("researchers", cache_params)
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        if query:
            # Search for specific author by name
            raw = await semantic_scholar_service.search_authors(query=query, limit=40)
        else:
            # Get influential researchers from recent highly-cited papers
            raw = await semantic_scholar_service.fetch_influential_authors(limit=30)
        items = semantic_scholar_service.normalize_authors(raw)
        cache.set("researchers", items, settings.cache_ttl_researchers, cache_params)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "researchers",
    }
