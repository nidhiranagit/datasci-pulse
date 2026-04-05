import hashlib
from datetime import datetime, timezone, timedelta

import httpx

from app.config import settings


async def fetch_items(days: int = 30) -> list[dict]:
    results = []
    async with httpx.AsyncClient(timeout=15.0) as client:
        for pkg in settings.tracked_packages:
            try:
                resp = await client.get(f"https://pypi.org/pypi/{pkg}/json")
                resp.raise_for_status()
                data = resp.json()
                info = data.get("info", {})
                releases = data.get("releases", {})

                # Find recent releases
                cutoff = datetime.now(timezone.utc) - timedelta(days=days)
                for version, files in releases.items():
                    if not files:
                        continue
                    upload_time = files[0].get("upload_time_iso_8601") or files[0].get("upload_time", "")
                    if not upload_time:
                        continue
                    try:
                        if upload_time.endswith("Z"):
                            upload_time = upload_time.replace("Z", "+00:00")
                        dt = datetime.fromisoformat(upload_time)
                        if dt.tzinfo is None:
                            dt = dt.replace(tzinfo=timezone.utc)
                        if dt > cutoff:
                            results.append({
                                "package": pkg,
                                "version": version,
                                "upload_time": dt.isoformat(),
                                "summary": info.get("summary", ""),
                                "home_page": info.get("home_page") or info.get("project_url") or f"https://pypi.org/project/{pkg}/",
                                "description": info.get("description", ""),
                            })
                    except Exception:
                        continue
            except Exception:
                continue
    results.sort(key=lambda x: x.get("upload_time", ""), reverse=True)
    return results


def normalize_items(raw: list[dict]) -> list[dict]:
    results = []
    for item in raw:
        pkg = item.get("package", "")
        version = item.get("version", "")
        if not pkg:
            continue
        desc = item.get("description", "")
        is_deprecated = any(
            kw in desc.lower()
            for kw in ["deprecated", "breaking change", "removed", "end of life", "no longer maintained"]
        )
        summary = item.get("summary", "")
        if is_deprecated:
            summary = f"[WARNING] {summary}"
        tags = ["release"]
        if is_deprecated:
            tags.append("deprecated")
        results.append({
            "id": hashlib.md5(f"pypi:{pkg}:{version}".encode()).hexdigest(),
            "title": f"{pkg} v{version}",
            "url": f"https://pypi.org/project/{pkg}/{version}/",
            "source": "pypi",
            "source_display": "PyPI",
            "published_at": item.get("upload_time"),
            "summary": summary[:200],
            "tags": tags,
            "category": "releases",
            "author": "",
            "score": None,
            "extra": {"is_deprecated": is_deprecated, "package": pkg, "version": version},
        })
    return results
