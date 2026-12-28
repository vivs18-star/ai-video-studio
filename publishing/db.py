"""SQLite persistence layer for AI Video Studio publishing (no OAuth tokens stored here)."""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "publishing.db"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def get_conn(db_path: Path = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS social_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL CHECK(platform IN ('instagram', 'youtube')),
                external_id TEXT NOT NULL,
                handle TEXT NOT NULL,
                display_name TEXT NOT NULL,
                account_type TEXT DEFAULT 'unknown',
                status TEXT NOT NULL DEFAULT 'connected',
                token_expires_at TEXT,
                connected_at TEXT NOT NULL,
                UNIQUE(platform, external_id)
            );

            CREATE TABLE IF NOT EXISTS publish_drafts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_path TEXT NOT NULL,
                cover_path TEXT,
                qc_report_json TEXT,
                title TEXT NOT NULL DEFAULT '',
                caption TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL DEFAULT '',
                hashtags_json TEXT NOT NULL DEFAULT '[]',
                tags_json TEXT NOT NULL DEFAULT '[]',
                privacy_status TEXT NOT NULL DEFAULT 'public' CHECK(privacy_status IN ('public', 'unlisted', 'private')),
                scheduled_at TEXT,
                user_approved INTEGER NOT NULL DEFAULT 0,
                approved_at TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS publish_jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                draft_id INTEGER NOT NULL,
                account_id INTEGER NOT NULL,
                platform TEXT NOT NULL CHECK(platform IN ('instagram', 'youtube')),
                status TEXT NOT NULL DEFAULT 'queued',
                progress_pct INTEGER NOT NULL DEFAULT 0,
                attempts INTEGER NOT NULL DEFAULT 0,
                remote_container_id TEXT,
                remote_video_id TEXT,
                published_url TEXT,
                error_code TEXT,
                error_message TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (draft_id) REFERENCES publish_drafts(id),
                FOREIGN KEY (account_id) REFERENCES social_accounts(id)
            );

            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                platform TEXT,
                job_id INTEGER,
                summary TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


def log_audit(event_type: str, summary: str, platform: str | None = None, job_id: int | None = None, db_path: Path = DEFAULT_DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.execute(
            "INSERT INTO audit_logs (event_type, platform, job_id, summary, created_at) VALUES (?, ?, ?, ?, ?)",
            (event_type, platform, job_id, summary, utc_now()),
        )


def upsert_account(
    platform: str,
    external_id: str,
    handle: str,
    display_name: str,
    account_type: str = "unknown",
    token_expires_at: str | None = None,
    status: str = "connected",
    db_path: Path = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    now = utc_now()
    with get_conn(db_path) as conn:
        conn.execute(
            """
            INSERT INTO social_accounts (platform, external_id, handle, display_name, account_type, status, token_expires_at, connected_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(platform, external_id) DO UPDATE SET
                handle=excluded.handle,
                display_name=excluded.display_name,
                account_type=excluded.account_type,
                status=excluded.status,
                token_expires_at=excluded.token_expires_at
            """,
            (platform, external_id, handle, display_name, account_type, status, token_expires_at, now),
        )
        row = conn.execute(
            "SELECT * FROM social_accounts WHERE platform=? AND external_id=?",
            (platform, external_id),
        ).fetchone()
    return dict(row)


def list_accounts(platform: str | None = None, db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    with get_conn(db_path) as conn:
        if platform:
            rows = conn.execute("SELECT * FROM social_accounts WHERE platform=? ORDER BY id DESC", (platform,)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM social_accounts ORDER BY platform, id DESC").fetchall()
    return [dict(r) for r in rows]


def create_draft(data: dict[str, Any], db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any]:
    now = utc_now()
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO publish_drafts
                (video_path, cover_path, qc_report_json, title, caption, description, hashtags_json, tags_json, privacy_status, scheduled_at, user_approved, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
            """,
            (
                data["video_path"],
                data.get("cover_path"),
                json.dumps(data.get("qc_report")) if data.get("qc_report") else None,
                data.get("title", ""),
                data.get("caption", ""),
                data.get("description", ""),
                json.dumps(data.get("hashtags", [])),
                json.dumps(data.get("tags", [])),
                data.get("privacy_status", "public"),
                data.get("scheduled_at"),
                now,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM publish_drafts WHERE id=?", (cur.lastrowid,)).fetchone()
    return _deserialize_draft(dict(row))


def approve_draft(draft_id: int, db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any]:
    now = utc_now()
    with get_conn(db_path) as conn:
        conn.execute(
            "UPDATE publish_drafts SET user_approved=1, approved_at=?, updated_at=? WHERE id=?",
            (now, now, draft_id),
        )
        row = conn.execute("SELECT * FROM publish_drafts WHERE id=?", (draft_id,)).fetchone()
    if not row:
        raise ValueError(f"Draft not found: {draft_id}")
    log_audit("draft_approved", f"User explicitly approved draft #{draft_id}", db_path=db_path)
    return _deserialize_draft(dict(row))


def get_draft(draft_id: int, db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any] | None:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT * FROM publish_drafts WHERE id=?", (draft_id,)).fetchone()
    return _deserialize_draft(dict(row)) if row else None


def _deserialize_draft(row: dict[str, Any]) -> dict[str, Any]:
    row["hashtags"] = json.loads(row.pop("hashtags_json", "[]") or "[]")
    row["tags"] = json.loads(row.pop("tags_json", "[]") or "[]")
    row["qc_report"] = json.loads(row.pop("qc_report_json", "null") or "null")
    row["user_approved"] = bool(row["user_approved"])
    return row


def create_job(draft_id: int, account_id: int, platform: str, db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any]:
    now = utc_now()
    with get_conn(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO publish_jobs (draft_id, account_id, platform, status, progress_pct, attempts, created_at, updated_at)
            VALUES (?, ?, ?, 'queued', 0, 0, ?, ?)
            """,
            (draft_id, account_id, platform, now, now),
        )
        row = conn.execute("SELECT * FROM publish_jobs WHERE id=?", (cur.lastrowid,)).fetchone()
    log_audit("job_queued", f"Queued {platform} publish job #{row['id']} for draft #{draft_id}", platform=platform, job_id=row["id"], db_path=db_path)
    return dict(row)


def update_job(job_id: int, db_path: Path = DEFAULT_DB_PATH, **fields: Any) -> dict[str, Any]:
    fields["updated_at"] = utc_now()
    cols = ", ".join(f"{k}=?" for k in fields)
    vals = list(fields.values()) + [job_id]
    with get_conn(db_path) as conn:
        conn.execute(f"UPDATE publish_jobs SET {cols} WHERE id=?", vals)
        row = conn.execute("SELECT * FROM publish_jobs WHERE id=?", (job_id,)).fetchone()
    return dict(row)


def list_jobs(db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT * FROM publish_jobs ORDER BY id DESC LIMIT 100").fetchall()
    return [dict(r) for r in rows]
