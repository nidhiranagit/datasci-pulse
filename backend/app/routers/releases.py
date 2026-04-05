from typing import Optional

from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import pypi_service
from app.services.source_manager import is_enabled

router = APIRouter()


@router.get("/releases")
async def get_releases(
    package: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    days: int = Query(30, ge=1, le=90),
):
    if not is_enabled("pypi"):
        return {"items": [], "total": 0, "page": page, "limit": limit, "is_stale": False, "category": "releases"}

    cache_params = {"package": package, "days": days}
    cached = cache.get("releases", cache_params)
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        raw = await pypi_service.fetch_items(days=days)
        items = pypi_service.normalize_items(raw)
        if package:
            items = [i for i in items if i.get("extra", {}).get("package") == package]
        cache.set("releases", items, settings.cache_ttl_releases, cache_params)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "releases",
    }
