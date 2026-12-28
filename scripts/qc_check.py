"""Automated Quality Control check for rendered videos (dimensions, codec, black frames, clipping)."""
import argparse
import json
import re
import subprocess
from pathlib import Path


def run_qc(video_path: Path, expected_w: int, expected_h: int, report_path: Path) -> dict:
    probe = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(video_path)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(probe.stdout)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = info.get("format", {})

    black_res = subprocess.run(
        ["ffmpeg", "-i", str(video_path), "-vf", "blackdetect=d=0.5:pix_th=0.10", "-an", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    black_events = re.findall(r"black_start:([0-9.]+).*?black_end:([0-9.]+).*?black_duration:([0-9.]+)", black_res.stderr)

    vol_res = subprocess.run(
        ["ffmpeg", "-i", str(video_path), "-af", "volumedetect", "-vn", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    max_vol_m = re.search(r"max_volume:\s*(-?[0-9.]+)\s*dB", vol_res.stderr)
    mean_vol_m = re.search(r"mean_volume:\s*(-?[0-9.]+)\s*dB", vol_res.stderr)
    max_vol = float(max_vol_m.group(1)) if max_vol_m else None
    mean_vol = float(mean_vol_m.group(1)) if mean_vol_m else None

    width, height = int(v.get("width", 0)), int(v.get("height", 0))
    duration = float(fmt.get("duration", 0))
    size_mb = round(int(fmt.get("size", 0)) / (1024 * 1024), 2)

    checks = {
        "file_exists_nonempty": video_path.exists() and size_mb > 0,
        "dimensions_match": (width == expected_w and height == expected_h),
        "video_codec_h264": v.get("codec_name") == "h264",
        "has_audio_stream": bool(a),
        "no_extended_black_frames": len(black_events) == 0,
        "no_audio_clipping": (max_vol is not None and max_vol <= -0.1) if a else True,
    }
    passed = all(checks.values())

    report = {
        "file": str(video_path),
        "passed": passed,
        "size_mb": size_mb,
        "duration_sec": round(duration, 3),
        "width": width,
        "height": height,
        "fps": v.get("r_frame_rate"),
        "video_codec": v.get("codec_name"),
        "audio_codec": a.get("codec_name"),
        "mean_volume_db": mean_vol,
        "max_volume_db": max_vol,
        "black_frames": [{"start": float(s), "end": float(e), "duration": float(d)} for s, e, d in black_events],
        "checks": checks,
    }

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run automated QC checks on a rendered video.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    out = args.out or Path("projects") / f"{args.video.stem}_qc.json"
    report = run_qc(args.video, args.width, args.height, out)
    status = "PASS" if report["passed"] else "WARN"
    print(f"[{status}] {args.video.name}: {report['width']}x{report['height']} {report['duration_sec']}s {report['size_mb']}MB -> {out}")
    for k, ok in report["checks"].items():
        print(f"  - {k}: {'OK' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()
