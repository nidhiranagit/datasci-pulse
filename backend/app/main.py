import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.cache.cache_manager import cache
from app.config import settings
from app.routers import (
    news, papers, models_router, researchers, benchmarks,
    datasets_router, trending, releases, courses, techniques,
    classification, research_ideas, search, settings_router, focus, digest, report,
    llm_arena,
)
from app.tasks.scheduler import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(start_scheduler())
    yield
    await stop_scheduler(task)


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5176", "http://127.0.0.1:5176"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(news.router, prefix="/api")
app.include_router(papers.router, prefix="/api")
app.include_router(models_router.router, prefix="/api")
app.include_router(researchers.router, prefix="/api")
app.include_router(benchmarks.router, prefix="/api")
app.include_router(datasets_router.router, prefix="/api")
app.include_router(trending.router, prefix="/api")
app.include_router(releases.router, prefix="/api")
app.include_router(courses.router, prefix="/api")
app.include_router(techniques.router, prefix="/api")
app.include_router(classification.router, prefix="/api")
app.include_router(research_ideas.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(settings_router.router, prefix="/api")
app.include_router(focus.router, prefix="/api")
app.include_router(digest.router, prefix="/api")
app.include_router(report.router, prefix="/api")
app.include_router(llm_arena.router, prefix="/api")


@app.get("/api/health")
async def health():
    return {"status": "ok", "cache": cache.stats()}


@app.get("/api/categories")
async def categories():
    return [
        {"id": "news", "label": "Latest News", "endpoint": "/api/news", "description": "ML/AI news from HN, Reddit, Dev.to"},
        {"id": "models", "label": "New Models", "endpoint": "/api/models", "description": "Newly released models on HuggingFace"},
        {"id": "papers", "label": "Research Papers", "endpoint": "/api/papers", "description": "Latest papers from arXiv & Semantic Scholar"},
        {"id": "researchers", "label": "Top Researchers", "endpoint": "/api/researchers", "description": "Active researchers and their work"},
        {"id": "benchmarks", "label": "Benchmarks", "endpoint": "/api/benchmarks", "description": "New benchmarks from Papers With Code"},
        {"id": "datasets", "label": "Datasets", "endpoint": "/api/datasets", "description": "New datasets from HuggingFace & PwC"},
        {"id": "trending", "label": "Trending HF", "endpoint": "/api/trending", "description": "Trending models & spaces on HuggingFace"},
        {"id": "releases", "label": "Library Releases", "endpoint": "/api/releases", "description": "ML library updates & deprecations"},
        {"id": "courses", "label": "Courses", "endpoint": "/api/courses", "description": "New courses & tutorials"},
        {"id": "techniques", "label": "Techniques", "endpoint": "/api/techniques", "description": "New methods from Papers With Code"},
        {"id": "classification", "label": "Classification Models", "endpoint": "/api/classification", "description": "Classification & recommendation models"},
        {"id": "research-ideas", "label": "Research Ideas", "endpoint": "/api/research-ideas", "description": "Research ideas & discussion"},
    ]
