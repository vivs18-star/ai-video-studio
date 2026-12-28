"""YouTubeModule: Official YouTube Data API v3 resumable upload, thumbnail, privacy & scheduling.

Note: YouTube Shorts do NOT have a separate upload API. Upload vertical 9:16 videos through
youtube.videos.insert and YouTube automatically classifies eligible videos as Shorts.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from publishing.modules.oauth_module import OAuthModule


class YouTubeModule:
    def __init__(self, oauth: OAuthModule | None = None) -> None:
        self.oauth = oauth or OAuthModule()

    def _build_client(self, channel_id: str):
        tokens = self.oauth.get_tokens("youtube", channel_id)
        if not tokens:
            raise RuntimeError("YouTube channel not connected. Complete OAuth first.")
        creds = Credentials(
            token=tokens.get("access_token"),
            refresh_token=tokens.get("refresh_token"),
            token_uri="https://oauth2.googleapis.com/token",
            client_id=self.oauth.config.google_client_id,
            client_secret=self.oauth.config.google_client_secret,
        )
        return build("youtube", "v3", credentials=creds, cache_discovery=False)

    def upload_video(
        self,
        channel_id: str,
        video_path: Path,
        title: str,
        description: str,
        tags: list[str],
        privacy_status: str = "private",
        scheduled_at: str | None = None,
        thumbnail_path: Path | None = None,
        on_progress: Callable[[int, str], None] | None = None,
    ) -> dict[str, Any]:
        youtube = self._build_client(channel_id)
        status_body: dict[str, Any] = {
            "privacyStatus": "private" if scheduled_at else privacy_status,
            "selfDeclaredMadeForKids": False,
        }
        if scheduled_at:
            status_body["publishAt"] = scheduled_at

        body = {
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "tags": tags,
                "categoryId": "22",
            },
            "status": status_body,
        }

        media = MediaFileUpload(str(video_path), chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
        req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

        response = None
        while response is None:
            status, response = req.next_chunk()
            if status and on_progress:
                on_progress(int(status.progress() * 85), "uploading")

        video_id = str(response["id"])
        if thumbnail_path and thumbnail_path.exists():
            try:
                youtube.thumbnails().set(
                    videoId=video_id,
                    media_body=MediaFileUpload(str(thumbnail_path), mimetype="image/jpeg"),
                ).execute()
            except Exception:
                pass  # Custom thumbnail eligibility varies by channel verification status

        if on_progress:
            on_progress(100, "published")

        return {
            "video_id": video_id,
            "published_url": f"https://youtube.com/shorts/{video_id}",
            "privacy_status": status_body["privacyStatus"],
        }
