"""OAuthModule: Secure Meta & Google OAuth 2.0 helper storing tokens ONLY in OS keyring."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode

import keyring
import requests

KEYRING_SERVICE = "ai-video-studio-oauth"

META_SCOPES = ["instagram_basic", "instagram_content_publish", "pages_show_list"]
GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]


@dataclass
class OAuthConfig:
    meta_app_id: str = os.getenv("META_APP_ID", "")
    meta_app_secret: str = os.getenv("META_APP_SECRET", "")
    meta_redirect_uri: str = os.getenv("META_REDIRECT_URI", "http://127.0.0.1:8765/oauth/meta/callback")
    google_client_id: str = os.getenv("GOOGLE_CLIENT_ID", "")
    google_client_secret: str = os.getenv("GOOGLE_CLIENT_SECRET", "")
    google_redirect_uri: str = os.getenv("GOOGLE_REDIRECT_URI", "http://127.0.0.1:8765/oauth/google/callback")


class OAuthModule:
    def __init__(self, config: OAuthConfig | None = None) -> None:
        self.config = config or OAuthConfig()

    @staticmethod
    def _key(platform: str, external_id: str) -> str:
        return f"{platform}:{external_id}"

    def store_tokens(self, platform: str, external_id: str, tokens: dict[str, Any]) -> None:
        """Persist OAuth tokens exclusively in Windows Credential Manager via keyring."""
        keyring.set_password(KEYRING_SERVICE, self._key(platform, external_id), json.dumps(tokens))

    def get_tokens(self, platform: str, external_id: str) -> dict[str, Any] | None:
        raw = keyring.get_password(KEYRING_SERVICE, self._key(platform, external_id))
        return json.loads(raw) if raw else None

    def delete_tokens(self, platform: str, external_id: str) -> None:
        try:
            keyring.delete_password(KEYRING_SERVICE, self._key(platform, external_id))
        except keyring.errors.PasswordDeleteError:
            pass

    def build_meta_auth_url(self, state: str) -> str:
        if not self.config.meta_app_id:
            raise ValueError("META_APP_ID is not configured in .env")
        params = {
            "client_id": self.config.meta_app_id,
            "redirect_uri": self.config.meta_redirect_uri,
            "scope": ",".join(META_SCOPES),
            "response_type": "code",
            "state": state,
        }
        return f"https://www.facebook.com/v21.0/dialog/oauth?{urlencode(params)}"

    def build_google_auth_url(self, state: str) -> str:
        if not self.config.google_client_id:
            raise ValueError("GOOGLE_CLIENT_ID is not configured in .env")
        params = {
            "client_id": self.config.google_client_id,
            "redirect_uri": self.config.google_redirect_uri,
            "scope": " ".join(GOOGLE_SCOPES),
            "response_type": "code",
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        }
        return f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"

    def exchange_meta_code(self, code: str) -> dict[str, Any]:
        res = requests.get(
            "https://graph.facebook.com/v21.0/oauth/access_token",
            params={
                "client_id": self.config.meta_app_id,
                "client_secret": self.config.meta_app_secret,
                "redirect_uri": self.config.meta_redirect_uri,
                "code": code,
            },
            timeout=20,
        )
        res.raise_for_status()
        return res.json()

    def exchange_google_code(self, code: str) -> dict[str, Any]:
        res = requests.post(
            "https://oauth2.googleapis.com/token",
            data={
                "client_id": self.config.google_client_id,
                "client_secret": self.config.google_client_secret,
                "redirect_uri": self.config.google_redirect_uri,
                "code": code,
                "grant_type": "authorization_code",
            },
            timeout=20,
        )
        res.raise_for_status()
        return res.json()

    def refresh_google_token(self, external_id: str) -> dict[str, Any]:
        tokens = self.get_tokens("youtube", external_id)
        if not tokens or not tokens.get("refresh_token"):
            raise RuntimeError("No refresh token found for YouTube account. Reconnect required.")
        res = requests.post(
            "https://oauth2.googleapis.com/token",
            data={
                "client_id": self.config.google_client_id,
                "client_secret": self.config.google_client_secret,
                "refresh_token": tokens["refresh_token"],
                "grant_type": "refresh_token",
            },
            timeout=20,
        )
        res.raise_for_status()
        merged = {**tokens, **res.json()}
        self.store_tokens("youtube", external_id, merged)
        return merged

    def disconnect(self, platform: str, external_id: str) -> None:
        self.delete_tokens(platform, external_id)
