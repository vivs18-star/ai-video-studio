---
name: thumbnail-designer
description: Design bold, high-CTR thumbnails for YouTube long-form videos (1280x720) and vertical covers for Reels/Shorts (1080x1920) using Pillow and FFmpeg frame extraction.
---

# Thumbnail Designer Skill

## High-CTR Design Rules
- **2–4 words maximum** — let the title provide the extra context.
- **One clear focal subject** (expressive face, hero silhouette, or high-contrast scene).
- **Strong contrast & readability at tiny mobile size** (dark gradient backdrop behind bright bold text).
- Keep bottom-right corner clear on YouTube thumbnails (occupied by the duration timestamp).

## Tooling
Use the local generator script (`Pillow` installed in `.venv`):
```powershell
.\.venv\Scripts\python.exe scripts\make_thumbnail.py --bg assets\images\frame.jpg --text "DOOM BEGINS" --out output\thumb.jpg
```
- **YouTube Long-Form:** `1280x720` (16:9, JPG < 2 MB)
- **Shorts/Reels Cover:** Pass `--width 1080 --height 1920`

## Verification
Inspect the generated thumbnail image at small size before uploading to confirm zero text clipping, balanced padding, and strong focal contrast.
