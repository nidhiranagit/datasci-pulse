import hashlib
from datetime import datetime
from time import mktime

import feedparser

from app.config import settings

COURSE_KEYWORDS = ["course", "tutorial", "certification", "free", "mooc", "learn", "workshop", "bootcamp"]


async def fetch_items(feed_urls=None) -> list[dict]:
    items = []
    urls = feed_urls if feed_urls is not None else settings.rss_feeds
    for feed_url in urls:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:15]:
                items.append({
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                    "published_parsed": entry.get("published_parsed"),
                    "summary": entry.get("summary", ""),
                    "author": entry.get("author", ""),
                    "tags": [t.get("term", "") for t in entry.get("tags", [])],
                    "feed_title": feed.feed.get("title", feed_url),
                })
        except Exception:
            continue
    return items


def normalize_items(raw: list[dict], category: str = "courses") -> list[dict]:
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
        summary_raw = item.get("summary", "")
        # Strip HTML tags simply
        import re
        summary = re.sub(r"<[^>]+>", "", summary_raw)
        if len(summary) > 200:
            summary = summary[:197] + "..."

        # For courses category, filter by keywords
        if category == "courses":
            text = (title + " " + summary).lower()
            if not any(kw in text for kw in COURSE_KEYWORDS):
                continue

        results.append({
            "id": hashlib.md5(f"rss:{url}".encode()).hexdigest(),
            "title": title,
            "url": url,
            "source": "rss",
            "source_display": item.get("feed_title", "Blog"),
            "published_at": published,
            "summary": summary,
            "tags": item.get("tags", [])[:5],
            "category": category,
            "author": item.get("author", ""),
            "score": None,
            "extra": {},
        })
    return results
