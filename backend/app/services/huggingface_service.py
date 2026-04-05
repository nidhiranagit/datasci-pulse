from __future__ import annotations

import hashlib
from datetime import datetime

import httpx

HF_API = "https://huggingface.co/api"


async def fetch_models(limit: int = 30, task: str | None = None, search: str | None = None) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            params = {"sort": "trendingScore", "limit": limit, "direction": -1}
            if task:
                params["pipeline_tag"] = task
            if search:
                params["search"] = search
            resp = await client.get(f"{HF_API}/models", params=params)
            resp.raise_for_status()
            return resp.json()
    except Exception:
        return []


async def fetch_datasets(limit: int = 30, search: str | None = None) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            params = {"sort": "trendingScore", "limit": limit, "direction": -1}
            if search:
                params["search"] = search
            resp = await client.get(f"{HF_API}/datasets", params=params)
            resp.raise_for_status()
            return resp.json()
    except Exception:
        return []


async def fetch_spaces(limit: int = 30, search: str | None = None) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            params = {"sort": "trendingScore", "limit": limit, "direction": -1}
            if search:
                params["search"] = search
            resp = await client.get(f"{HF_API}/spaces", params=params)
            resp.raise_for_status()
            return resp.json()
    except Exception:
        return []


async def fetch_daily_papers(limit: int = 30) -> list[dict]:
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{HF_API}/daily_papers",
                params={"limit": limit},
            )
            resp.raise_for_status()
            return resp.json()
    except Exception:
        return []


def normalize_models(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        model_id = item.get("modelId") or item.get("id", "")
        if not model_id:
            continue
        last_mod = item.get("lastModified") or item.get("createdAt")
        published = None
        if last_mod:
            try:
                published = datetime.fromisoformat(last_mod.replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        pipeline = item.get("pipeline_tag", "")
        tags = item.get("tags", [])[:5] if item.get("tags") else []
        if pipeline and pipeline not in tags:
            tags.insert(0, pipeline)
        results.append({
            "id": hashlib.md5(f"hf:model:{model_id}".encode()).hexdigest(),
            "title": model_id,
            "url": f"https://huggingface.co/{model_id}",
            "source": "huggingface",
            "source_display": "HuggingFace",
            "published_at": published,
            "summary": f"Pipeline: {pipeline}" if pipeline else "Model",
            "tags": tags,
            "category": "models",
            "author": model_id.split("/")[0] if "/" in model_id else "",
            "score": item.get("likes", 0),
            "extra": {
                "downloads": item.get("downloads", 0),
                "pipeline_tag": pipeline,
                "trending_score": item.get("trendingScore", 0),
            },
        })
    return results


def normalize_datasets(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        ds_id = item.get("id", "")
        if not ds_id:
            continue
        last_mod = item.get("lastModified") or item.get("createdAt")
        published = None
        if last_mod:
            try:
                published = datetime.fromisoformat(last_mod.replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        results.append({
            "id": hashlib.md5(f"hf:dataset:{ds_id}".encode()).hexdigest(),
            "title": ds_id,
            "url": f"https://huggingface.co/datasets/{ds_id}",
            "source": "huggingface",
            "source_display": "HuggingFace Datasets",
            "published_at": published,
            "summary": item.get("description", "")[:200] if item.get("description") else "Dataset",
            "tags": item.get("tags", [])[:5] if item.get("tags") else [],
            "category": "datasets",
            "author": ds_id.split("/")[0] if "/" in ds_id else "",
            "score": item.get("likes", 0),
            "extra": {"downloads": item.get("downloads", 0)},
        })
    return results


def normalize_spaces(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        space_id = item.get("id", "")
        if not space_id:
            continue
        last_mod = item.get("lastModified") or item.get("createdAt")
        published = None
        if last_mod:
            try:
                published = datetime.fromisoformat(last_mod.replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        results.append({
            "id": hashlib.md5(f"hf:space:{space_id}".encode()).hexdigest(),
            "title": space_id,
            "url": f"https://huggingface.co/spaces/{space_id}",
            "source": "huggingface",
            "source_display": "HuggingFace Spaces",
            "published_at": published,
            "summary": item.get("cardData", {}).get("title", "") if isinstance(item.get("cardData"), dict) else "Space",
            "tags": item.get("tags", [])[:5] if item.get("tags") else [],
            "category": "trending",
            "author": space_id.split("/")[0] if "/" in space_id else "",
            "score": item.get("likes", 0),
            "extra": {"sdk": item.get("sdk", "")},
        })
    return results


def normalize_daily_papers(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        title = item.get("title", "")
        paper = item.get("paper", {})
        paper_id = paper.get("id", "") if isinstance(paper, dict) else ""
        if not title:
            continue
        published = item.get("publishedAt")
        pub_str = None
        if published:
            try:
                pub_str = datetime.fromisoformat(published.replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        summary = paper.get("summary", "") if isinstance(paper, dict) else ""
        if len(summary) > 250:
            summary = summary[:247] + "..."
        authors = paper.get("authors", []) if isinstance(paper, dict) else []
        author_names = []
        for a in authors[:3]:
            if isinstance(a, dict):
                author_names.append(a.get("name", ""))
            elif isinstance(a, str):
                author_names.append(a)
        results.append({
            "id": hashlib.md5(f"hf:paper:{paper_id}".encode()).hexdigest(),
            "title": title,
            "url": f"https://huggingface.co/papers/{paper_id}" if paper_id else "",
            "source": "huggingface",
            "source_display": "HF Daily Papers",
            "published_at": pub_str,
            "summary": summary,
            "tags": ["paper"],
            "category": "papers",
            "author": ", ".join(author_names),
            "score": item.get("paper", {}).get("upvotes", 0) if isinstance(item.get("paper"), dict) else 0,
            "extra": {"paper_id": paper_id},
        })
    return results
