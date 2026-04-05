from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.services import llm_tracker_service

router = APIRouter()


@router.get("/llm-arena")
async def get_llm_arena(
    search: Optional[str] = Query(None),
    provider: Optional[str] = Query(None),
    sort: str = Query("provider", regex="^(provider|price_asc|price_desc|popularity|context|name)$"),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    refresh: bool = Query(False),
):
    cached = cache.get("llm-arena")
    if cached and not cached["is_stale"] and not refresh:
        all_models = cached["data"]
    else:
        pricing = await llm_tracker_service.fetch_litellm_pricing()
        hf_models = await llm_tracker_service.fetch_hf_llm_models(limit=100)
        all_models = llm_tracker_service.build_llm_catalog(pricing, hf_models)
        cache.set("llm-arena", all_models, 1800)  # 30 min cache

    # Filter
    filtered = all_models
    if search:
        q = search.lower()
        filtered = [
            m for m in filtered
            if q in m["name"].lower() or q in m["provider"].lower() or q in m.get("key", "").lower()
        ]
    if provider:
        p = provider.lower()
        filtered = [m for m in filtered if p in m["provider"].lower() or p in m.get("provider_key", "").lower()]

    # Sort
    if sort == "price_asc":
        filtered.sort(key=lambda m: (m["input_cost_per_million"] or 9999999,))
    elif sort == "price_desc":
        filtered.sort(key=lambda m: (-(m["input_cost_per_million"] or 0),))
    elif sort == "popularity":
        filtered.sort(key=lambda m: -(m.get("hf_downloads", 0) + m.get("hf_likes", 0) * 100))
    elif sort == "context":
        filtered.sort(key=lambda m: -(m.get("context_window") or 0))
    elif sort == "name":
        filtered.sort(key=lambda m: m["name"].lower())
    # default "provider" keeps the existing sort

    # Unique providers for filter UI
    providers = sorted(set(m["provider"] for m in all_models if m["provider"]))

    start = (page - 1) * limit
    end = start + limit
    return {
        "models": filtered[start:end],
        "total": len(filtered),
        "total_all": len(all_models),
        "page": page,
        "limit": limit,
        "providers": providers,
    }
