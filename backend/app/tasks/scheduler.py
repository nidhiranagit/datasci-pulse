import asyncio
import logging

from app.cache.cache_manager import cache
from app.config import settings
from app.services import (
    hackernews_service, devto_service, reddit_service,
    arxiv_service, huggingface_service, paperswithcode_service,
    semantic_scholar_service, pypi_service, rss_service,
    googlenews_service, medium_service, openai_forum_service,
    msresearch_service, marktechpost_service, github_trending_service,
)
from app.services.source_manager import is_enabled, get_custom_rss_feeds

logger = logging.getLogger("scheduler")
_running = True


async def _refresh_news():
    try:
        items = []
        if is_enabled("hackernews"):
            raw = await hackernews_service.fetch_items(limit=30, days=7)
            items.extend(hackernews_service.normalize_items(raw))
        if is_enabled("devto"):
            raw = await devto_service.fetch_items(limit=30, days=7)
            items.extend(devto_service.normalize_items(raw))
        if is_enabled("reddit"):
            raw = await reddit_service.fetch_items(limit=25, days=7)
            items.extend(reddit_service.normalize_items(raw))
        if is_enabled("googlenews"):
            raw = await googlenews_service.fetch_items()
            items.extend(googlenews_service.normalize_items(raw))
        if is_enabled("medium"):
            raw = await medium_service.fetch_items()
            items.extend(medium_service.normalize_items(raw))
        if is_enabled("openai_forum"):
            raw = await openai_forum_service.fetch_items(limit=20)
            items.extend(openai_forum_service.normalize_items(raw))
        if is_enabled("msresearch"):
            raw = await msresearch_service.fetch_items(limit=15)
            items.extend(msresearch_service.normalize_items(raw))
        if is_enabled("marktechpost"):
            raw = await marktechpost_service.fetch_items(limit=15)
            items.extend(marktechpost_service.normalize_items(raw))
        items.sort(key=lambda x: x.get("score") or 0, reverse=True)
        cache.set("news", items, settings.cache_ttl_news)
        logger.info(f"Refreshed news: {len(items)} items")
    except Exception as e:
        logger.error(f"News refresh failed: {e}")


async def _refresh_papers():
    try:
        items = []
        if is_enabled("arxiv"):
            raw = await arxiv_service.fetch_items(limit=50, days=7)
            items.extend(arxiv_service.normalize_items(raw))
        if is_enabled("semanticscholar"):
            raw = await semantic_scholar_service.fetch_papers(limit=20)
            items.extend(semantic_scholar_service.normalize_papers(raw))
        if is_enabled("huggingface"):
            raw = await huggingface_service.fetch_daily_papers(limit=20)
            items.extend(huggingface_service.normalize_daily_papers(raw))
        cache.set("papers", items, settings.cache_ttl_papers)
        logger.info(f"Refreshed papers: {len(items)} items")
    except Exception as e:
        logger.error(f"Papers refresh failed: {e}")


async def _refresh_huggingface():
    if not is_enabled("huggingface"):
        return
    try:
        models_raw = await huggingface_service.fetch_models(limit=30)
        models = huggingface_service.normalize_models(models_raw)
        cache.set("models", models, settings.cache_ttl_models)

        datasets_raw = await huggingface_service.fetch_datasets(limit=30)
        datasets = huggingface_service.normalize_datasets(datasets_raw)
        cache.set("datasets", datasets, settings.cache_ttl_datasets)

        spaces_raw = await huggingface_service.fetch_spaces(limit=30)
        spaces = huggingface_service.normalize_spaces(spaces_raw)
        trending = models + spaces
        for item in trending:
            item["category"] = "trending"
        # Add GitHub trending repos
        if is_enabled("github"):
            gh_raw = await github_trending_service.fetch_items(limit=20)
            trending.extend(github_trending_service.normalize_items(gh_raw))
        cache.set("trending", trending, settings.cache_ttl_trending)
        logger.info(f"Refreshed HF+GH: {len(models)} models, {len(datasets)} datasets, {len(spaces)} spaces")
    except Exception as e:
        logger.error(f"HF refresh failed: {e}")


async def _refresh_pwc():
    if not is_enabled("paperswithcode"):
        return
    try:
        raw = await paperswithcode_service.fetch_benchmarks(limit=30)
        cache.set("benchmarks", paperswithcode_service.normalize_benchmarks(raw), settings.cache_ttl_benchmarks)
        raw = await paperswithcode_service.fetch_methods(limit=30)
        cache.set("techniques", paperswithcode_service.normalize_methods(raw), settings.cache_ttl_techniques)
        logger.info("Refreshed PwC benchmarks + techniques")
    except Exception as e:
        logger.error(f"PwC refresh failed: {e}")


async def _refresh_releases():
    if not is_enabled("pypi"):
        return
    try:
        raw = await pypi_service.fetch_items(days=30)
        items = pypi_service.normalize_items(raw)
        cache.set("releases", items, settings.cache_ttl_releases)
        logger.info(f"Refreshed releases: {len(items)} items")
    except Exception as e:
        logger.error(f"Releases refresh failed: {e}")


async def _refresh_courses():
    if not is_enabled("rss"):
        return
    try:
        raw = await rss_service.fetch_items()
        custom_feeds = get_custom_rss_feeds()
        if custom_feeds:
            raw.extend(await rss_service.fetch_items(feed_urls=custom_feeds))
        items = rss_service.normalize_items(raw, category="courses")
        cache.set("courses", items, settings.cache_ttl_courses)
        logger.info(f"Refreshed courses: {len(items)} items")
    except Exception as e:
        logger.error(f"Courses refresh failed: {e}")


async def _refresh_researchers():
    if not is_enabled("semanticscholar"):
        return
    try:
        raw = await semantic_scholar_service.fetch_influential_authors(limit=40)
        items = semantic_scholar_service.normalize_authors(raw)
        cache.set("researchers", items, settings.cache_ttl_researchers)
        logger.info(f"Refreshed researchers: {len(items)} items")
    except Exception as e:
        logger.error(f"Researchers refresh failed: {e}")


async def start_scheduler():
    global _running
    _running = True
    logger.info("Starting background scheduler...")

    await _refresh_news()
    await asyncio.sleep(2)
    await _refresh_papers()
    await asyncio.sleep(2)
    await _refresh_huggingface()
    await asyncio.sleep(2)
    await _refresh_pwc()
    await asyncio.sleep(2)
    await _refresh_releases()
    await asyncio.sleep(2)
    await _refresh_courses()
    await asyncio.sleep(2)
    await _refresh_researchers()

    cycle = 0
    while _running:
        await asyncio.sleep(60)
        cycle += 1
        if cycle % 10 == 0:
            await _refresh_news()
        if cycle % 15 == 0:
            await _refresh_huggingface()
        if cycle % 30 == 0:
            await _refresh_papers()
            await _refresh_pwc()
        if cycle % 60 == 0:
            await _refresh_releases()
            await _refresh_researchers()
        if cycle % 120 == 0:
            await _refresh_courses()
            cycle = 0


async def stop_scheduler(task: asyncio.Task):
    global _running
    _running = False
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
