from typing import Optional, List
from datetime import datetime

from pydantic import BaseModel


class NewsItem(BaseModel):
    id: str
    title: str
    url: str
    source: str
    source_display: str
    published_at: Optional[datetime] = None
    summary: str = ""
    tags: List[str] = []
    category: str = ""
    author: str = ""
    score: Optional[int] = None
    extra: dict = {}


class CategoryResponse(BaseModel):
    items: List[NewsItem]
    total: int
    page: int = 1
    limit: int = 20
    is_stale: bool = False
    category: str = ""


class CategoryInfo(BaseModel):
    id: str
    label: str
    endpoint: str
    description: str
