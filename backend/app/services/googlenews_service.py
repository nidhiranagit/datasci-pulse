from __future__ import annotations

import hashlib
import re
from datetime import datetime
from time import mktime

import feedparser

GOOGLE_NEWS_RSS = "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"

QUERIES = [
    "machine learning",
    "artificial intelligence research",
    "deep learning AI",
    "large language model",
    "data science",
]


async def fetch_items(queries: list[str] | None = None) -> list[dict]:
    items = []
    for query in (queries or QUERIES):
        try:
            url = GOOGLE_NEWS_RSS.format(query=query.replace(" ", "+"))
            feed = feedparser.parse(url)
            for entry in feed.entries[:10]:
                items.append({
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                    "published_parsed": entry.get("published_parsed"),
                    "summary": entry.get("summary", ""),
                    "source_name": entry.get("source", {}).get("title", "Google News") if hasattr(entry.get("source", {}), "get") else "Google News",
                })
        except Exception:
            continue
    # Deduplicate by title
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
            "id": hashlib.md5(f"gnews:{url}".encode()).hexdigest(),
            "title": title,
            "url": url,
            "source": "googlenews",
            "source_display": item.get("source_name", "Google News"),
            "published_at": published,
            "summary": summary,
            "tags": ["news", "ai"],
            "category": "news",
            "author": "",
            "score": None,
            "extra": {},
        })
    return results
