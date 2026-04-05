from __future__ import annotations

import datetime
from collections import Counter

from fastapi import APIRouter

from app.cache.cache_manager import cache

router = APIRouter()


def _extract_keywords(items: list[dict], top_n: int = 15) -> list[dict]:
    word_freq = Counter()
    stop_words = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
        "has", "have", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "can", "this", "that", "these", "those",
        "it", "its", "i", "we", "you", "he", "she", "they", "my", "your",
        "his", "her", "our", "their", "what", "which", "who", "whom", "how",
        "when", "where", "why", "not", "no", "so", "if", "as", "up", "out",
        "about", "into", "than", "then", "just", "also", "more", "most",
        "new", "show", "hn", "using", "via", "vs", "one", "two", "use",
        "all", "now", "get", "first", "make", "like", "over", "after",
    }
    for item in items:
        title = item.get("title", "").lower()
        words = [w.strip(".,!?:;()[]{}\"'`-") for w in title.split()]
        for w in words:
            if len(w) > 2 and w not in stop_words and w.isalpha():
                word_freq[w] += 1
        for tag in item.get("tags", []):
            if isinstance(tag, str) and len(tag) > 1:
                word_freq[tag.lower()] += 1
    return [{"word": w, "count": c} for w, c in word_freq.most_common(top_n)]


def _group_by_source(items: list[dict]) -> dict:
    source_counts = Counter()
    for item in items:
        source_counts[item.get("source_display", item.get("source", "unknown"))] += 1
    return dict(source_counts.most_common())


def _top_items_full(items: list[dict], n: int = 10) -> list[dict]:
    scored = [i for i in items if i.get("score") is not None]
    scored.sort(key=lambda x: x.get("score", 0), reverse=True)
    unscored = [i for i in items if i.get("score") is None]
    top = scored[:n]
    if len(top) < n:
        top.extend(unscored[:n - len(top)])
    return [
        {
            "title": i["title"],
            "source": i.get("source_display", i.get("source", "")),
            "url": i.get("url", ""),
            "score": i.get("score"),
            "author": i.get("author", ""),
            "summary": i.get("summary", ""),
            "published_at": i.get("published_at"),
            "tags": i.get("tags", []),
            "extra": i.get("extra", {}),
        }
        for i in top
    ]


def _write_news_writeups(items: list[dict], count: int = 5) -> list[dict]:
    """Generate readable write-ups for top news stories."""
    top = _top_items_full(items, count)
    writeups = []
    for item in top:
        title = item["title"]
        source = item["source"]
        author = item.get("author", "")
        score = item.get("score")
        summary = item.get("summary", "")
        url = item.get("url", "")
        comments = item.get("extra", {}).get("num_comments", 0)

        # Build the write-up
        parts = []

        # Opening line
        if author:
            parts.append(f'"{title}" — shared by {author} on {source}.')
        else:
            parts.append(f'"{title}" — via {source}.')

        # Engagement
        engagement = []
        if score and score > 0:
            engagement.append(f"{score:,} upvotes")
        if comments and comments > 0:
            engagement.append(f"{comments:,} comments")
        if engagement:
            parts.append(f"This story gained significant traction with {' and '.join(engagement)}, making it one of the most discussed topics right now.")

        # Summary/description
        if summary:
            parts.append(summary)

        # Impact
        tags = [t for t in item.get("tags", []) if isinstance(t, str)]
        if tags:
            parts.append(f"Topics covered: {', '.join(tags[:5])}.")

        writeups.append({
            "title": title,
            "url": url,
            "source": source,
            "score": score,
            "writeup": " ".join(parts),
        })
    return writeups


def _write_paper_writeups(items: list[dict], count: int = 5) -> list[dict]:
    """Generate readable write-ups for top papers."""
    top = _top_items_full(items, count)
    writeups = []
    for item in top:
        title = item["title"]
        source = item["source"]
        author = item.get("author", "")
        summary = item.get("summary", "")
        url = item.get("url", "")
        citations = item.get("score") or item.get("extra", {}).get("citation_count", 0)
        tags = [t for t in item.get("tags", []) if isinstance(t, str)]

        parts = []
        parts.append(f'"{title}"')
        if author:
            parts.append(f"by {author}.")
        else:
            parts.append(f"published on {source}.")

        if summary:
            parts.append(summary)

        if citations and citations > 0:
            parts.append(f"This paper has received {citations:,} citations, indicating significant impact in the field.")

        if tags:
            field = ", ".join(tags[:3])
            parts.append(f"Research area: {field}.")

        writeups.append({
            "title": title,
            "url": url,
            "source": source,
            "writeup": " ".join(parts),
        })
    return writeups


