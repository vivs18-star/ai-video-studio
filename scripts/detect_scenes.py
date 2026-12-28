"""Detect scene boundaries in a video and export cut timestamps to JSON."""
import argparse
import json
from pathlib import Path

from scenedetect import ContentDetector, detect


def detect_scenes(input_path: Path, threshold: float, out_json: Path) -> list[dict]:
    scene_list = detect(str(input_path), ContentDetector(threshold=threshold))
    scenes = [
        {
            "index": i + 1,
            "start_sec": round(start.get_seconds(), 3),
            "end_sec": round(end.get_seconds(), 3),
            "duration_sec": round(end.get_seconds() - start.get_seconds(), 3),
            "start_tc": start.get_timecode(),
            "end_tc": end.get_timecode(),
        }
        for i, (start, end) in enumerate(scene_list)
    ]
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps({"file": str(input_path), "threshold": threshold, "scenes": scenes}, indent=2), encoding="utf-8")
    return scenes


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect scenes using PySceneDetect.")
    parser.add_argument("input", type=Path, help="Input video file")
    parser.add_argument("--threshold", type=float, default=27.0, help="ContentDetector threshold")
    parser.add_argument("--out", type=Path, default=None, help="Output JSON path")
    args = parser.parse_args()

    out = args.out or Path("projects") / f"{args.input.stem}_scenes.json"
    scenes = detect_scenes(args.input, args.threshold, out)
    print(f"Detected {len(scenes)} scenes -> {out}")


if __name__ == "__main__":
    main()
