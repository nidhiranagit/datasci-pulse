from __future__ import annotations

import hashlib
from datetime import datetime

import httpx

# Papers With Code API is deprecated (redirects to HuggingFace).
# We now use HuggingFace's Daily Papers API and model metadata for benchmarks/methods.

HF_API = "https://huggingface.co/api"


async def fetch_papers(limit: int = 30) -> list[dict]:
    """Fetch trending papers from HuggingFace Daily Papers."""
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(f"{HF_API}/daily_papers", params={"limit": limit})
            resp.raise_for_status()
            return resp.json()
    except Exception:
        return []


async def fetch_benchmarks(limit: int = 30) -> list[dict]:
    """Fetch models sorted by likes as proxy for benchmark-notable models."""
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            # Get recently updated models with evaluation results
            resp = await client.get(
                f"{HF_API}/models",
                params={
                    "sort": "lastModified",
                    "direction": -1,
                    "limit": limit,
                    "filter": "evaluation",
                },
            )
            resp.raise_for_status()
            data = resp.json()
            # If filter doesn't work, fall back to trending
            if not data:
                resp = await client.get(
                    f"{HF_API}/models",
                    params={"sort": "trendingScore", "direction": -1, "limit": limit},
                )
                resp.raise_for_status()
                data = resp.json()
            return data
    except Exception:
        return []


async def fetch_methods(limit: int = 30) -> list[dict]:
    """Fetch trending models with pipeline tags as proxy for techniques."""
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{HF_API}/models",
                params={"sort": "trendingScore", "direction": -1, "limit": limit * 2},
            )
            resp.raise_for_status()
            data = resp.json()
            # Group by pipeline_tag to show techniques
            seen_tags = set()
            methods = []
            for model in data:
                tag = model.get("pipeline_tag", "")
                if tag and tag not in seen_tags:
                    seen_tags.add(tag)
                    methods.append(model)
                if len(methods) >= limit:
                    break
            return methods
    except Exception:
        return []


async def fetch_datasets(limit: int = 30) -> list[dict]:
    """Fetch trending datasets from HuggingFace."""
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{HF_API}/datasets",
                params={"sort": "trendingScore", "direction": -1, "limit": limit},
            )
            resp.raise_for_status()
            return resp.json()
    except Exception:
        return []


def normalize_papers(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        title = item.get("title", "")
        paper = item.get("paper", {}) if isinstance(item.get("paper"), dict) else {}
        paper_id = paper.get("id", "")
        if not title:
            continue
        published = item.get("publishedAt")
        pub_str = None
        if published:
            try:
                pub_str = datetime.fromisoformat(published.replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        summary = paper.get("summary", "")
        if len(summary) > 250:
            summary = summary[:247] + "..."
        authors = paper.get("authors", [])
        author_names = []
        for a in authors[:3]:
            if isinstance(a, dict):
                author_names.append(a.get("name", ""))
            elif isinstance(a, str):
                author_names.append(a)
        results.append({
            "id": hashlib.md5(f"hf:paper:{paper_id or title}".encode()).hexdigest(),
            "title": title,
            "url": f"https://huggingface.co/papers/{paper_id}" if paper_id else "",
            "source": "huggingface",
            "source_display": "HF Daily Papers",
            "published_at": pub_str,
            "summary": summary,
            "tags": ["paper"],
            "category": "papers",
            "author": ", ".join(author_names),
            "score": paper.get("upvotes", 0),
            "extra": {"paper_id": paper_id, "upvotes": paper.get("upvotes", 0)},
        })
    return results


def normalize_benchmarks(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        model_id = item.get("modelId") or item.get("id", "")
        if not model_id:
            continue
        pipeline = item.get("pipeline_tag", "")
        last_mod = item.get("lastModified")
        published = None
        if last_mod:
            try:
                published = datetime.fromisoformat(last_mod.replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        tags = item.get("tags", [])[:5] if item.get("tags") else []
        results.append({
            "id": hashlib.md5(f"bench:{model_id}".encode()).hexdigest(),
            "title": f"{model_id}",
            "url": f"https://huggingface.co/{model_id}",
            "source": "huggingface",
            "source_display": "HuggingFace",
            "published_at": published,
            "summary": f"Pipeline: {pipeline} | Downloads: {item.get('downloads', 0):,}" if pipeline else f"Downloads: {item.get('downloads', 0):,}",
            "tags": ["benchmark"] + tags[:3],
            "category": "benchmarks",
            "author": model_id.split("/")[0] if "/" in model_id else "",
            "score": item.get("likes", 0),
            "extra": {"downloads": item.get("downloads", 0), "pipeline_tag": pipeline},
        })
    return results


def normalize_methods(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        model_id = item.get("modelId") or item.get("id", "")
        pipeline = item.get("pipeline_tag", "")
        if not model_id or not pipeline:
            continue
        last_mod = item.get("lastModified")
        published = None
        if last_mod:
            try:
                published = datetime.fromisoformat(last_mod.replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        results.append({
            "id": hashlib.md5(f"method:{pipeline}:{model_id}".encode()).hexdigest(),
            "title": f"{pipeline}: {model_id}",
            "url": f"https://huggingface.co/{model_id}",
            "source": "huggingface",
            "source_display": "HuggingFace",
            "published_at": published,
            "summary": f"Top trending model for {pipeline} task",
            "tags": ["technique", pipeline],
            "category": "techniques",
            "author": model_id.split("/")[0] if "/" in model_id else "",
            "score": item.get("likes", 0),
            "extra": {"downloads": item.get("downloads", 0), "pipeline_tag": pipeline},
        })
    return results


def normalize_datasets(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        ds_id = item.get("id", "")
        if not ds_id:
            continue
        last_mod = item.get("lastModified")
        published = None
        if last_mod:
            try:
                published = datetime.fromisoformat(last_mod.replace("Z", "+00:00")).isoformat()
            except Exception:
                pass
        results.append({
            "id": hashlib.md5(f"hf:dataset2:{ds_id}".encode()).hexdigest(),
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