def _write_model_writeups(items: list[dict], count: int = 5) -> list[dict]:
    """Generate readable write-ups for top models."""
    top = _top_items_full(items, count)
    writeups = []
    for item in top:
        title = item["title"]
        url = item.get("url", "")
        pipeline = item.get("extra", {}).get("pipeline_tag", "")
        downloads = item.get("extra", {}).get("downloads", 0)
        likes = item.get("score", 0)
        author = item.get("author", "")

        parts = []
        parts.append(f"{title}")
        if author:
            parts.append(f"by {author}.")
        if pipeline:
            parts.append(f"This model is designed for {pipeline.replace('-', ' ')} tasks.")
        if downloads and downloads > 0:
            parts.append(f"It has been downloaded {downloads:,} times")
            if likes and likes > 0:
                parts.append(f"and received {likes:,} likes on HuggingFace,")
            parts.append("showing strong adoption by the community.")
        elif likes and likes > 0:
            parts.append(f"It has {likes:,} likes on HuggingFace.")

        writeups.append({
            "title": title,
            "url": url,
            "writeup": " ".join(parts),
        })
    return writeups


def _write_release_writeups(items: list[dict], count: int = 5) -> list[dict]:
    """Generate readable write-ups for library releases."""
    top = _top_items_full(items, count)
    writeups = []
    for item in top:
        title = item["title"]
        url = item.get("url", "")
        summary = item.get("summary", "")
        pkg = item.get("extra", {}).get("package", "")
        version = item.get("extra", {}).get("version", "")
        is_deprecated = item.get("extra", {}).get("is_deprecated", False)

        parts = []
        parts.append(f"{title} has been released.")
        if summary:
            parts.append(summary)
        if is_deprecated:
            parts.append("WARNING: This release includes deprecation notices or breaking changes. Review the changelog before upgrading.")
        else:
            parts.append("Check the release notes for new features, bug fixes, and improvements that could benefit your projects.")

        writeups.append({
            "title": title,
            "url": url,
            "writeup": " ".join(parts),
            "is_deprecated": is_deprecated,
        })
    return writeups


@router.get("/digest")
async def get_digest():
    """Generate a full readable digest of all cached data."""
    sections = {}

    category_keys = [
        ("news", "Latest News"),
        ("papers", "Research Papers"),
        ("models", "New Models"),
        ("trending", "Trending"),
        ("datasets", "Datasets"),
        ("releases", "Library Releases"),
        ("researchers", "Top Researchers"),
    ]

    all_items = []
    all_news = []
    all_papers = []
    all_models = []
    all_releases = []
    all_researchers = []
    category_stats = {}

    for key, label in category_keys:
        cached = cache.get(key)
        items = []
        if cached:
            items = cached["data"] if isinstance(cached["data"], list) else []
        category_stats[label] = len(items)
        if key == "news":
            all_news = items
            all_items.extend(items)
        elif key == "papers":
            all_papers = items
        elif key == "models":
            all_models = items
        elif key == "releases":
            all_releases = items
        elif key == "researchers":
            all_researchers = items

    # Generate readable write-ups
    sections["news"] = {
        "total": len(all_news),
        "writeups": _write_news_writeups(all_news, 5),
        "sources": _group_by_source(all_news),
    }
    sections["papers"] = {
        "total": len(all_papers),
        "writeups": _write_paper_writeups(all_papers, 5),
    }
    sections["models"] = {
        "total": len(all_models),
        "writeups": _write_model_writeups(all_models, 5),
    }
    sections["releases"] = {
        "total": len(all_releases),
        "writeups": _write_release_writeups(all_releases, 5),
    }
    sections["researchers"] = {
        "total": len(all_researchers),
        "top": [
            {"title": i["title"], "summary": i.get("summary", ""), "url": i.get("url", "")}
            for i in all_researchers[:5]
        ],
    }

    trending_keywords = _extract_keywords(all_items)

    return {
        "generated_at": datetime.datetime.utcnow().isoformat(),
        "total_items": sum(category_stats.values()),
        "category_stats": category_stats,
        "trending_keywords": trending_keywords,
        "sections": sections,
    }
