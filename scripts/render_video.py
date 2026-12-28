"""Unified configurable FFmpeg renderer using config/render-presets.json."""
import argparse
import json
import subprocess
from pathlib import Path


def render(input_path: Path, out_path: Path, preset_name: str, preset_file: Path, ass_path: Path | None = None, grade: str | None = None) -> None:
    presets = json.loads(preset_file.read_text(encoding="utf-8"))
    if preset_name not in presets:
        raise ValueError(f"Unknown preset '{preset_name}'. Options: {', '.join(presets)}")
    p = presets[preset_name]

    w, h = p["width"], p["height"]
    vf_parts = [
        f"scale={w}:{h}:force_original_aspect_ratio=increase",
        f"crop={w}:{h}",
        f"fps={p['fps']}",
    ]
    if grade:
        vf_parts.append(grade)
    if ass_path:
        escaped = str(ass_path.resolve()).replace("\\", "/").replace(":", "\\:")
        vf_parts.append(f"ass='{escaped}'")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-i", str(input_path),
        "-vf", ",".join(vf_parts),
        "-af", f"loudnorm=I={p['targetLufs']}:TP={p['truePeak']}:LRA=11",
        "-c:v", p["videoCodec"],
        "-preset", p["preset"],
        "-crf", str(p["crf"]),
        "-pix_fmt", p["pixFmt"],
        "-c:a", p["audioCodec"],
        "-b:a", p["audioBitrate"],
        "-ar", str(p["audioSampleRate"]),
        "-movflags", "+faststart",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)
    print(f"Rendered '{preset_name}' -> {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render video using a preset from render-presets.json.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--preset", default="instagram_reel", choices=["instagram_reel", "youtube_short", "youtube_longform"])
    parser.add_argument("--presets-file", type=Path, default=Path("config/render-presets.json"))
    parser.add_argument("--ass", type=Path, default=None, help="Optional ASS subtitle file to burn in")
    parser.add_argument("--grade", default=None, help="Optional FFmpeg video filter grade string")
    args = parser.parse_args()
    render(args.input, args.out, args.preset, args.presets_file, args.ass, args.grade)


if __name__ == "__main__":
    main()
