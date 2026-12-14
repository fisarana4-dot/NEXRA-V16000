from fastapi import APIRouter, HTTPException
import httpx
router = APIRouter()
@router.get("/search")
async def search(q: str):
    try:
        async with httpx.AsyncClient(timeout=10) as c:
            r = await c.get("http://127.0.0.1:8888/search", params={"q": q, "format": "json"})
            r.raise_for_status()
            return r.json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(502, "Search unavailable")
