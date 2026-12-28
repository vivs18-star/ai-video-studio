"""Detect silent intervals via FFmpeg silencedetect and compute keep segments."""
import argparse
import json
import re
import subprocess
from pathlib import Path


def get_duration(input_path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(input_path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def detect_silence(input_path: Path, noise_db: str, min_duration: float, out_json: Path) -> dict:
    cmd = [
        "ffmpeg", "-i", str(input_path),
        "-af", f"silencedetect=noise={noise_db}:d={min_duration}",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    log = res.stderr

    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", log)]
    duration = get_duration(input_path)

    silences = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else duration
        silences.append({"start_sec": round(s, 3), "end_sec": round(e, 3), "duration_sec": round(e - s, 3)})

    keep_segments = []
    cursor = 0.0
    for seg in silences:
        if seg["start_sec"] > cursor:
            keep_segments.append({"start_sec": round(cursor, 3), "end_sec": seg["start_sec"]})
        cursor = max(cursor, seg["end_sec"])
    if cursor < duration:
        keep_segments.append({"start_sec": round(cursor, 3), "end_sec": round(duration, 3)})

    result = {
        "file": str(input_path),
        "duration_sec": round(duration, 3),
        "noise_db": noise_db,
        "min_duration_sec": min_duration,
        "silences": silences,
        "keep_segments": keep_segments,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect silence in video/audio using FFmpeg.")
    parser.add_argument("input", type=Path, help="Input media file")
    parser.add_argument("--noise", default="-32dB", help="Silence threshold (default: -32dB)")
    parser.add_argument("--min-duration", type=float, default=0.5, help="Minimum silence duration (s)")
    parser.add_argument("--out", type=Path, default=None, help="Output JSON path")
    args = parser.parse_args()

    out = args.out or Path("projects") / f"{args.input.stem}_silence.json"
    result = detect_silence(args.input, args.noise, args.min_duration, out)
    print(f"Found {len(result['silences'])} silent gaps, {len(result['keep_segments'])} keep segments -> {out}")


if __name__ == "__main__":
    main()
