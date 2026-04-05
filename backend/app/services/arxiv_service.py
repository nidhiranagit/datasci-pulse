from __future__ import annotations

import hashlib
from datetime import datetime, timezone

import arxiv

from app.config import settings


async def fetch_items(query: str | None = None, limit: int = 50, days: int = 7) -> list[dict]:
    try:
        if query:
            search_query = query
        else:
            cats = " OR ".join(f"cat:{c}" for c in settings.arxiv_categories)
            search_query = cats

        search = arxiv.Search(
            query=search_query,
            max_results=limit,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
        )
        results = []
        for paper in search.results():
            results.append({
                "entry_id": paper.entry_id,
                "title": paper.title,
                "summary": paper.summary,
                "authors": [a.name for a in paper.authors],
                "published": paper.published,
                "updated": paper.updated,
                "pdf_url": paper.pdf_url,
                "categories": paper.categories,
                "primary_category": paper.primary_category,
            })
        return results
    except Exception:
        return []


def normalize_items(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        title = item.get("title", "").replace("\n", " ").strip()
        if not title:
            continue
        published = item.get("published")
        pub_str = None
        if published:
            if isinstance(published, datetime):
                pub_str = published.isoformat()
            else:
                pub_str = str(published)
        summary = item.get("summary", "").replace("\n", " ").strip()
        if len(summary) > 250:
            summary = summary[:247] + "..."
        authors = item.get("authors", [])
        results.append({
            "id": hashlib.md5(f"arxiv:{item.get('entry_id', '')}".encode()).hexdigest(),
            "title": title,
            "url": item.get("pdf_url") or item.get("entry_id", ""),
            "source": "arxiv",
            "source_display": "arXiv",
            "published_at": pub_str,
            "summary": summary,
            "tags": item.get("categories", [])[:5],
            "category": "papers",
            "author": ", ".join(authors[:3]) + ("..." if len(authors) > 3 else ""),
            "score": None,
            "extra": {"primary_category": item.get("primary_category", "")},
        })
    return results
