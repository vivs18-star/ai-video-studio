---
name: motion-graphics
description: Build clean, reusable React-based animations, kinetic titles, lower thirds, progress bars, and visual transitions using Remotion inside D:\AI-VIDEO-STUDIO\remotion.
---

# Motion Graphics Skill (Remotion)

## Reusable Components (`remotion/src/components/`)
- `HookTitle.tsx` — spring-animated opening hook title & pill subtitle
- `AnimatedCaption.tsx` — safe-zone flex-wrapped captions with keyword highlighting
- `LowerThird.tsx` — animated handle/credit badge (`@vivs18_`, `@vivs-1892`)
- `ProgressBar.tsx` — bottom retention progress bar

## Design Standards
- Prefer smooth `spring()` and clamped `interpolate()` curves over jarring linear motion.
- Keep motion purposeful — support the story and pacing instead of cluttering the screen.
- Respect `1080x1920` (9:16) and `1920x1080` (16:9) safe margins and font sizes.
- Use `type` (not `interface`) for composition props so Remotion 4 `tsc --noEmit` passes cleanly.

## Workflow
1. Edit or add a component under `remotion/src/components/`.
2. Preview interactively: `cd remotion && npm run studio`.
3. Verify types: `npm run typecheck`.
4. Render to `output\` and inspect frames with QC before delivery.
