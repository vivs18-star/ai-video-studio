"""Background upload worker: processes approved publish_jobs with retries & status tracking."""
from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Any

from publishing import db
from publishing.modules.instagram_module import InstagramModule
from publishing.modules.youtube_module import YouTubeModule


class UploadWorker:
    def __init__(
        self,
        db_path: Path = db.DEFAULT_DB_PATH,
        max_attempts: int = 3,
        poll_interval_sec: float = 2.0,
    ) -> None:
        self.db_path = db_path
        self.max_attempts = max_attempts
        self.poll_interval_sec = poll_interval_sec
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.ig = InstagramModule()
        self.yt = YouTubeModule()

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True, name="publish-upload-worker")
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=5)

    def _loop(self) -> None:
        while not self._stop.is_set():
            queued = [j for j in db.list_jobs(self.db_path) if j["status"] == "queued"]
            for job in queued:
                if self._stop.is_set():
                    break
                self.process_job(job["id"])
            time.sleep(self.poll_interval_sec)

    def process_job(self, job_id: int) -> dict[str, Any]:
        with db.get_conn(self.db_path) as conn:
            job = dict(conn.execute("SELECT * FROM publish_jobs WHERE id=?", (job_id,)).fetchone())
            acct = dict(conn.execute("SELECT * FROM social_accounts WHERE id=?", (job["account_id"],)).fetchone())
        draft = db.get_draft(job["draft_id"], self.db_path)
        if not draft or not draft["user_approved"]:
            return db.update_job(
                job_id,
                self.db_path,
                status="failed",
                error_code="APPROVAL_REQUIRED",
                error_message="Publishing blocked: explicit user approval missing.",
            )

        attempts = job["attempts"] + 1
        db.update_job(job_id, self.db_path, status="uploading", attempts=attempts, progress_pct=10)

        def on_progress(pct: int, stage: str) -> None:
            st = "processing" if stage.startswith("processing") else ("published" if stage == "published" else "uploading")
            db.update_job(job_id, self.db_path, status=st, progress_pct=pct)

        try:
            if job["platform"] == "youtube":
                res = self.yt.upload_video(
                    channel_id=acct["external_id"],
                    video_path=Path(draft["video_path"]),
                    title=draft["title"],
                    description=draft["description"],
                    tags=draft["tags"],
                    privacy_status=draft["privacy_status"],
                    scheduled_at=draft["scheduled_at"],
                    thumbnail_path=Path(draft["cover_path"]) if draft.get("cover_path") else None,
                    on_progress=on_progress,
                )
                return db.update_job(
                    job_id,
                    self.db_path,
                    status="published",
                    progress_pct=100,
                    remote_video_id=res["video_id"],
                    published_url=res["published_url"],
                    error_code=None,
                    error_message=None,
                )

            raise RuntimeError(
                "Instagram Graph API requires a short-lived HTTPS video_url for container creation. "
                "Provide video_url in draft metadata before publishing."
            )
        except Exception as exc:
            err_msg = str(exc)
            next_status = "queued" if attempts < self.max_attempts and "APPROVAL" not in err_msg else "failed"
            db.log_audit("job_error", f"Job #{job_id} ({job['platform']}) error: {err_msg[:180]}", platform=job["platform"], job_id=job_id, db_path=self.db_path)
            return db.update_job(
                job_id,
                self.db_path,
                status=next_status,
                error_code=type(exc).__name__,
                error_message=err_msg[:400],
            )
