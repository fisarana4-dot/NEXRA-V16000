import hashlib, hmac, os, time
from pathlib import Path
from fastapi import APIRouter, Header, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
router = APIRouter(); UI_FILE = Path("app/ui/radar_mobile.html")
def _valid_key(val: str | None) -> bool:
  keys = [k for k in (os.getenv("RADAR_API_KEY",""), os.getenv("RADAR_API_KEY_NEXT","")) if k]
  if not keys: return True
  return bool(val) and any(hmac.compare_digest(val, k) for k in keys)
@router.get("/radar-ui")
def radar_ui(): return FileResponse(UI_FILE)
@router.get("/api/radar/summary")
def radar_summary(req: Request, x_api_key: str | None = Header(default=None)):
  if not _valid_key(x_api_key): raise HTTPException(status_code=401, detail="unauthorized")
  body = {"status": "ok", "ts": int(time.time())}; etag = hashlib.sha256(str(body).encode()).hexdigest()[:16]
  if req.headers.get("if-none-match") == etag: return Response(status_code=304, headers={"ETag": etag})
  return JSONResponse(body, headers={"Cache-Control": "public, max-age=15", "ETag": etag})
