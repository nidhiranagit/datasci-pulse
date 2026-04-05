from typing import Optional

from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import arxiv_service, semantic_scholar_service, huggingface_service
from app.services.source_manager import is_enabled

router = APIRouter()


@router.get("/papers")
async def get_papers(
    query: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    days: int = Query(7, ge=1, le=30),
):
    cache_params = {"query": query, "days": days}
    cached = cache.get("papers", cache_params)
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        items = []
        if is_enabled("arxiv"):
            arxiv_raw = await arxiv_service.fetch_items(query=query, limit=40, days=days)
            items.extend(arxiv_service.normalize_items(arxiv_raw))

        if is_enabled("semanticscholar"):
            s2_query = query or "deep learning"
            s2_raw = await semantic_scholar_service.fetch_papers(query=s2_query, limit=20)
            items.extend(semantic_scholar_service.normalize_papers(s2_raw))

        if is_enabled("huggingface") and not query:
            hf_raw = await huggingface_service.fetch_daily_papers(limit=20)
            items.extend(huggingface_service.normalize_daily_papers(hf_raw))

        seen_titles = set()
        unique = []
        for item in items:
            key = item["title"].lower().strip()[:60]
            if key not in seen_titles:
                seen_titles.add(key)
                unique.append(item)
        items = unique
        cache.set("papers", items, settings.cache_ttl_papers, cache_params)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "papers",
    }
