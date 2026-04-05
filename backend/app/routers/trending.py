from typing import Optional

from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import huggingface_service, github_trending_service
from app.services.source_manager import is_enabled

router = APIRouter()


@router.get("/trending")
async def get_trending(
    type: Optional[str] = Query(None, description="models, spaces, github, or all"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
):
    cache_params = {"type": type}
    cached = cache.get("trending", cache_params)
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        items = []
        if is_enabled("huggingface"):
            if type is None or type == "models":
                raw = await huggingface_service.fetch_models(limit=30)
                normalized = huggingface_service.normalize_models(raw)
                for i in normalized:
                    i["category"] = "trending"
                items.extend(normalized)
            if type is None or type == "spaces":
                raw = await huggingface_service.fetch_spaces(limit=30)
                items.extend(huggingface_service.normalize_spaces(raw))
        if is_enabled("github") and (type is None or type == "github"):
            raw = await github_trending_service.fetch_items(limit=20)
            items.extend(github_trending_service.normalize_items(raw))
        cache.set("trending", items, settings.cache_ttl_trending, cache_params)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "trending",
    }
