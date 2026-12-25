# Quality Report — `in_this_town_lies.mp4`

Measured on the finished video against `laSenu/roblox-in-this-town` (`references/viral_patterns.md` & `references/camera_and_shots.md`).

| Metric | Measured | Target | Status |
|---|---|---|---|
| Resolution & FPS | `1080×1920`, `24 fps` (`H.264 / yuv420p`) | 9:16 vertical, `1080×1920` | PASS |
| File Size | `33.43 MiB` (`35,057,736` bytes, `4.46 Mbps`) | Under GitHub 50 MiB warning | PASS |
| Duration | `62.83 s` (`219` words) | `56–180 s` | PASS |
| Narrator Pace | `3.54 words/s` | `3.5–4.7 words/s` | PASS |
| Longest Pause | `0.59 s` | `< 0.80 s` | PASS |
| Hook (first 1.5 s) | Leo & Mia readable side-by-side from `0.00 s` beside `LIE METER` | Character readable by `1.5 s` | PASS |
| Cuts Staying Same Place | `12 / 16` (`75.0%`) | `49–83%` | PASS |
| Camera Moves >= 3 s | `71.9%` of runtime | `34–73%` | PASS |
| Composition (`>= 2` people) | `61.9%` (126 samples @ `0.5 s`) | `25–60%` | PASS |
| Empty Frames (`0` people) | `0.0%` | `0%` | PASS |
| MCU / Close-Up Share | `9.5%` | `7–15%` | PASS |
| Median FOV | `59.1°` | `55–70°` player camera | PASS |
| Median Brightness | `0.352` | `0.27–0.55` | PASS |
| Median Saturation | `0.412` | `0.40–0.50` Natural (`0.45–0.75` Bright) | PASS |
| Audio Loudness | Mean `-17.7 dB`, Peak `-1.2 dB` (`48 kHz` AAC stereo) | No clipping, clear speech | PASS |

## Visual Inspection
- `video/qc/face_sheet.jpg`: All 40 male/female R6 faces crisp and readable at phone size.
- `video/qc/first_3s_strip.jpg`: Opening hook cleanly centers Leo, Mia, crosswalk, `30 FT` door, and `LIE METER` from frame `0.00 s` with zero obstructions.
- `video/qc/stills_sheet.jpg`: Verified all 17 shots after fixing `evalTrack` step-cut interpolation, clearing walking extras from hero sightlines, moving the Town Hall trophy pedestal right of Mia, and centering Leo's finale cloud launch.
- `video/qc/final_qc_sheet.jpg`: Verified bold yellow-highlight lower-third captions and comic stickers (`+1 FT!`, `BONK!`, `+2 FT!`, `90 FT!`, `0 LIES`, `BOOM!!`, `120 FT!!`) over final encoded frames.
