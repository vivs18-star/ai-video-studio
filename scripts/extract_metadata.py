"""Extract FFprobe JSON metadata and optional contact-sheet thumbnails (read-only on source)."""
import argparse
import json
import subprocess
from pathlib import Path


def extract_metadata(input_path: Path, out_json: Path, contact_sheet: Path | None = None) -> dict:
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(input_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)

    video_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    audio_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = data.get("format", {})

    summary = {
        "file": str(input_path),
        "size_mb": round(int(fmt.get("size", 0)) / (1024 * 1024), 2),
        "duration_sec": round(float(fmt.get("duration", 0)), 3),
        "bitrate_kbps": round(int(fmt.get("bit_rate", 0)) / 1000, 1),
        "video": {
            "codec": video_stream.get("codec_name"),
            "width": video_stream.get("width"),
            "height": video_stream.get("height"),
            "r_frame_rate": video_stream.get("r_frame_rate"),
            "pix_fmt": video_stream.get("pix_fmt"),
            "side_data_list": video_stream.get("side_data_list", []),
        },
        "audio": {
            "codec": audio_stream.get("codec_name"),
            "sample_rate": audio_stream.get("sample_rate"),
            "channels": audio_stream.get("channels"),
        },
        "raw": data,
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    if contact_sheet:
        duration = max(float(fmt.get("duration", 1)), 1.0)
        fps = max(12.0 / duration, 0.1)
        contact_sheet.parent.mkdir(parents=True, exist_ok=True)
        thumb_cmd = [
            "ffmpeg", "-y", "-i", str(input_path),
            "-vf", f"fps={fps:.4f},scale=320:-1,tile=4x3",
            "-frames:v", "1",
            str(contact_sheet),
        ]
        subprocess.run(thumb_cmd, capture_output=True, check=True)

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract FFprobe metadata and contact sheet.")
    parser.add_argument("input", type=Path, help="Input video file")
    parser.add_argument("--out", type=Path, default=None, help="Output JSON path")
    parser.add_argument("--sheet", type=Path, default=None, help="Optional contact sheet PNG/JPG path")
    args = parser.parse_args()

    out = args.out or Path("projects") / f"{args.input.stem}_metadata.json"
    summary = extract_metadata(args.input, out, args.sheet)
    print(f"Saved metadata to {out} ({summary['duration_sec']}s, {summary['size_mb']} MB)")


if __name__ == "__main__":
    main()
