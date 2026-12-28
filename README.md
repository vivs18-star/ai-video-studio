# AI Video Studio

A local-first AI video editing and publishing studio for **Instagram Reels**, **YouTube Shorts**, and **YouTube long-form videos**.

Built with **FFmpeg**, **Python**, **faster-whisper**, **PySceneDetect**, **Remotion (React)**, and a local **FastAPI** publishing dashboard.

## Features

- **100% Local Video Processing:** Raw footage stays on your machine (non-destructive workflow — originals in `input/` are never modified or deleted).
- **Reusable Python Pipeline (`scripts/`):**
  - `extract_metadata.py` — FFprobe JSON metadata & contact sheets
  - `detect_scenes.py` — automatic scene-change detection (`scenedetect`)
  - `detect_silence.py` — silence detection & keep-segment JSON
  - `transcribe.py` — local speech-to-text via `faster-whisper` (`.srt`, `.vtt`, word-level `.json`)
  - `cut_and_merge.py` — trim/concat with optional crossfades
  - `normalize_audio.py` — EBU R128 loudness normalization (`-14 LUFS`)
  - `render_video.py` — preset-driven FFmpeg renderer
  - `qc_check.py` — automated quality control (dimensions, codec, black frames, audio clipping)
- **Remotion React Engine (`remotion/`):** Reusable animated components (`HookTitle`, `AnimatedCaption`, `LowerThird`, `ProgressBar`) and platform templates (`InstagramReel`, `YouTubeShort`, `YouTubeLongForm`, `Sample30s`).
- **Publishing Extension (`publishing/`):** Modular `OAuthModule` (OS `keyring` storage), `SocialAccountModule`, `VideoExportModule`, `InstagramModule` (official Instagram Graph API), `YouTubeModule` (official YouTube Data API v3), `PublishingModule` (explicit user-approval gate), background upload worker, and a local-only (`127.0.0.1:8765`) dashboard.

## Quick Setup

### Prerequisites
- Node.js 20+ & npm
- Python 3.12+
- FFmpeg & FFprobe (in `PATH`)

### 1. Python Environment
```powershell
python -m venv .venv
.\.venv\Scripts\pip.exe install faster-whisper scenedetect opencv-python-headless numpy fastapi uvicorn requests keyring google-api-python-client google-auth-oauthlib python-dotenv
```

### 2. Remotion Studio
```powershell
cd remotion
npm install
npm run studio          # Visual timeline editor
npm run render:sample   # Render 30s vertical test video
```

### 3. Local Publishing Dashboard (Optional)
Copy `publishing/.env.example` to `publishing/.env` and add your own Meta / Google OAuth credentials (never commit `.env`).
```powershell
.\.venv\Scripts\uvicorn.exe publishing.api.server:app --host 127.0.0.1 --port 8765
```
Open `http://127.0.0.1:8765`.

## Security
- OAuth tokens are stored in your OS credential store via `keyring` (never exposed to frontend or logs).
- `.gitignore` excludes all `.env` files, credentials, databases, and personal footage in `input/`, `output/`, `projects/`, and `assets/`.
- Publishing requires explicit user confirmation before any upload begins.

## License
MIT
