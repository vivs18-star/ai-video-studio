"""InstagramModule: Official Instagram Graph API Reels publishing (container -> poll -> publish)."""
from __future__ import annotations

import time
from typing import Any, Callable

import requests

from publishing.modules.oauth_module import OAuthModule

GRAPH_BASE = "https://graph.facebook.com/v21.0"


class InstagramModule:
    def __init__(self, oauth: OAuthModule | None = None) -> None:
        self.oauth = oauth or OAuthModule()

    def _access_token(self, ig_user_id: str) -> str:
        tokens = self.oauth.get_tokens("instagram", ig_user_id)
        if not tokens or not tokens.get("access_token"):
            raise RuntimeError("Instagram account not connected or token expired. Reconnect via OAuth.")
        return tokens["access_token"]

    def create_reels_container(
        self,
        ig_user_id: str,
        video_url: str,
        caption: str,
        cover_url: str | None = None,
        share_to_feed: bool = True,
    ) -> str:
        """Create a Reels media container via official Instagram Graph API."""
        token = self._access_token(ig_user_id)
        payload: dict[str, Any] = {
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "share_to_feed": "true" if share_to_feed else "false",
            "access_token": token,
        }
        if cover_url:
            payload["cover_url"] = cover_url

        res = requests.post(f"{GRAPH_BASE}/{ig_user_id}/media", data=payload, timeout=30)
        res.raise_for_status()
        data = res.json()
        if "id" not in data:
            raise RuntimeError(f"Instagram container creation failed: {data}")
        return str(data["id"])

    def poll_container_status(
        self,
        ig_user_id: str,
        container_id: str,
        on_progress: Callable[[int, str], None] | None = None,
        timeout_sec: int = 300,
    ) -> str:
        token = self._access_token(ig_user_id)
        deadline = time.monotonic() + timeout_sec
        pct = 25
        while time.monotonic() < deadline:
            res = requests.get(
                f"{GRAPH_BASE}/{container_id}",
                params={"fields": "status_code,status", "access_token": token},
                timeout=20,
            )
            res.raise_for_status()
            code = res.json().get("status_code", "IN_PROGRESS")
            if code == "FINISHED":
                if on_progress:
                    on_progress(85, "processing_complete")
                return code
            if code in {"ERROR", "EXPIRED"}:
                raise RuntimeError(f"Instagram container failed with status: {code}")
            pct = min(80, pct + 10)
            if on_progress:
                on_progress(pct, f"processing:{code}")
            time.sleep(5)
        raise TimeoutError("Instagram Reel processing timed out before FINISHED.")

    def publish_container(self, ig_user_id: str, container_id: str) -> dict[str, Any]:
        token = self._access_token(ig_user_id)
        res = requests.post(
            f"{GRAPH_BASE}/{ig_user_id}/media_publish",
            data={"creation_id": container_id, "access_token": token},
            timeout=30,
        )
        res.raise_for_status()
        media_id = str(res.json()["id"])

        permalink_res = requests.get(
            f"{GRAPH_BASE}/{media_id}",
            params={"fields": "permalink", "access_token": token},
            timeout=20,
        )
        permalink = permalink_res.json().get("permalink") if permalink_res.ok else None
        return {"media_id": media_id, "published_url": permalink or f"https://www.instagram.com/"}
