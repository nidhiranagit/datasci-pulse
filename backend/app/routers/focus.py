import asyncio

from fastapi import APIRouter, Query

from app.cache.cache_manager import cache
from app.services import (
    arxiv_service, semantic_scholar_service, huggingface_service,
    hackernews_service, devto_service, reddit_service,
)
from app.services.source_manager import is_enabled

router = APIRouter()


async def _focus_papers(topic: str) -> dict:
    items = []
    if is_enabled("arxiv"):
        raw = await arxiv_service.fetch_items(query=topic, limit=20)
        items.extend(arxiv_service.normalize_items(raw))
    if is_enabled("semanticscholar"):
        raw = await semantic_scholar_service.fetch_papers(query=topic, limit=15)
        items.extend(semantic_scholar_service.normalize_papers(raw))
    if is_enabled("huggingface"):
        raw = await huggingface_service.fetch_daily_papers(limit=30)
        topic_lower = topic.lower()
        hf_items = huggingface_service.normalize_daily_papers(raw)
        items.extend([i for i in hf_items if topic_lower in (i["title"] + " " + i["summary"]).lower()])
    # Deduplicate
    seen = set()
    unique = []
    for item in items:
        key = item["title"].lower().strip()[:60]
        if key not in seen:
            seen.add(key)
            item["category"] = "papers"
            unique.append(item)
    return {"items": unique[:30], "total": len(unique)}


async def _focus_models(topic: str) -> dict:
    if not is_enabled("huggingface"):
        return {"items": [], "total": 0}
    raw = await huggingface_service.fetch_models(limit=20, search=topic)
    items = huggingface_service.normalize_models(raw)
    for i in items:
        i["category"] = "models"
    return {"items": items[:20], "total": len(items)}


async def _focus_datasets(topic: str) -> dict:
    if not is_enabled("huggingface"):
        return {"items": [], "total": 0}
    raw = await huggingface_service.fetch_datasets(limit=20, search=topic)
    items = huggingface_service.normalize_datasets(raw)
    for i in items:
        i["category"] = "datasets"
    return {"items": items[:20], "total": len(items)}


async def _focus_spaces(topic: str) -> dict:
    if not is_enabled("huggingface"):
        return {"items": [], "total": 0}
    raw = await huggingface_service.fetch_spaces(limit=15, search=topic)
    items = huggingface_service.normalize_spaces(raw)
    for i in items:
        i["category"] = "spaces"
    return {"items": items[:15], "total": len(items)}


async def _focus_news(topic: str) -> dict:
    items = []
    if is_enabled("hackernews"):
        import httpx
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    "https://hn.algolia.com/api/v1/search",
                    params={"query": topic, "tags": "story", "hitsPerPage": 15},
                )
                if resp.status_code == 200:
                    raw = resp.json().get("hits", [])
                    items.extend(hackernews_service.normalize_items(raw))
        except Exception:
            pass
    if is_enabled("devto"):
        import httpx
        try:
            # Use first keyword as tag
            tag = topic.split()[0].lower()
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    "https://dev.to/api/articles",
                    params={"per_page": 10, "tag": tag},
                )
                if resp.status_code == 200:
                    items.extend(devto_service.normalize_items(resp.json()))
        except Exception:
            pass
    if is_enabled("reddit"):
        raw = await reddit_service.search_posts(query=topic, limit=15)
        items.extend(reddit_service.normalize_items(raw))
    for i in items:
        i["category"] = "news"
    items.sort(key=lambda x: x.get("score") or 0, reverse=True)
    return {"items": items[:25], "total": len(items)}


async def _focus_researchers(topic: str) -> dict:
    if not is_enabled("semanticscholar"):
        return {"items": [], "total": 0}
    # Get papers on topic, extract top authors
    raw = await semantic_scholar_service.fetch_papers(query=topic, limit=50)
    author_map = {}
    for paper in raw:
        cites = paper.get("citationCount", 0) or 0
        for author in paper.get("authors", []):
            aid = author.get("authorId")
            name = author.get("name", "")
            if not aid or not name:
                continue
            if aid in author_map:
                author_map[aid]["paper_count"] += 1
                author_map[aid]["total_citations"] += cites
            else:
                author_map[aid] = {
                    "authorId": aid,
                    "name": name,
                    "paper_count": 1,
                    "total_citations": cites,
                }
    sorted_authors = sorted(author_map.values(), key=lambda a: a["total_citations"], reverse=True)[:20]
    items = semantic_scholar_service.normalize_authors(sorted_authors)
    for i in items:
        i["category"] = "researchers"
    return {"items": items, "total": len(items)}


@router.get("/focus")
async def focus_topic(
    topic: str = Query(..., min_length=2, description="Topic to explore"),
):
    cache_params = {"topic": topic.lower().strip()}
    cached = cache.get("focus", cache_params)
    if cached and not cached["is_stale"]:
        return cached["data"]

    # Run all searches in parallel
    results = await asyncio.gather(
        _focus_papers(topic),
        _focus_models(topic),
        _focus_datasets(topic),
        _focus_spaces(topic),
        _focus_news(topic),
        _focus_researchers(topic),
        return_exceptions=True,
    )

    section_keys = ["papers", "models", "datasets", "spaces", "news", "researchers"]
    sections = {}
    for key, result in zip(section_keys, results):
        if isinstance(result, dict):
            sections[key] = result
        else:
            sections[key] = {"items": [], "total": 0}

    response = {"topic": topic, "sections": sections}
    cache.set("focus", response, 600, cache_params)  # 10 min cache
    return response
