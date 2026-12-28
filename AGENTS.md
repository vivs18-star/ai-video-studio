# AI Video Studio — Workspace Rules & Usage Guide (`@vivs-1892` / `@vivs18_`)

## Core Workflow
`Raw footage → Analysis → Transcription → Storyboard → Editing → Captions → Effects → Rendering → Quality Check → Final Export`

## Safety Rules
- **100% local processing:** Never upload private footage to external services without permission.
- **Never delete or overwrite raw footage in `input/`.** Always export edits to `output/`.
- **Keep all render settings configurable** in `config/render-presets.json`.
- **Always verify rendered outputs** with `scripts/qc_check.py` before delivery.

## Quick Commands (run from `D:\AI-VIDEO-STUDIO`)

### 1. Analyze Raw Footage
```powershell
.\.venv\Scripts\python.exe scripts\extract_metadata.py input\ReelDraft.mp4 --sheet projects\ReelDraft_sheet.jpg
.\.venv\Scripts\python.exe scripts\detect_scenes.py input\ReelDraft.mp4
.\.venv\Scripts\python.exe scripts\detect_silence.py input\ReelDraft.mp4
```

### 2. Local Speech Transcription (Whisper)
```powershell
.\.venv\Scripts\python.exe scripts\transcribe.py input\ReelDraft.mp4 --model base
```

### 3. Edit, Normalize & Render (FFmpeg)
```powershell
.\.venv\Scripts\python.exe scripts\cut_and_merge.py input\ReelDraft.mp4 --segments-json projects\segments.json --out projects\cut.mp4 --transition 0.3
.\.venv\Scripts\python.exe scripts\normalize_audio.py projects\cut.mp4 --out projects\norm.mp4 --lufs -14
.\.venv\Scripts\python.exe scripts\render_video.py projects\norm.mp4 --preset instagram_reel --out output\final.mp4
```

### 4. Motion Graphics & Animated Captions (Remotion)
```powershell
cd D:\AI-VIDEO-STUDIO\remotion
npm run studio          # Visual timeline editor
npm run render:sample   # Render 30s vertical test video
```

### 5. Automated Quality Control
```powershell
.\.venv\Scripts\python.exe scripts\qc_check.py output\Sample30s_Test.mp4 --width 1080 --height 1920
```
