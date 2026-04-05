from __future__ import annotations

import datetime
from collections import Counter

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from app.cache.cache_manager import cache

router = APIRouter()


def _get_cached(key: str) -> list[dict]:
    cached = cache.get(key)
    if cached:
        data = cached["data"]
        return data if isinstance(data, list) else []
    return []


def _top(items: list[dict], n: int) -> list[dict]:
    scored = sorted(
        [i for i in items if i.get("score") is not None],
        key=lambda x: x.get("score", 0),
        reverse=True,
    )
    unscored = [i for i in items if i.get("score") is None]
    return (scored + unscored)[:n]


def _keywords(items: list[dict], n: int = 12) -> list[str]:
    freq = Counter()
    stop = {"the","a","an","and","or","but","in","on","at","to","for","of","with","by",
            "from","is","are","was","were","be","been","has","have","had","do","does",
            "this","that","it","its","not","no","so","if","as","up","out","about",
            "all","now","get","first","make","like","over","after","new","show","hn",
            "using","via","vs","one","two","use","more","most","just","also","can",
            "will","would","could","should","may","might","we","you","they","how","what",
            "which","who","when","where","why","into","than","then","our","your","my"}
    for item in items:
        for w in item.get("title", "").lower().split():
            w = w.strip(".,!?:;()[]{}\"'`-")
            if len(w) > 2 and w not in stop and w.isalpha():
                freq[w] += 1
    return [w for w, _ in freq.most_common(n)]


def _fmt_date(iso: str | None) -> str:
    if not iso:
        return ""
    try:
        dt = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.strftime("%b %d, %Y")
    except Exception:
        return ""


