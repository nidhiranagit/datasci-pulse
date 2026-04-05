import hashlib
from datetime import datetime, timezone

import httpx

from app.config import settings

BASE_URL = "https://hn.algolia.com/api/v1/search"


async def fetch_items(limit: int = 30, days: int = 7) -> list[dict]:
    items = []
    async with httpx.AsyncClient(timeout=15.0) as client:
        for term in settings.hn_search_terms[:4]:
            try:
                resp = await client.get(
                    BASE_URL,
                    params={
                        "query": term,
                        "tags": "story",
                        "hitsPerPage": limit,
                        "numericFilters": f"created_at_i>{int(datetime.now(timezone.utc).timestamp()) - days * 86400}",
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                items.extend(data.get("hits", []))
            except Exception:
                continue
    # Deduplicate by objectID
    seen = set()
    unique = []
    for item in items:
        oid = item.get("objectID")
        if oid and oid not in seen:
            seen.add(oid)
            unique.append(item)
    return unique


def normalize_items(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        title = item.get("title") or ""
        url = item.get("url") or f"https://news.ycombinator.com/item?id={item.get('objectID', '')}"
        if not title:
            continue
        created = item.get("created_at")
        published = None
        if created:
            try:
                published = datetime.fromisoformat(created.replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        results.append({
            "id": hashlib.md5(f"hn:{item.get('objectID', '')}".encode()).hexdigest(),
            "title": title,
            "url": url,
            "source": "hackernews",
            "source_display": "Hacker News",
            "published_at": published,
            "summary": "",
            "tags": ["tech", "ai"],
            "category": "news",
            "author": item.get("author", ""),
            "score": item.get("points"),
            "extra": {"num_comments": item.get("num_comments", 0)},
        })
    results.sort(key=lambda x: x.get("score") or 0, reverse=True)
    return results
