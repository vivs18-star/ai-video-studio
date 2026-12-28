---
name: auto-captions
description: Generate accurate local transcripts and word-level animated captions for Reels, Shorts, and YouTube videos using faster-whisper, ASS subtitles, and Remotion.
---

# Auto Captions Skill

## 1. Transcribe Locally
Run local Whisper (never uploads footage externally):
```powershell
.\.venv\Scripts\python.exe scripts\transcribe.py input\VIDEO.mp4 --model base
```
Outputs in `projects\`:
- `<stem>.srt` — standard uploadable subtitles
- `<stem>.vtt` — web subtitles
- `<stem>_transcript.json` — word-level start/end timestamps

## 2. Caption Design Rules
- Max **2 lines**, **3–6 words per beat** for fast vertical readability.
- High contrast: bold sans-serif white text, thick dark outline/shadow or translucent dark pill.
- Highlight 1 key power word per phrase in accent color (`#FFD938` Reels, `#FF4D4D` Shorts, `#38D9FF` YouTube).
- Verify spelling of names, Hindi/Hinglish terms, and acronyms before burning in.
- Keep captions strictly inside platform safe zones (never behind buttons or progress bars).

## 3. Render Options
- **Remotion (animated pop-in):** Use `remotion/src/components/AnimatedCaption.tsx` (or `@remotion/captions`).
- **FFmpeg (fast burn-in):** Pass `.ass` file to `scripts/render_video.py --ass projects\captions.ass`.
