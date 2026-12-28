"""PublishingModule: Metadata drafting, QC validation, explicit user approval gate, and job queueing."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from publishing import db
from publishing.modules.video_export_module import VideoExportModule


class PublishingModule:
    def __init__(self, exporter: VideoExportModule | None = None, db_path: Path = db.DEFAULT_DB_PATH) -> None:
        self.exporter = exporter or VideoExportModule()
        self.db_path = db_path

    @staticmethod
    def generate_metadata(topic: str, platform: str, handle: str = "") -> dict[str, Any]:
        topic = topic.strip() or "New Edit"
        if platform == "instagram":
            hashtags = ["#reelsindia", "#explore", "#relatable", "#viral", "#edit"]
            return {
                "caption": f"{topic}\n\n{' '.join(hashtags)}",
                "hashtags": hashtags,
            }
        tags = ["shorts", "viral", "edit", topic.lower()[:30]]
        hashtags = ["#shorts", "#viral", "#trending"]
        return {
            "title": f"{topic} {' '.join(hashtags)}"[:100],
            "description": f"{topic}\n\nFollow {handle} for more!\n\n{' '.join(hashtags)}",
            "tags": tags,
            "hashtags": hashtags,
        }

    def prepare_draft(self, payload: dict[str, Any], platforms: list[str]) -> dict[str, Any]:
        video_path = Path(payload["video_path"])
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        qc_by_platform = {p: self.exporter.validate_for_platform(video_path, p) for p in platforms}
        draft = db.create_draft({**payload, "qc_report": qc_by_platform}, db_path=self.db_path)
        return {"draft": draft, "validation": qc_by_platform}

    def approve_and_queue(self, draft_id: int, account_ids: list[int], explicit_confirm: bool) -> list[dict[str, Any]]:
        if not explicit_confirm:
            raise PermissionError("Explicit user confirmation is required before publishing.")
        draft = db.approve_draft(draft_id, db_path=self.db_path)

        qc = draft.get("qc_report") or {}
        accounts = {a["id"]: a for a in db.list_accounts(db_path=self.db_path)}
        jobs = []
        for aid in account_ids:
            acct = accounts.get(aid)
            if not acct:
                raise ValueError(f"Connected account not found: {aid}")
            platform = acct["platform"]
            if platform in qc and not qc[platform].get("eligible", True):
                raise ValueError(f"Draft failed {platform} validation: {qc[platform].get('errors')}")
            jobs.append(db.create_job(draft_id=draft_id, account_id=aid, platform=platform, db_path=self.db_path))
        return jobs
