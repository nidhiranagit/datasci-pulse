from __future__ import annotations

import hashlib
import re
from datetime import datetime
from time import mktime

import feedparser

MS_RESEARCH_FEED = "https://www.microsoft.com/en-us/research/feed/"


async def fetch_items(limit: int = 20) -> list[dict]:
    try:
        feed = feedparser.parse(MS_RESEARCH_FEED)
        items = []
        for entry in feed.entries[:limit]:
            items.append({
                "title": entry.get("title", ""),
                "link": entry.get("link", ""),
                "published_parsed": entry.get("published_parsed"),
                "summary": entry.get("summary", ""),
                "author": entry.get("author", ""),
                "tags": [t.get("term", "") for t in entry.get("tags", [])],
            })
        return items
    except Exception:
        return []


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
            "id": hashlib.md5(f"msresearch:{url}".encode()).hexdigest(),
            "title": title,
            "url": url,
            "source": "msresearch",
            "source_display": "Microsoft Research",
            "published_at": published,
            "summary": summary,
            "tags": item.get("tags", [])[:5],
            "category": "news",
            "author": item.get("author", ""),
            "score": None,
            "extra": {},
        })
    return results
