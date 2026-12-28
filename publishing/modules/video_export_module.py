"""VideoExportModule: Pre-publish validation wrapping scripts/qc_check.py and platform eligibility rules."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

STUDIO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = STUDIO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from qc_check import run_qc  # noqa: E402

PLATFORM_LIMITS = {
    "instagram": {
        "width": 1080,
        "height": 1920,
        "max_duration_sec": 90.0,
        "max_size_mb": 100.0,
        "allowed_ext": {".mp4", ".mov"},
    },
    "youtube": {
        "width": 1080,
        "height": 1920,
        "max_duration_sec": 180.0,
        "max_size_mb": 256.0,
        "allowed_ext": {".mp4", ".mov", ".mkv"},
    },
}


class VideoExportModule:
    def validate_for_platform(self, video_path: Path, platform: str, report_dir: Path | None = None) -> dict[str, Any]:
        if platform not in PLATFORM_LIMITS:
            raise ValueError(f"Unsupported platform: {platform}")
        limits = PLATFORM_LIMITS[platform]
        report_dir = report_dir or (STUDIO_ROOT / "projects")
        report_path = report_dir / f"{video_path.stem}_{platform}_qc.json"

        qc = run_qc(video_path, limits["width"], limits["height"], report_path)
        errors: list[str] = []
        warnings: list[str] = []

        if video_path.suffix.lower() not in limits["allowed_ext"]:
            errors.append(f"Unsupported file format '{video_path.suffix}'. Allowed: {sorted(limits['allowed_ext'])}")
        if qc["size_mb"] > limits["max_size_mb"]:
            errors.append(f"File size {qc['size_mb']} MB exceeds {platform} limit ({limits['max_size_mb']} MB).")
        if qc["duration_sec"] > limits["max_duration_sec"]:
            warnings.append(f"Duration {qc['duration_sec']}s exceeds typical {platform} Short/Reel target ({limits['max_duration_sec']}s).")
        if not qc["checks"]["video_codec_h264"]:
            errors.append("Video codec must be H.264 for reliable publishing.")
        if not qc["checks"]["dimensions_match"]:
            warnings.append(f"Dimensions {qc['width']}x{qc['height']} differ from recommended {limits['width']}x{limits['height']}.")
        if not qc["checks"]["has_audio_stream"]:
            warnings.append("No audio stream detected.")

        return {
            "platform": platform,
            "eligible": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "qc": qc,
        }
