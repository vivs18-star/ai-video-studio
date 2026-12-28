---
name: audio-mastering
description: Clean voice recordings, reduce background noise, balance music under dialogue, and normalize loudness to -14 LUFS using FFmpeg and Python audio tools.
---

# Audio Mastering Skill

## Standard Targets
- **Social media loudness:** `-14 LUFS` integrated, `-1.5 dB` true peak, `LRA 11`.
- **Voice over music:** Keep background music **-18 dB to -24 dB** below spoken voice (duck during speech).
- **Zero clipping:** Confirm `max_volume <= -0.1 dB` via `scripts/qc_check.py`.

## Tools Available
- **Quick loudness normalization (FFmpeg EBU R128):**
  ```powershell
  .\.venv\Scripts\python.exe scripts\normalize_audio.py projects\cut.mp4 --out projects\norm.mp4 --lufs -14
  ```
- **Voice noise reduction (FFmpeg):** Apply `afftdn=nf=-25` + subtle `highpass=f=80` to cut fan/room rumble.
- **Deep AI/spectral cleanup (Python):** `noisereduce` + `soundfile` are installed in `.venv` for stubborn background noise.

## QC Checklist
- Listen for audio pops at trim points (use `0.15–0.3s` `acrossfade` / `afade` transitions).
- Verify lip/beat sync after any re-encode or speed change.
- Confirm exported stream is AAC stereo `48 kHz`, `192 kbps`.
