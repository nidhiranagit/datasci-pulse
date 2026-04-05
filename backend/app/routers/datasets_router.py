from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import huggingface_service, paperswithcode_service
from app.services.source_manager import is_enabled

router = APIRouter()


@router.get("/datasets")
async def get_datasets(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
):
    cached = cache.get("datasets")
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        items = []
        if is_enabled("huggingface"):
            hf_raw = await huggingface_service.fetch_datasets(limit=30)
            items.extend(huggingface_service.normalize_datasets(hf_raw))
        if is_enabled("paperswithcode"):
            pwc_raw = await paperswithcode_service.fetch_datasets(limit=20)
            items.extend(paperswithcode_service.normalize_datasets(pwc_raw))
        cache.set("datasets", items, settings.cache_ttl_datasets)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "datasets",
    }
