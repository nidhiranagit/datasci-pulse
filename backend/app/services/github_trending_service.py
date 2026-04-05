from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone

import httpx

GITHUB_API = "https://api.github.com"

ML_TOPICS = ["machine-learning", "deep-learning", "artificial-intelligence", "llm", "transformers"]


async def fetch_items(limit: int = 30, days: int = 30) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
            resp = await client.get(
                f"{GITHUB_API}/search/repositories",
                params={
                    "q": f"machine learning OR deep learning OR LLM created:>{since}",
                    "sort": "stars",
                    "order": "desc",
                    "per_page": min(limit, 30),
                },
                headers={"Accept": "application/vnd.github.v3+json"},
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("items", [])
    except Exception:
        return []


def normalize_items(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        name = item.get("full_name", "")
        if not name:
            continue
        published = None
        if item.get("created_at"):
            try:
                published = datetime.fromisoformat(item["created_at"].replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        desc = item.get("description", "") or ""
        if len(desc) > 200:
            desc = desc[:197] + "..."
        lang = item.get("language", "")
        topics = item.get("topics", [])[:5]
        tags = topics if topics else []
        if lang and lang not in tags:
            tags.insert(0, lang)
        results.append({
            "id": hashlib.md5(f"github:{name}".encode()).hexdigest(),
            "title": name,
            "url": item.get("html_url", ""),
            "source": "github",
            "source_display": "GitHub",
            "published_at": published,
            "summary": desc,
            "tags": tags,
            "category": "trending",
            "author": item.get("owner", {}).get("login", ""),
            "score": item.get("stargazers_count", 0),
            "extra": {
                "stars": item.get("stargazers_count", 0),
                "forks": item.get("forks_count", 0),
                "language": lang,
                "open_issues": item.get("open_issues_count", 0),
            },
        })
    return results
