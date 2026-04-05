from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.config import settings
from app.services import arxiv_service, reddit_service
from app.services.source_manager import is_enabled

router = APIRouter()


@router.get("/research-ideas")
async def get_research_ideas(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    days: int = Query(7, ge=1, le=30),
):
    cache_params = {"days": days}
    cached = cache.get("research-ideas", cache_params)
    if cached and not cached["is_stale"]:
        items = cached["data"]
    else:
        items = []
        if is_enabled("arxiv"):
            arxiv_raw = await arxiv_service.fetch_items(
                query="research directions OR survey OR limitations OR future work",
                limit=30,
                days=days,
            )
            arxiv_items = arxiv_service.normalize_items(arxiv_raw)
            for item in arxiv_items:
                item["category"] = "research-ideas"
            items.extend(arxiv_items)

        if is_enabled("reddit"):
            reddit_raw = await reddit_service.fetch_items(limit=25, days=days)
            reddit_items = reddit_service.normalize_items(reddit_raw)
            keywords = ["research", "idea", "paper", "novel", "approach", "question", "hypothesis"]
            for item in reddit_items:
                title_lower = item["title"].lower()
                if any(kw in title_lower for kw in keywords):
                    item["category"] = "research-ideas"
                    items.append(item)

        cache.set("research-ideas", items, settings.cache_ttl_papers, cache_params)

    start = (page - 1) * limit
    end = start + limit
    return {
        "items": items[start:end],
        "total": len(items),
        "page": page,
        "limit": limit,
        "is_stale": False,
        "category": "research-ideas",
    }
