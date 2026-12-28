"""Smoke tests for AI Video Studio publishing modules (no real uploads, no network calls)."""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from publishing import db
from publishing.api.server import app
from publishing.modules.publishing_module import PublishingModule
from publishing.modules.social_account_module import SocialAccountModule
from publishing.modules.video_export_module import VideoExportModule

with tempfile.TemporaryDirectory() as tmp:
    test_db = Path(tmp) / "test.db"
    db.init_db(test_db)

    # 1. Personal Instagram account rejected
    acct_mod = SocialAccountModule(db_path=test_db)
    try:
        acct_mod.register_account("instagram", "123", "@test", "Test", "personal")
        raise AssertionError("Personal Instagram account should be rejected")
    except ValueError as e:
        assert "Professional" in str(e)

    # 2. Safe account metadata has no token keys
    yt_acct = acct_mod.register_account("youtube", "UC123", "@vivs-1892", "Vivek Parekh", "channel")
    assert "token" not in yt_acct and "access_token" not in yt_acct

    # 3. Video validation on real output/ReelFinal_Edit.mp4
    exporter = VideoExportModule()
    reel = ROOT / "output" / "ReelFinal_Edit.mp4"
    ig_val = exporter.validate_for_platform(reel, "instagram", report_dir=Path(tmp))
    yt_val = exporter.validate_for_platform(reel, "youtube", report_dir=Path(tmp))
    assert ig_val["eligible"], f"IG validation failed: {ig_val}"
    assert yt_val["eligible"], f"YT validation failed: {yt_val}"

    # 4. Explicit approval gate blocks unapproved publish
    pub = PublishingModule(exporter=exporter, db_path=test_db)
    draft_res = pub.prepare_draft(
        {
            "video_path": str(reel),
            "title": "Test Draft",
            "caption": "Test Caption",
            "description": "Test Desc",
            "privacy_status": "private",
        },
        ["youtube", "instagram"],
    )
    draft_id = draft_res["draft"]["id"]
    try:
        pub.approve_and_queue(draft_id, [yt_acct["id"]], explicit_confirm=False)
        raise AssertionError("Unapproved publish should be blocked")
    except PermissionError:
        pass

    # 5. Approved draft queues cleanly
    jobs = pub.approve_and_queue(draft_id, [yt_acct["id"]], explicit_confirm=True)
    assert len(jobs) == 1 and jobs[0]["status"] == "queued"

    # 6. FastAPI routes present
    paths = {r.path for r in app.routes}
    for expected in ["/", "/api/health", "/api/accounts", "/api/videos", "/api/drafts", "/api/publish/confirm", "/api/jobs"]:
        assert expected in paths, f"Missing route: {expected}"

print("ALL_PUBLISHING_SMOKE_TESTS_PASSED")
