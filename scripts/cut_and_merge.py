"""Non-destructive FFmpeg cut-and-merge helper using a JSON segment list."""
import argparse
import json
import subprocess
from pathlib import Path


def cut_and_merge(input_path: Path, segments: list[tuple[float, float]], out_path: Path, transition_sec: float = 0.0) -> None:
    if not segments:
        raise ValueError("No segments provided.")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    filters = []
    v_labels = []
    a_labels = []

    for i, (start, end) in enumerate(segments):
        filters.append(f"[0:v]trim=start={start}:end={end},setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
        filters.append(f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS,aresample=48000[a{i}]")
        v_labels.append(f"[v{i}]")
        a_labels.append(f"[a{i}]")

    if len(segments) == 1:
        map_v, map_a = "[v0]", "[a0]"
    elif transition_sec > 0:
        cur_v, cur_a = v_labels[0], a_labels[0]
        cum = segments[0][1] - segments[0][0]
        for i in range(1, len(segments)):
            offset = max(0.0, cum - transition_sec)
            nv, na = f"[vx{i}]", f"[ax{i}]"
            filters.append(f"{cur_v}{v_labels[i]}xfade=transition=fade:duration={transition_sec}:offset={offset:.3f}{nv}")
            filters.append(f"{cur_a}{a_labels[i]}acrossfade=d={transition_sec}:c1=tri:c2=tri{na}")
            cur_v, cur_a = nv, na
            cum = offset + (segments[i][1] - segments[i][0])
        map_v, map_a = cur_v, cur_a
    else:
        interleaved = "".join(f"{v}{a}" for v, a in zip(v_labels, a_labels))
        filters.append(f"{interleaved}concat=n={len(segments)}:v=1:a=1[vout][aout]")
        map_v, map_a = "[vout]", "[aout]"

    cmd = [
        "ffmpeg", "-y", "-i", str(input_path),
        "-filter_complex", ";".join(filters),
        "-map", map_v, "-map", map_a,
        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)
    print(f"Saved cut/merged video -> {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Cut and merge segments non-destructively.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--segments-json", type=Path, required=True, help="JSON with [[start, end], ...] or {keep_segments:[...]}")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--transition", type=float, default=0.0, help="Optional crossfade duration in seconds")
    args = parser.parse_args()

    raw = json.loads(args.segments_json.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and "keep_segments" in raw:
        segs = [(float(s["start_sec"]), float(s["end_sec"])) for s in raw["keep_segments"]]
    else:
        segs = [(float(s[0]), float(s[1])) for s in raw]
    cut_and_merge(args.input, segs, args.out, args.transition)


if __name__ == "__main__":
    main()
