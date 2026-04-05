import hashlib
from datetime import datetime

import httpx

BASE_URL = "https://dev.to/api/articles"
TAGS = ["machinelearning", "datascience", "ai", "deeplearning"]


async def fetch_items(limit: int = 30, days: int = 7) -> list[dict]:
    items = []
    async with httpx.AsyncClient(timeout=15.0) as client:
        for tag in TAGS:
            try:
                resp = await client.get(
                    BASE_URL,
                    params={"tag": tag, "per_page": min(limit, 30), "top": days},
                )
                resp.raise_for_status()
                items.extend(resp.json())
            except Exception:
                continue
    seen = set()
    unique = []
    for item in items:
        aid = item.get("id")
        if aid and aid not in seen:
            seen.add(aid)
            unique.append(item)
    return unique


def normalize_items(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        title = item.get("title", "")
        url = item.get("url", "")
        if not title or not url:
            continue
        published = None
        if item.get("published_at"):
            try:
                published = datetime.fromisoformat(
                    item["published_at"].replace("Z", "+00:00")
                ).isoformat()
            except Exception:
                pass
        desc = item.get("description", "")
        tags = [t for t in item.get("tag_list", []) if isinstance(t, str)]
        results.append({
            "id": hashlib.md5(f"devto:{item.get('id', '')}".encode()).hexdigest(),
            "title": title,
            "url": url,
            "source": "devto",
            "source_display": "Dev.to",
            "published_at": published,
            "summary": desc[:200],
            "tags": tags,
            "category": "news",
            "author": item.get("user", {}).get("name", ""),
            "score": item.get("public_reactions_count"),
            "extra": {"reading_time": item.get("reading_time_minutes", 0)},
        })
    results.sort(key=lambda x: x.get("score") or 0, reverse=True)
    return results
