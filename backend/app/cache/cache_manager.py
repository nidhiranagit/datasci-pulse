from __future__ import annotations

import time
import json
import hashlib
import os
from pathlib import Path


CACHE_DIR = Path(__file__).parent.parent.parent / ".cache"


class CacheManager:
    def __init__(self, max_entries: int = 500):
        self.store: dict[str, dict] = {}
        self.max_entries = max_entries
        self.hits = 0
        self.misses = 0
        CACHE_DIR.mkdir(exist_ok=True)
        self._load_from_disk()

    def _make_key(self, endpoint: str, params: dict | None = None) -> str:
        raw = endpoint + ":" + json.dumps(params or {}, sort_keys=True)
        return hashlib.md5(raw.encode()).hexdigest()

    def get(self, endpoint: str, params: dict | None = None) -> dict | None:
        key = self._make_key(endpoint, params)
        entry = self.store.get(key)
        if entry is None:
            self.misses += 1
            return None
        if time.time() - entry["fetched_at"] < entry["ttl"]:
            self.hits += 1
            entry["last_accessed"] = time.time()
            return {"data": entry["data"], "is_stale": False}
        # Stale but still return it
        self.misses += 1
        return {"data": entry["data"], "is_stale": True}

    def set(self, endpoint: str, data: list, ttl: int, params: dict | None = None):
        key = self._make_key(endpoint, params)
        now = time.time()
        self.store[key] = {
            "data": data,
            "fetched_at": now,
            "ttl": ttl,
            "last_accessed": now,
        }
        self._evict_if_needed()
        self._save_to_disk(key)

    def _evict_if_needed(self):
        if len(self.store) <= self.max_entries:
            return
        sorted_keys = sorted(
            self.store.keys(), key=lambda k: self.store[k]["last_accessed"]
        )
        for k in sorted_keys[: len(self.store) - self.max_entries]:
            del self.store[k]
            disk_path = CACHE_DIR / f"{k}.json"
            if disk_path.exists():
                disk_path.unlink()

    def _save_to_disk(self, key: str):
        try:
            path = CACHE_DIR / f"{key}.json"
            entry = self.store[key]
            serializable = {
                "data": entry["data"],
                "fetched_at": entry["fetched_at"],
                "ttl": entry["ttl"],
            }
            path.write_text(json.dumps(serializable, default=str))
        except Exception:
            pass

    def _load_from_disk(self):
        try:
            for f in CACHE_DIR.glob("*.json"):
                try:
                    entry = json.loads(f.read_text())
                    self.store[f.stem] = {
                        "data": entry["data"],
                        "fetched_at": entry["fetched_at"],
                        "ttl": entry["ttl"],
                        "last_accessed": time.time(),
                    }
                except Exception:
                    pass
        except Exception:
            pass

    def stats(self) -> dict:
        return {
            "entries": len(self.store),
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": f"{self.hits / max(self.hits + self.misses, 1) * 100:.1f}%",
        }


cache = CacheManager()
