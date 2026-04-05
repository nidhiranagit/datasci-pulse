from typing import Optional

from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import huggingface_service
from app.services.source_manager import is_enabled

router = APIRouter()


@router.get("/models")
async def get_models(
    task: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
):
    if not is_enabled("huggingface"):
        return {"items": [], "total": 0, "page": page, "limit": limit, "is_stale": False, "category": "models"}

    cache_params = {"task": task}
    cached = cache.get("models", cache_params)
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        raw = await huggingface_service.fetch_models(limit=50, task=task)
        items = huggingface_service.normalize_models(raw)
        cache.set("models", items, settings.cache_ttl_models, cache_params)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "models",
    }
