---
name: youtube-editor
description: Structure, edit, pace, and package long-form 16:9 YouTube videos (storytelling, chapters, B-roll, retention hooks, end screens, and Shorts repurposing).
---

# YouTube Long-Form Editor Skill

## Recommended Structure (4–12 min)
1. **Cold Open Hook (0:00–0:20):** Deliver the wildest tease or promise immediately — skip generic intros.
2. **Act / Chapter Progression:** Break into 3–6 crisp chapters (45–90s each) with subtle visual shifts every 4–8 seconds.
3. **Pattern Interrupts:** Add zooms, on-screen text, SFX cues, or comic/B-roll swaps to prevent mid-video drop-off.
4. **Outro & End Screen (Last 15–20s):** Point directly to one related video or playlist + pin a question comment.

## Shorts Bridge Strategy
- Cut 2–3 high-impact vertical moments from every long-form video into YouTube Shorts.
- Set each Short's **Related Video** picker in YouTube Studio to point back to the full long-form video.

## Export Preset
- Use `youtube_longform` from `config/render-presets.json` (`1920x1080`, `16:9`, `30 fps`, H.264, `crf 20`, AAC `192 kbps`, `-14 LUFS`).
- Always save matching `.srt` subtitles, thumbnail, chapters list, description, and tags.
