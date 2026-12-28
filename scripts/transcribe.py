"""Local speech transcription using faster-whisper (exports .srt, .vtt, and word-level .json)."""
import argparse
import json
from pathlib import Path

from faster_whisper import WhisperModel


def fmt_ts(seconds: float, comma: bool = True) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    sep = "," if comma else "."
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def transcribe_file(input_path: Path, model_size: str, language: str | None, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments_gen, info = model.transcribe(
        str(input_path),
        language=language,
        word_timestamps=True,
        vad_filter=True,
    )

    segments = []
    srt_lines = []
    vtt_lines = ["WEBVTT", ""]

    for i, seg in enumerate(segments_gen, start=1):
        text = seg.text.strip()
        words = [
            {"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
            for w in (seg.words or [])
        ]
        segments.append({"id": i, "start": round(seg.start, 3), "end": round(seg.end, 3), "text": text, "words": words})
        srt_lines.extend([str(i), f"{fmt_ts(seg.start, True)} --> {fmt_ts(seg.end, True)}", text, ""])
        vtt_lines.extend([f"{fmt_ts(seg.start, False)} --> {fmt_ts(seg.end, False)}", text, ""])

    stem = input_path.stem
    (out_dir / f"{stem}.srt").write_text("\n".join(srt_lines), encoding="utf-8")
    (out_dir / f"{stem}.vtt").write_text("\n".join(vtt_lines), encoding="utf-8")
    (out_dir / f"{stem}_transcript.json").write_text(
        json.dumps({"language": info.language, "duration_sec": round(info.duration, 3), "segments": segments}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Transcribed {len(segments)} segments ({info.language}) -> {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Transcribe audio/video locally with faster-whisper.")
    parser.add_argument("input", type=Path, help="Input media file")
    parser.add_argument("--model", default="base", help="Whisper model size (tiny, base, small, medium)")
    parser.add_argument("--language", default=None, help="Optional language code (e.g. en, hi)")
    parser.add_argument("--out-dir", type=Path, default=Path("projects"), help="Output directory")
    args = parser.parse_args()

    transcribe_file(args.input, args.model, args.language, args.out_dir)


if __name__ == "__main__":
    main()
