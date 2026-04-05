from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import paperswithcode_service
from app.services.source_manager import is_enabled

router = APIRouter()


@router.get("/benchmarks")
async def get_benchmarks(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
):
    if not is_enabled("paperswithcode"):
        return {"items": [], "total": 0, "page": page, "limit": limit, "is_stale": False, "category": "benchmarks"}

    cached = cache.get("benchmarks")
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        raw = await paperswithcode_service.fetch_benchmarks(limit=50)
        items = paperswithcode_service.normalize_benchmarks(raw)
        cache.set("benchmarks", items, settings.cache_ttl_benchmarks)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "benchmarks",
    }
