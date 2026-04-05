from typing import Optional, List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services import source_manager

router = APIRouter()


class SourceUpdate(BaseModel):
    enabled: Optional[bool] = None
    name: Optional[str] = None
    description: Optional[str] = None
    config: Optional[dict] = None


class NewSource(BaseModel):
    name: str
    url: str
    categories: Optional[List[str]] = None


@router.get("/settings/sources")
async def list_sources():
    return {"sources": source_manager.get_sources()}


@router.get("/settings/sources/{source_id}")
async def get_source(source_id: str):
    src = source_manager.get_source(source_id)
    if not src:
        raise HTTPException(status_code=404, detail="Source not found")
    return src


@router.put("/settings/sources/{source_id}")
async def update_source(source_id: str, body: SourceUpdate):
    updates = body.dict(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = source_manager.update_source(source_id, updates)
    if not result:
        raise HTTPException(status_code=404, detail="Source not found")
    return result


@router.post("/settings/sources")
async def add_source(body: NewSource):
    if not body.name or not body.url:
        raise HTTPException(status_code=400, detail="Name and URL are required")
    result = source_manager.add_source(body.name, body.url, body.categories)
    return result


@router.delete("/settings/sources/{source_id}")
async def remove_source(source_id: str):
    removed = source_manager.remove_source(source_id)
    if not removed:
        raise HTTPException(status_code=400, detail="Cannot delete builtin source or source not found")
    return {"deleted": True, "id": source_id}