def _build_html(news, papers, models, releases, researchers, trending) -> str:
    now = datetime.datetime.utcnow().strftime("%B %d, %Y at %H:%M UTC")
    all_news_count = len(news)
    keywords = _keywords(news)

    # Source breakdown
    src_count = Counter()
    for i in news:
        src_count[i.get("source_display", i.get("source", ""))] += 1

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>DataSci Pulse Report - {now}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: Georgia, 'Times New Roman', serif; color: #1a1a1a; background: #fff; max-width: 900px; margin: 0 auto; padding: 40px 24px; line-height: 1.7; }}
  h1 {{ font-size: 2.2em; border-bottom: 3px solid #4f46e5; padding-bottom: 12px; margin-bottom: 8px; }}
  .subtitle {{ color: #666; font-size: 0.95em; margin-bottom: 32px; }}
  h2 {{ font-size: 1.5em; color: #4f46e5; margin-top: 40px; margin-bottom: 16px; border-bottom: 1px solid #e5e7eb; padding-bottom: 8px; }}
  h3 {{ font-size: 1.1em; margin-top: 20px; margin-bottom: 4px; }}
  .stats {{ display: flex; gap: 16px; flex-wrap: wrap; margin: 20px 0; }}
  .stat {{ background: #f3f4f6; border-radius: 8px; padding: 16px 20px; flex: 1; min-width: 140px; text-align: center; }}
  .stat-num {{ font-size: 2em; font-weight: bold; color: #4f46e5; }}
  .stat-label {{ font-size: 0.85em; color: #666; }}
  .keywords {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0 24px; }}
  .kw {{ background: #eef2ff; color: #4338ca; padding: 4px 14px; border-radius: 20px; font-size: 0.85em; }}
  .item {{ margin-bottom: 24px; padding-bottom: 20px; border-bottom: 1px solid #f0f0f0; }}
  .item:last-child {{ border-bottom: none; }}
  .item-title {{ font-size: 1.05em; font-weight: bold; }}
  .item-title a {{ color: #1a1a1a; text-decoration: none; }}
  .item-title a:hover {{ color: #4f46e5; }}
  .item-meta {{ font-size: 0.8em; color: #888; margin: 4px 0 8px; }}
  .item-body {{ font-size: 0.95em; color: #333; }}
  .item-tags {{ margin-top: 6px; }}
  .tag {{ background: #f3f4f6; color: #555; padding: 2px 8px; border-radius: 4px; font-size: 0.75em; margin-right: 4px; }}
  .warning {{ background: #fef3c7; border-left: 4px solid #f59e0b; padding: 8px 12px; font-size: 0.85em; margin-top: 6px; }}
  .source-bar {{ display: flex; align-items: center; gap: 8px; margin: 4px 0; font-size: 0.85em; }}
  .source-bar-fill {{ height: 8px; background: #4f46e5; border-radius: 4px; }}
  .source-name {{ width: 160px; color: #555; }}
  .source-count {{ width: 30px; text-align: right; color: #888; }}
  .toc {{ background: #fafafa; border: 1px solid #e5e7eb; border-radius: 8px; padding: 20px; margin: 20px 0; }}
  .toc a {{ color: #4f46e5; text-decoration: none; }}
  .toc a:hover {{ text-decoration: underline; }}
  .toc li {{ margin: 6px 0; }}
  @media print {{ body {{ padding: 20px; }} }}
</style>
</head>
<body>
<h1>DataSci Pulse Report</h1>
<p class="subtitle">Generated on {now} | {all_news_count + len(papers) + len(models) + len(releases) + len(trending)} items compiled from 15 sources</p>

<div class="stats">
  <div class="stat"><div class="stat-num">{all_news_count}</div><div class="stat-label">News Articles</div></div>
  <div class="stat"><div class="stat-num">{len(papers)}</div><div class="stat-label">Research Papers</div></div>
  <div class="stat"><div class="stat-num">{len(models)}</div><div class="stat-label">Models</div></div>
  <div class="stat"><div class="stat-num">{len(releases)}</div><div class="stat-label">Library Updates</div></div>
</div>

<div class="toc">
<strong>Table of Contents</strong>
<ol>
<li><a href="#trending-topics">Trending Topics</a></li>
<li><a href="#top-stories">Top Stories ({min(len(news), 10)} articles)</a></li>
<li><a href="#papers">Research Papers ({min(len(papers), 10)} papers)</a></li>
<li><a href="#models">New Models ({min(len(models), 8)} models)</a></li>
<li><a href="#releases">Library Releases ({min(len(releases), 8)} updates)</a></li>
<li><a href="#trending">Trending on HuggingFace & GitHub ({min(len(trending), 6)} items)</a></li>
<li><a href="#researchers">Featured Researchers ({min(len(researchers), 5)} profiles)</a></li>
<li><a href="#sources">Source Breakdown</a></li>
</ol>
</div>
"""

    # Trending keywords
    html += '<h2 id="trending-topics">Trending Topics</h2>\n<div class="keywords">\n'
    for kw in keywords:
        html += f'<span class="kw">{kw}</span>\n'
    html += '</div>\n'

    # Top Stories
    html += f'<h2 id="top-stories">Top Stories</h2>\n'
    for item in _top(news, 10):
        title = item.get("title", "")
        url = item.get("url", "")
        source = item.get("source_display", item.get("source", ""))
        author = item.get("author", "")
        score = item.get("score")
        summary = item.get("summary", "")
        date = _fmt_date(item.get("published_at"))
        comments = item.get("extra", {}).get("num_comments", 0)

        meta_parts = [source]
        if author:
            meta_parts.append(f"by {author}")
        if date:
            meta_parts.append(date)
        if score:
            meta_parts.append(f"+{score:,}")
        if comments:
            meta_parts.append(f"{comments:,} comments")

        html += '<div class="item">\n'
        html += f'<div class="item-title"><a href="{url}" target="_blank">{title}</a></div>\n'
        html += f'<div class="item-meta">{" | ".join(meta_parts)}</div>\n'
        if summary:
            html += f'<div class="item-body">{summary}</div>\n'
        html += '</div>\n'

    # Papers
    html += f'<h2 id="papers">Research Papers</h2>\n'
    for item in _top(papers, 10):
        title = item.get("title", "")
        url = item.get("url", "")
        source = item.get("source_display", "")
        author = item.get("author", "")
        summary = item.get("summary", "")
        date = _fmt_date(item.get("published_at"))
        cites = item.get("score") or item.get("extra", {}).get("citation_count", 0)
        tags = [t for t in item.get("tags", []) if isinstance(t, str)]

        meta_parts = [source]
        if author:
            meta_parts.append(f"by {author}")
        if date:
            meta_parts.append(date)
        if cites:
            meta_parts.append(f"{cites:,} citations")

        html += '<div class="item">\n'
        html += f'<div class="item-title"><a href="{url}" target="_blank">{title}</a></div>\n'
        html += f'<div class="item-meta">{" | ".join(meta_parts)}</div>\n'
        if summary:
            html += f'<div class="item-body">{summary}</div>\n'
        if tags:
            html += '<div class="item-tags">' + "".join(f'<span class="tag">{t}</span>' for t in tags[:5]) + '</div>\n'
        html += '</div>\n'

    # Models
    html += f'<h2 id="models">New Models</h2>\n'
    for item in _top(models, 8):
        title = item.get("title", "")
        url = item.get("url", "")
        author = item.get("author", "")
        pipeline = item.get("extra", {}).get("pipeline_tag", "")
        downloads = item.get("extra", {}).get("downloads", 0)
        likes = item.get("score", 0)

        meta_parts = ["HuggingFace"]
        if author:
            meta_parts.append(f"by {author}")
        if pipeline:
            meta_parts.append(pipeline)

        body_parts = []
        if pipeline:
            body_parts.append(f"Designed for {pipeline.replace('-', ' ')} tasks.")
        if downloads:
            body_parts.append(f"Downloaded {downloads:,} times.")
        if likes:
            body_parts.append(f"{likes:,} likes.")

        html += '<div class="item">\n'
        html += f'<div class="item-title"><a href="{url}" target="_blank">{title}</a></div>\n'
        html += f'<div class="item-meta">{" | ".join(meta_parts)}</div>\n'
        if body_parts:
            html += f'<div class="item-body">{" ".join(body_parts)}</div>\n'
        html += '</div>\n'

    # Releases
    html += f'<h2 id="releases">Library Releases & Updates</h2>\n'
    for item in _top(releases, 8):
        title = item.get("title", "")
        url = item.get("url", "")
        summary = item.get("summary", "")
        date = _fmt_date(item.get("published_at"))
        is_dep = item.get("extra", {}).get("is_deprecated", False)

        html += '<div class="item">\n'
        html += f'<div class="item-title"><a href="{url}" target="_blank">{title}</a></div>\n'
        if date:
            html += f'<div class="item-meta">Released {date}</div>\n'
        if summary:
            html += f'<div class="item-body">{summary}</div>\n'
        if is_dep:
            html += '<div class="warning">Contains breaking changes or deprecation notices. Review changelog before upgrading.</div>\n'
        html += '</div>\n'

    # Trending
    html += f'<h2 id="trending">Trending on HuggingFace & GitHub</h2>\n'
    for item in _top(trending, 6):
        title = item.get("title", "")
        url = item.get("url", "")
        source = item.get("source_display", "")
        score = item.get("score", 0)
        stars = item.get("extra", {}).get("stars", 0)
        downloads = item.get("extra", {}).get("downloads", 0)

        meta_parts = [source]
        if stars:
            meta_parts.append(f"{stars:,} stars")
        elif score:
            meta_parts.append(f"{score:,} likes")
        if downloads:
            meta_parts.append(f"{downloads:,} downloads")

        html += '<div class="item">\n'
        html += f'<div class="item-title"><a href="{url}" target="_blank">{title}</a></div>\n'
        html += f'<div class="item-meta">{" | ".join(meta_parts)}</div>\n'
        summary = item.get("summary", "")
        if summary:
            html += f'<div class="item-body">{summary}</div>\n'
        html += '</div>\n'

    # Researchers
    html += f'<h2 id="researchers">Featured Researchers</h2>\n'
    for item in researchers[:5]:
        name = item.get("title", "")
        url = item.get("url", "")
        summary = item.get("summary", "")
        html += '<div class="item">\n'
        html += f'<div class="item-title"><a href="{url}" target="_blank">{name}</a></div>\n'
        if summary:
            html += f'<div class="item-body">{summary}</div>\n'
        html += '</div>\n'

    # Source breakdown
    total_src = sum(src_count.values())
    html += f'<h2 id="sources">Source Breakdown</h2>\n'
    html += f'<p style="color:#666;font-size:0.9em;margin-bottom:12px;">{total_src} articles from {len(src_count)} sources</p>\n'
    for src, cnt in src_count.most_common():
        pct = (cnt / max(total_src, 1)) * 100
        html += f'<div class="source-bar"><span class="source-name">{src}</span><div style="flex:1;background:#f0f0f0;border-radius:4px;"><div class="source-bar-fill" style="width:{pct}%;"></div></div><span class="source-count">{cnt}</span></div>\n'

    html += """
<hr style="margin-top:40px;border:none;border-top:2px solid #e5e7eb;">
<p style="text-align:center;color:#999;font-size:0.8em;margin-top:16px;">Generated by DataSci Pulse | datasci-pulse</p>
</body>
</html>"""
    return html


@router.get("/report", response_class=HTMLResponse)
async def generate_report():
    news = _get_cached("news")
    papers = _get_cached("papers")
    models = _get_cached("models")
    releases = _get_cached("releases")
    researchers = _get_cached("researchers")
    trending = _get_cached("trending")

    html = _build_html(news, papers, models, releases, researchers, trending)
    return HTMLResponse(content=html)
