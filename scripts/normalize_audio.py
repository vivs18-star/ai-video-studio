"""Normalize audio loudness to social media standard (-14 LUFS) using FFmpeg EBU R128 loudnorm."""
import argparse
import subprocess
from pathlib import Path


def normalize_audio(input_path: Path, out_path: Path, target_lufs: float = -14.0, true_peak: float = -1.5, lra: float = 11.0) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-i", str(input_path),
        "-c:v", "copy",
        "-af", f"loudnorm=I={target_lufs}:TP={true_peak}:LRA={lra}",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)
    print(f"Normalized audio ({target_lufs} LUFS) -> {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Normalize video/audio loudness via FFmpeg loudnorm.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--lufs", type=float, default=-14.0)
    parser.add_argument("--tp", type=float, default=-1.5)
    args = parser.parse_args()
    normalize_audio(args.input, args.out, args.lufs, args.tp)


if __name__ == "__main__":
    main()
