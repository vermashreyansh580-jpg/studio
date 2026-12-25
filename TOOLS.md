# TOOLS.md — Reusable 3D Roblox Story Shorts Toolkit

Adapted from [`laSenu/roblox-in-this-town`](https://github.com/laSenu/roblox-in-this-town) for headless Linux rendering using **Three.js + Playwright (headless Chrome WebGL) + Python/Pillow + edge-tts + FFmpeg**.

## Commands & Measured Times
| Step | Command | Typical Time |
|---|---|---|
| Generate 40 R6 faces (1024×1024 RGBA) | `python3 toolkit/generate_faces.py` | ~12 s |
| Generate voiceover, `words.json`, anchors, SFX mix | `python3 toolkit/make_voice.py` | ~25–60 s |
| Resolve word anchors into `video/plan.json` | `python3 toolkit/make_plan.py` | <1 s |
| Composition check + stills sheet + 0.25 s hook strip | `python3 toolkit/render.py --mode stills` | ~40 s |
| Render full 1080×1920 24fps MP4 (4 parallel workers) | `python3 toolkit/render.py --mode video` | ~7.5 min |

## Setup (once)
```bash
npm --prefix toolkit install three
pip install edge-tts numpy scipy pillow playwright
# Requires google-chrome-stable and ffmpeg on PATH
```

## Places & Layout Facts
- **`main_street`** (origin `0, 0, 0`): Asphalt road along X (`z = -12..2`), sidewalks at `z = 7` and `z = -15`, Bakery (`x = -22, z = -26`), 30 FT Door & LIE METER (`x = 0, z = -28`), Sunny Cafe (`x = 22, z = -26`).
- **`cafe`** (origin `120, 0, 0`): Checkered interior `34 × 28`, low ceiling `y = 11.4` (for ceiling-bonk gags), counter `z = -7.2`, menu board `z = -12.9`, booths at `x = ±9.5`.
- **`town_hall`** (origin `-120, 0, 0`): Neoclassical facade & clock tower (`z = -24`), elevated stage (`y = 1.48`, `z = -8.5`), podium (`x = -3.5`), trophy pedestal (`x = 3.4, z = -5.6` relative to origin), breakable town lamp (`x = 12.2, z = -6.5`), fluffy clouds (`y = 42..78`).

## Cast
`leo` (red hoodie, yellow cap — hero), `mia` (purple hoodie, ponytail, green `0 LIES` pin), `mayor` (navy suit, red sash, top hat, gold watch), `baker` (chef hat, apron, burnt bread), `reporter` (teal jacket, press cap, mic), `kid` (orange shirt, spiky hair), plus 14 calm-toned townsfolk extras.

## Plan Defaults
- **Voice is the clock:** anchor beats with `T("word", occurrence, offset)` inside `toolkit/make_plan.py`.
- **Player camera default:** FOV `55–66°`, above head height looking gently down, close-ups (`35–42°`) reserved for ~10% key punchlines.
- **Step cuts:** `"ease": "step"` goes on the **target** keyframe so characters stay anchored until the exact cut timestamp.
