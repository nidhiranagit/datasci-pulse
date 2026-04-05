from __future__ import annotations

import json
from pathlib import Path

DATA_FILE = Path(__file__).parent.parent.parent / "data" / "sources.json"


def _load() -> dict:
    try:
        return json.loads(DATA_FILE.read_text())
    except Exception:
        return {"sources": []}


def _save(data: dict):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(data, indent=2))


def get_sources() -> list:
    return _load().get("sources", [])


def get_source(source_id: str) -> dict | None:
    for s in get_sources():
        if s["id"] == source_id:
            return s
    return None


def is_enabled(source_id: str) -> bool:
    src = get_source(source_id)
    if src is None:
        return True  # default to enabled for unknown sources
    return src.get("enabled", True)


def toggle_source(source_id: str, enabled: bool) -> dict | None:
    data = _load()
    for s in data["sources"]:
        if s["id"] == source_id:
            s["enabled"] = enabled
            _save(data)
            return s
    return None


def update_source(source_id: str, updates: dict) -> dict | None:
    data = _load()
    for s in data["sources"]:
        if s["id"] == source_id:
            if "name" in updates:
                s["name"] = updates["name"]
            if "enabled" in updates:
                s["enabled"] = updates["enabled"]
            if "config" in updates:
                s["config"] = updates["config"]
            if "description" in updates:
                s["description"] = updates["description"]
            _save(data)
            return s
    return None


def add_source(name: str, url: str, categories: list = None) -> dict:
    data = _load()
    # Generate ID from name
    source_id = "custom_" + name.lower().replace(" ", "_").replace("-", "_")

    # Ensure unique ID
    existing_ids = {s["id"] for s in data["sources"]}
    base_id = source_id
    counter = 1
    while source_id in existing_ids:
        source_id = f"{base_id}_{counter}"
        counter += 1

    new_source = {
        "id": source_id,
        "name": name,
        "type": "rss",
        "enabled": True,
        "builtin": False,
        "categories": categories or ["news", "courses"],
        "description": f"Custom RSS feed: {url}",
        "config": {"feeds": [url]},
    }
    data["sources"].append(new_source)
    _save(data)
    return new_source


def remove_source(source_id: str) -> bool:
    data = _load()
    original_len = len(data["sources"])
    data["sources"] = [
        s for s in data["sources"]
        if not (s["id"] == source_id and not s.get("builtin", True))
    ]
    if len(data["sources"]) < original_len:
        _save(data)
        return True
    return False


def get_custom_rss_feeds() -> list:
    """Get all RSS feed URLs from enabled custom sources."""
    feeds = []
    for s in get_sources():
        if s.get("type") == "rss" and s.get("enabled", True) and not s.get("builtin", True):
            feeds.extend(s.get("config", {}).get("feeds", []))
    return feeds


def get_builtin_rss_feeds() -> list:
    """Get RSS feed URLs from the builtin RSS source (if enabled)."""
    for s in get_sources():
        if s["id"] == "rss" and s.get("enabled", True):
            return s.get("config", {}).get("feeds", [])
    return []
