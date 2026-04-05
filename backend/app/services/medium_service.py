from __future__ import annotations

import hashlib
import re
from datetime import datetime
from time import mktime

import feedparser

MEDIUM_TAGS = [
    "machine-learning",
    "artificial-intelligence",
    "data-science",
    "deep-learning",
    "nlp",
]


async def fetch_items(tags: list[str] | None = None) -> list[dict]:
    items = []
    for tag in (tags or MEDIUM_TAGS):
        try:
            feed = feedparser.parse(f"https://medium.com/feed/tag/{tag}")
            for entry in feed.entries[:10]:
                items.append({
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                    "published_parsed": entry.get("published_parsed"),
                    "summary": entry.get("summary", ""),
                    "author": entry.get("author", ""),
                    "tags": [t.get("term", "") for t in entry.get("tags", [])],
                })
        except Exception:
            continue
    # Deduplicate
    seen = set()
    unique = []
    for item in items:
        key = item["title"].lower()[:60]
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def normalize_items(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        title = item.get("title", "")
        url = item.get("link", "")
        if not title or not url:
            continue
        published = None
        if item.get("published_parsed"):
            try:
                dt = datetime.fromtimestamp(mktime(item["published_parsed"]))
                published = dt.isoformat()
            except Exception:
                pass
        summary = re.sub(r"<[^>]+>", "", item.get("summary", ""))
        if len(summary) > 200:
            summary = summary[:197] + "..."
        results.append({
            "id": hashlib.md5(f"medium:{url}".encode()).hexdigest(),
            "title": title,
            "url": url,
            "source": "medium",
            "source_display": "Medium",
            "published_at": published,
            "summary": summary,
            "tags": item.get("tags", [])[:5],
            "category": "news",
            "author": item.get("author", ""),
            "score": None,
            "extra": {},
        })
    return results
