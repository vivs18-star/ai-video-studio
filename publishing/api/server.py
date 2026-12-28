"""Local FastAPI server for the AI Video Studio Publishing Dashboard (binds to 127.0.0.1 only)."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from publishing import db
from publishing.modules.publishing_module import PublishingModule
from publishing.modules.social_account_module import SocialAccountModule
from publishing.worker.upload_worker import UploadWorker

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
db.init_db()

app = FastAPI(title="AI Video Studio — Publishing Dashboard", version="1.0.0")
accounts_mod = SocialAccountModule()
publishing_mod = PublishingModule()
worker = UploadWorker()

DASHBOARD_HTML = Path(__file__).resolve().parents[1] / "dashboard" / "index.html"
STUDIO_OUTPUT = Path(__file__).resolve().parents[2] / "output"


@app.on_event("startup")
def _startup() -> None:
    worker.start()


@app.on_event("shutdown")
def _shutdown() -> None:
    worker.stop()


class DraftPayload(BaseModel):
    video_path: str
    cover_path: str | None = None
    title: str = ""
    caption: str = ""
    description: str = ""
    hashtags: list[str] = []
    tags: list[str] = []
    privacy_status: str = "private"
    scheduled_at: str | None = None
    platforms: list[str] = ["youtube", "instagram"]


class ApprovePayload(BaseModel):
    draft_id: int
    account_ids: list[int]
    explicit_confirm: bool


@app.get("/", response_class=HTMLResponse)
def dashboard() -> HTMLResponse:
    return HTMLResponse(DASHBOARD_HTML.read_text(encoding="utf-8"))


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "local_only": True}


@app.get("/api/accounts")
def get_accounts() -> list[dict[str, Any]]:
    return accounts_mod.list_connected()


@app.delete("/api/accounts/{account_id}")
def disconnect_account(account_id: int) -> dict[str, Any]:
    try:
        return accounts_mod.disconnect_account(account_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@app.get("/api/videos")
def list_output_videos() -> list[dict[str, Any]]:
    STUDIO_OUTPUT.mkdir(parents=True, exist_ok=True)
    return [
        {"name": p.name, "path": str(p), "size_mb": round(p.stat().st_size / (1024 * 1024), 2)}
        for p in sorted(STUDIO_OUTPUT.glob("*.mp4"))
    ]


@app.get("/api/videos/stream/{filename}")
def stream_video(filename: str) -> FileResponse:
    target = (STUDIO_OUTPUT / filename).resolve()
    if target.parent != STUDIO_OUTPUT.resolve() or not target.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    return FileResponse(str(target), media_type="video/mp4")


@app.post("/api/drafts")
def create_draft(payload: DraftPayload) -> dict[str, Any]:
    try:
        return publishing_mod.prepare_draft(payload.model_dump(), payload.platforms)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/publish/confirm")
def confirm_publish(payload: ApprovePayload) -> dict[str, Any]:
    try:
        jobs = publishing_mod.approve_and_queue(payload.draft_id, payload.account_ids, payload.explicit_confirm)
        return {"queued": jobs}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/jobs")
def get_jobs() -> list[dict[str, Any]]:
    return db.list_jobs()
