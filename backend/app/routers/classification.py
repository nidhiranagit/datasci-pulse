from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import huggingface_service
from app.services.source_manager import is_enabled

router = APIRouter()

CLASSIFICATION_TASKS = [
    "text-classification",
    "zero-shot-classification",
    "image-classification",
    "token-classification",
]


@router.get("/classification")
async def get_classification(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
):
    if not is_enabled("huggingface"):
        return {"items": [], "total": 0, "page": page, "limit": limit, "is_stale": False, "category": "classification"}

    cached = cache.get("classification")
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        items = []
        for task in CLASSIFICATION_TASKS:
            raw = await huggingface_service.fetch_models(limit=15, task=task)
            normalized = huggingface_service.normalize_models(raw)
            for item in normalized:
                item["category"] = "classification"
            items.extend(normalized)
        cache.set("classification", items, settings.cache_ttl_models)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "classification",
    }
