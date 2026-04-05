from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "DataSci Pulse"
    debug: bool = True

    # Tracked ML packages for PyPI monitoring
    tracked_packages: list[str] = [
        "torch", "tensorflow", "scikit-learn", "transformers", "langchain",
        "pandas", "numpy", "xgboost", "lightgbm", "keras", "jax",
        "sentence-transformers", "datasets", "accelerate", "peft",
        "diffusers", "openai", "anthropic", "llamaindex", "gradio",
    ]

    # RSS feed URLs
    rss_feeds: list[str] = [
        "https://towardsdatascience.com/feed",
        "https://machinelearningmastery.com/feed/",
        "https://www.fast.ai/index.xml",
        "https://deeplearning.ai/blog/feed/",
    ]

    # arXiv categories
    arxiv_categories: list[str] = ["cs.AI", "cs.LG", "cs.CL", "cs.CV", "stat.ML"]

    # Reddit subreddits
    subreddits: list[str] = ["MachineLearning", "datascience", "deeplearning"]

    # HN search terms
    hn_search_terms: list[str] = [
        "machine learning", "deep learning", "LLM", "GPT",
        "data science", "neural network", "AI research",
    ]

    # Cache TTLs in seconds
    cache_ttl_news: int = 600
    cache_ttl_models: int = 900
    cache_ttl_papers: int = 1800
    cache_ttl_researchers: int = 3600
    cache_ttl_benchmarks: int = 1800
    cache_ttl_datasets: int = 1800
    cache_ttl_trending: int = 900
    cache_ttl_releases: int = 3600
    cache_ttl_courses: int = 7200
    cache_ttl_techniques: int = 1800

    class Config:
        env_file = ".env"


settings = Settings()
