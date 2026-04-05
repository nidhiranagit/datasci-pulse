import asyncio

from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.services import (
    hackernews_service, devto_service, arxiv_service,
    huggingface_service, paperswithcode_service, semantic_scholar_service,
)

router = APIRouter()


@router.get("/search")
async def search_all(
    q: str = Query(..., min_length=2),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
):
    cache_params = {"q": q}
    cached = cache.get("search", cache_params)
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        # Run searches in parallel
        results = await asyncio.gather(
            _search_hn(q),
            _search_devto(q),
            _search_arxiv(q),
            _search_hf(q),
            _search_s2(q),
            return_exceptions=True,
        )
        items = []
        for result in results:
            if isinstance(result, list):
                items.extend(result)
        cache.set("search", items, 300, cache_params)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "search",
    }


async def _search_hn(q: str) -> list[dict]:
    from app.services.hackernews_service import BASE_URL
    import httpx
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(BASE_URL, params={"query": q, "tags": "story", "hitsPerPage": 10})
            resp.raise_for_status()
            raw = resp.json().get("hits", [])
            return hackernews_service.normalize_items(raw)[:10]
    except Exception:
        return []


async def _search_devto(q: str) -> list[dict]:
    import httpx
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get("https://dev.to/api/articles", params={"per_page": 10, "tag": q})
            resp.raise_for_status()
            return devto_service.normalize_items(resp.json())[:10]
    except Exception:
        return []


async def _search_arxiv(q: str) -> list[dict]:
    raw = await arxiv_service.fetch_items(query=q, limit=10)
    return arxiv_service.normalize_items(raw)[:10]


async def _search_hf(q: str) -> list[dict]:
    import httpx
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                "https://huggingface.co/api/models",
                params={"search": q, "limit": 10, "sort": "trending"},
            )
            resp.raise_for_status()
            return huggingface_service.normalize_models(resp.json())[:10]
    except Exception:
        return []


async def _search_s2(q: str) -> list[dict]:
    raw = await semantic_scholar_service.fetch_papers(query=q, limit=10)
    return semantic_scholar_service.normalize_papers(raw)[:10]
