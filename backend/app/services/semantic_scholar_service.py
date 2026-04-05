from __future__ import annotations

import hashlib
from datetime import datetime

import httpx

BASE_URL = "https://api.semanticscholar.org/graph/v1"
FIELDS = "title,abstract,authors,year,citationCount,url,openAccessPdf,publicationDate,fieldsOfStudy"


async def fetch_papers(query: str = "machine learning", limit: int = 30) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(
                f"{BASE_URL}/paper/search",
                params={
                    "query": query,
                    "limit": min(limit, 100),
                    "fields": FIELDS,
                    "sort": "publicationDate:desc",
                },
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("data", [])
    except Exception:
        return []


async def fetch_influential_authors(limit: int = 40) -> list[dict]:
    """Fetch top AI/ML researchers using curated list with live S2 stats."""
    from app.services.researchers_data import TOP_RESEARCHERS
    import asyncio

    results = []
    async with httpx.AsyncClient(timeout=15.0) as client:
        # Batch fetch author details - process in small groups to avoid rate limits
        batch_size = 5
        researchers = TOP_RESEARCHERS[:limit]
        for i in range(0, len(researchers), batch_size):
            batch = researchers[i:i + batch_size]
            tasks = []
            for name, author_id, expertise in batch:
                tasks.append(_fetch_author_detail(client, name, author_id, expertise))
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            for r in batch_results:
                if isinstance(r, dict):
                    results.append(r)
            if i + batch_size < len(researchers):
                await asyncio.sleep(1)  # Rate limit pause between batches

    # If S2 failed for most, return static data
    if len(results) < 5:
        results = []
        for name, author_id, expertise in researchers:
            results.append({
                "authorId": author_id,
                "name": name,
                "expertise": expertise,
                "url": f"https://www.semanticscholar.org/author/{author_id}",
            })

    return results


async def _fetch_author_detail(client, name: str, author_id: str, expertise: str) -> dict:
    try:
        resp = await client.get(
            f"{BASE_URL}/author/{author_id}",
            params={"fields": "name,hIndex,citationCount,paperCount,url"},
        )
        if resp.status_code == 200:
            data = resp.json()
            data["expertise"] = expertise
            return data
        # Fallback to static info
        return {
            "authorId": author_id,
            "name": name,
            "expertise": expertise,
            "url": f"https://www.semanticscholar.org/author/{author_id}",
        }
    except Exception:
        return {
            "authorId": author_id,
            "name": name,
            "expertise": expertise,
            "url": f"https://www.semanticscholar.org/author/{author_id}",
        }


async def search_authors(query: str = "deep learning", limit: int = 20) -> list[dict]:
    """Search for specific authors by name."""
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{BASE_URL}/author/search",
                params={"query": query, "limit": limit, "fields": "name,hIndex,citationCount,paperCount,url"},
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("data", [])
    except Exception:
        return []


def normalize_papers(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        title = item.get("title", "")
        if not title:
            continue
        url = item.get("url", "")
        pdf = item.get("openAccessPdf")
        if pdf and isinstance(pdf, dict):
            url = pdf.get("url", url)
        published = None
        if item.get("publicationDate"):
            try:
                published = datetime.fromisoformat(item["publicationDate"]).isoformat()
            except Exception:
                pass
        abstract = item.get("abstract", "") or ""
        if len(abstract) > 250:
            abstract = abstract[:247] + "..."
        authors = item.get("authors", [])
        author_names = [a.get("name", "") for a in authors[:3]]
        results.append({
            "id": hashlib.md5(f"s2:{item.get('paperId', '')}".encode()).hexdigest(),
            "title": title,
            "url": url or f"https://www.semanticscholar.org/paper/{item.get('paperId', '')}",
            "source": "semanticscholar",
            "source_display": "Semantic Scholar",
            "published_at": published,
            "summary": abstract,
            "tags": item.get("fieldsOfStudy", []) or [],
            "category": "papers",
            "author": ", ".join(author_names),
            "score": item.get("citationCount"),
            "extra": {"citation_count": item.get("citationCount", 0), "year": item.get("year")},
        })
    return results


def normalize_authors(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        name = item.get("name", "")
        if not name:
            continue
        author_id = item.get("authorId", "")
        h_index = item.get("hIndex") or item.get("h_index")
        paper_count = item.get("paperCount") or item.get("paper_count", 0)
        citation_count = item.get("citationCount") or item.get("total_citations", 0)

        expertise = item.get("expertise", "")
        summary_parts = []
        if expertise:
            summary_parts.append(expertise)
        if h_index:
            summary_parts.append(f"h-index: {h_index}")
        if paper_count:
            summary_parts.append(f"Papers: {paper_count:,}")
        if citation_count:
            summary_parts.append(f"Citations: {citation_count:,}")

        results.append({
            "id": hashlib.md5(f"s2:author:{author_id}".encode()).hexdigest(),
            "title": name,
            "url": item.get("url") or f"https://www.semanticscholar.org/author/{author_id}",
            "source": "semanticscholar",
            "source_display": "Semantic Scholar",
            "published_at": None,
            "summary": " | ".join(summary_parts) if summary_parts else "Researcher",
            "tags": ["researcher"],
            "category": "researchers",
            "author": name,
            "score": h_index or 0,
            "extra": {
                "h_index": h_index,
                "paper_count": paper_count,
                "citation_count": citation_count,
                "author_id": author_id,
            },
        })
    results.sort(key=lambda x: x.get("score") or 0, reverse=True)
    return results
