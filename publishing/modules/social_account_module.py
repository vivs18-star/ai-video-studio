"""SocialAccountModule: Account/channel discovery, selection, validation, and safe non-secret views."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from publishing import db
from publishing.modules.oauth_module import OAuthModule


class SocialAccountModule:
    def __init__(self, oauth: OAuthModule | None = None, db_path: Path = db.DEFAULT_DB_PATH) -> None:
        self.oauth = oauth or OAuthModule()
        self.db_path = db_path

    def register_account(
        self,
        platform: str,
        external_id: str,
        handle: str,
        display_name: str,
        account_type: str,
        tokens: dict[str, Any] | None = None,
        token_expires_at: str | None = None,
    ) -> dict[str, Any]:
        if platform == "instagram" and account_type.lower() == "personal":
            raise ValueError(
                "Instagram Personal accounts cannot publish via the official Instagram Graph API. "
                "Switch to a Professional (Creator or Business) account linked to a Facebook Page."
            )
        if tokens:
            self.oauth.store_tokens(platform, external_id, tokens)
        acct = db.upsert_account(
            platform=platform,
            external_id=external_id,
            handle=handle,
            display_name=display_name,
            account_type=account_type,
            token_expires_at=token_expires_at,
            status="connected",
            db_path=self.db_path,
        )
        db.log_audit("account_connected", f"Connected {platform} account {handle}", platform=platform, db_path=self.db_path)
        return acct

    def list_connected(self, platform: str | None = None) -> list[dict[str, Any]]:
        """Return safe account metadata ONLY — never includes OAuth tokens."""
        return db.list_accounts(platform=platform, db_path=self.db_path)

    def disconnect_account(self, account_id: int) -> dict[str, Any]:
        with db.get_conn(self.db_path) as conn:
            row = conn.execute("SELECT * FROM social_accounts WHERE id=?", (account_id,)).fetchone()
            if not row:
                raise ValueError(f"Account not found: {account_id}")
            self.oauth.disconnect(row["platform"], row["external_id"])
            conn.execute("UPDATE social_accounts SET status='disconnected' WHERE id=?", (account_id,))
            updated = conn.execute("SELECT * FROM social_accounts WHERE id=?", (account_id,)).fetchone()
        db.log_audit("account_disconnected", f"Disconnected {row['platform']} account {row['handle']}", platform=row["platform"], db_path=self.db_path)
        return dict(updated)
