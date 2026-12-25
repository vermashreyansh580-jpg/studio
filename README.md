# In This Town, Every Lie Makes You Grow Taller

A vertical (9:16) 3D Roblox-style narrated story short built using the workflow, structure, camera math, face-drawing rules, and quality checks from [`laSenu/roblox-in-this-town`](https://github.com/laSenu/roblox-in-this-town).

## Watch / Download Video
- **File:** [in_this_town_lies.mp4](./in_this_town_lies.mp4) (`1080×1920`, `24 fps`, `62.83 s`, `33.43 MiB`)
- **Direct Raw Download:** https://raw.githubusercontent.com/vermashreyansh580-jpg/studio/main/in_this_town_lies.mp4

> Note: Because `laSenu/roblox-in-this-town` expects Roblox Studio + `StudioMCP.exe` on Windows, this project runs the same pure `frame(t)` architecture headlessly on Linux using **Three.js + Playwright (Chrome WebGL) + Python/Pillow + edge-tts + FFmpeg**.

## Project Layout
- `in_this_town_lies.mp4` — Final `1080×1920` narrated vertical short with captions, comic stickers, SFX & music
- `TOOLS.md` — One-page command sheet, measured timings, places & cast layout
- `toolkit/generate_faces.py` — Generates 40 crisp `1024×1024` R6 Roblox face PNGs (male & female)
- `toolkit/make_voice.py` — Synthesizes lively narrator voiceover (`3.54 wps`), exact `words.json`, anchors, and SFX mix
- `toolkit/make_plan.py` — Word-anchored plan resolver building `video/plan.json`
- `toolkit/textures.js`, `toolkit/characters.js`, `toolkit/world.js`, `toolkit/engine.js`, `toolkit/engine.html` — Pure deterministic Three.js 3D R6 engine
- `toolkit/render.py` — Parallel Playwright headless WebGL renderer, stills QC, composition checks, captions & FFmpeg assembly
- `video/script.txt`, `video/words.json`, `video/plan.json`, `video/quality_report.md`
- `video/qc/` — `face_sheet.jpg`, `first_3s_strip.jpg`, `stills_sheet.jpg`, `final_qc_sheet.jpg`
- `assets/faces/` — 40 transparent `1024×1024` PNG face textures

## Quality Summary
See [video/quality_report.md](./video/quality_report.md) (`75%` same-place cuts, `71.9%` camera moves >= 3s, `61.9%` 2+ people in frame, `0%` empty frames, `9.5%` MCU/CU, `3.54 words/s`, `max pause 0.59s`).
