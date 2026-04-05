from __future__ import annotations

import hashlib
from datetime import datetime

import httpx

DISCOURSE_URL = "https://community.openai.com"


async def fetch_items(limit: int = 30) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(f"{DISCOURSE_URL}/latest.json")
            resp.raise_for_status()
            data = resp.json()
            topics = data.get("topic_list", {}).get("topics", [])
            return topics[:limit]
    except Exception:
        return []


def normalize_items(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        title = item.get("title", "")
        slug = item.get("slug", "")
        topic_id = item.get("id", "")
        if not title or item.get("pinned"):
            continue
        url = f"{DISCOURSE_URL}/t/{slug}/{topic_id}" if slug else f"{DISCOURSE_URL}/t/{topic_id}"
        published = None
        if item.get("created_at"):
            try:
                published = datetime.fromisoformat(item["created_at"].replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        results.append({
            "id": hashlib.md5(f"openai:{topic_id}".encode()).hexdigest(),
            "title": title,
            "url": url,
            "source": "openai_forum",
            "source_display": "OpenAI Forum",
            "published_at": published,
            "summary": "",
            "tags": [t["name"] if isinstance(t, dict) else str(t) for t in (item.get("tags") or [])[:5]],
            "category": "news",
            "author": "",
            "score": item.get("like_count", 0),
            "extra": {
                "views": item.get("views", 0),
                "reply_count": item.get("reply_count", 0),
                "posts_count": item.get("posts_count", 0),
            },
        })
    results.sort(key=lambda x: x.get("extra", {}).get("views", 0), reverse=True)
    return results
