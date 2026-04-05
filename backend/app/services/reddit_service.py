import hashlib
from datetime import datetime, timezone

import httpx

from app.config import settings

HEADERS = {"User-Agent": "DataSciPulse/1.0"}


async def fetch_items(limit: int = 25, days: int = 7) -> list[dict]:
    items = []
    async with httpx.AsyncClient(timeout=15.0, headers=HEADERS) as client:
        for sub in settings.subreddits:
            try:
                resp = await client.get(
                    f"https://www.reddit.com/r/{sub}/hot.json",
                    params={"limit": limit, "raw_json": 1},
                )
                resp.raise_for_status()
                data = resp.json()
                posts = data.get("data", {}).get("children", [])
                for post in posts:
                    d = post.get("data", {})
                    d["_subreddit"] = sub
                    items.append(d)
            except Exception:
                continue
    return items


async def search_posts(query: str, limit: int = 25) -> list[dict]:
    items = []
    async with httpx.AsyncClient(timeout=15.0, headers=HEADERS) as client:
        for sub in settings.subreddits:
            try:
                resp = await client.get(
                    f"https://www.reddit.com/r/{sub}/search.json",
                    params={"q": query, "restrict_sr": 1, "sort": "relevance", "limit": limit, "raw_json": 1},
                )
                resp.raise_for_status()
                data = resp.json()
                posts = data.get("data", {}).get("children", [])
                for post in posts:
                    d = post.get("data", {})
                    d["_subreddit"] = sub
                    items.append(d)
            except Exception:
                continue
    return items


def normalize_items(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        title = item.get("title", "")
        permalink = item.get("permalink", "")
        url = f"https://www.reddit.com{permalink}" if permalink else item.get("url", "")
        if not title or item.get("stickied"):
            continue
        created_utc = item.get("created_utc")
        published = None
        if created_utc:
            try:
                published = datetime.fromtimestamp(created_utc, tz=timezone.utc).isoformat()
            except Exception:
                pass
        selftext = item.get("selftext", "")
        summary = selftext[:200] if selftext else ""
        results.append({
            "id": hashlib.md5(f"reddit:{item.get('id', '')}".encode()).hexdigest(),
            "title": title,
            "url": url,
            "source": "reddit",
            "source_display": f"r/{item.get('_subreddit', 'unknown')}",
            "published_at": published,
            "summary": summary,
            "tags": [item.get("link_flair_text", "")] if item.get("link_flair_text") else [],
            "category": "news",
            "author": item.get("author", ""),
            "score": item.get("score"),
            "extra": {"num_comments": item.get("num_comments", 0), "subreddit": item.get("_subreddit", "")},
        })
    results.sort(key=lambda x: x.get("score") or 0, reverse=True)
    return results
