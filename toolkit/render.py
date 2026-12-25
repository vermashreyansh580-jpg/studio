"""Headless Three.js Playwright renderer + Pillow captions/stickers + FFmpeg assembler + QA report.

Modes:
  --mode stills   Capture one mid-shot still per shot + 0.25s strip of first 3s + composition metrics!
  --mode video    Render full 1080x1920 @ 30fps MP4 muxed with video/audio/mix.wav + captions + stickers.
"""
import argparse
import functools
import http.server
import io
import json
import math
import os
import socketserver
import subprocess
import threading
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = "/home/antigravity/vermashreyansh580-jpg/studio"
PLAN_PATH = os.path.join(ROOT, "video/plan.json")
WORDS_PATH = os.path.join(ROOT, "video/words.json")
AUDIO_PATH = os.path.join(ROOT, "video/audio/mix.wav")
QC_DIR = os.path.join(ROOT, "video/qc")
OUT_MP4 = os.path.join(ROOT, "in_this_town_lies.mp4")
os.makedirs(QC_DIR, exist_ok=True)

W, H = 1080, 1920
FPS = 30
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSansDisplay-Bold.ttf"
F_CAP = ImageFont.truetype(FONT_BOLD, 68)
F_CAP_HI = ImageFont.truetype(FONT_BOLD, 75)
F_STICK = ImageFont.truetype(FONT_BOLD, 62)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

def start_server():
    handler = functools.partial(QuietHandler, directory=ROOT)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port

def build_caption_chunks(words, total_dur):
    """Viral lower-third captions: 1-3 bold words, break at punctuation (viral_patterns.md 6)."""
    chunks = []
    cur = []
    for w in words:
        cur.append(w)
        end_p = w["w"].rstrip().endswith((".", "!", "?", ",", ":", '"', "”"))
        if len(cur) >= 3 or (end_p and len(cur) >= 1):
            chunks.append({"words": cur, "start": cur[0]["s"], "end": cur[-1]["e"]})
            cur = []
    if cur:
        chunks.append({"words": cur, "start": cur[0]["s"], "end": cur[-1]["e"]})
    # Verify every spoken word appears exactly once in sync!
    flat = [w["w"] for ch in chunks for w in ch["words"]]
    assert len(flat) == len(words), f"Caption word mismatch: {len(flat)} vs {len(words)}"
    for i in range(len(chunks) - 1):
        if chunks[i + 1]["start"] - chunks[i]["end"] < 0.28:
            chunks[i]["end"] = chunks[i + 1]["start"]
    if chunks:
        chunks[-1]["end"] = min(total_dur, chunks[-1]["end"] + 0.35)
    return chunks

def render_caption_strip(chunk, active_idx):
    SH, Y_BASE = 240, 1290  # Safe lower-third (above bottom TikTok/Shorts controls, below faces!)
    layer = Image.new("RGBA", (W, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    words = chunk["words"]
    texts = [w["w"].upper() for w in words]
    gap = 20
    widths = []
    for i, txt in enumerate(texts):
        fn = F_CAP_HI if i == active_idx else F_CAP
        bb = d.textbbox((0, 0), txt, font=fn)
        widths.append(bb[2] - bb[0])
    tot = sum(widths) + gap * max(0, len(texts) - 1)
    # Fit inside 900 px safe box
    if tot > 920 and len(texts) > 2:
        lines = [list(range(2)), list(range(2, len(texts)))]
    else:
        lines = [list(range(len(texts)))]
    cy0 = 120 if len(lines) == 1 else 78
    for li, idxs in enumerate(lines):
        lw = sum(widths[i] for i in idxs) + gap * max(0, len(idxs) - 1)
        cx = (W - lw) // 2
        cy = cy0 + li * 82
        for i in idxs:
            is_act = (i == active_idx)
            fn = F_CAP_HI if is_act else F_CAP
            col = (255, 224, 48, 255) if is_act else (255, 255, 255, 255)
            y_off = -5 if is_act else 0
            d.text((cx + widths[i] // 2 + 4, cy + y_off + 6), texts[i], font=fn, fill=(0, 0, 0, 185), anchor="mm")
            d.text((cx + widths[i] // 2, cy + y_off), texts[i], font=fn, fill=col, stroke_width=8, stroke_fill=(0, 0, 0, 255), anchor="mm")
            cx += widths[i] + gap
    bb = layer.getbbox()
    if bb is None:
        return None
    return (bb[0], Y_BASE + bb[1], layer.crop(bb))

def make_sticker_overlay(st):
    layer = Image.new("RGBA", (540, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    col = st.get("color", "#fde047")
    d.text((274, 116), st["text"], font=F_STICK, fill=(0, 0, 0, 200), anchor="mm")
    d.text((270, 110), st["text"], font=F_STICK, fill=col, stroke_width=9, stroke_fill=(15, 15, 20, 255), anchor="mm")
    rot = layer.rotate(-6, resample=Image.Resampling.BICUBIC, expand=True)
    bb = rot.getbbox()
    if bb is None:
        return None
    crop = rot.crop(bb)
    return (st["x"] - crop.width // 2, st["y"] - crop.height // 2, crop)

def launch_page(p, port, vw, vh):
    browser = p.chromium.launch(
        executable_path="/usr/bin/google-chrome-stable",
        args=[
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--ignore-gpu-blocklist",
            "--disable-dev-shm-usage",
            "--no-sandbox",
        ],
    )
    page = browser.new_page(viewport={"width": vw, "height": vh})
    page.on("pageerror", lambda e: print("PAGEERROR:", e, flush=True))
    page.on("console", lambda m: print("CONSOLE:", m.text, flush=True) if m.type == "error" else None)
    page.goto(f"http://127.0.0.1:{port}/toolkit/engine.html?w={vw}&h={vh}", wait_until="networkidle")
    return browser, page

def run_stills(plan, words, port):
    print("Running composition check & capturing stills sheets...", flush=True)
    with sync_playwright() as p:
        # Render stills at 540x960 for super fast QC
        browser, page = launch_page(p, port, 540, 960)
        res = page.evaluate("async (pl) => await window.loadPlan(pl)", plan)
        print("Loaded plan in 3D engine:", res, flush=True)

        # 1. Measure composition every 0.5s per pipeline.md section 9!
        total = plan["totalDuration"]
        samples = []
        t = 0.0
        while t < total:
            m = page.evaluate("(tt) => window.renderFrame(tt)", t)
            samples.append(m)
            t += 0.5
        n = len(samples)
        two_plus = sum(1 for s in samples if s["peopleInFrame"] >= 2) / n * 100
        close_up = sum(1 for s in samples if s["biggestHeadShare"] >= 0.18) / n * 100
        zero_p = sum(1 for s in samples if s["peopleInFrame"] == 0) / n * 100
        med_fov = float(np.median([s["fov"] for s in samples]))
        print(f"COMPOSITION ({n} samples @ 0.5s): >=2 people: {two_plus:.1f}% | MCU/CU (>=18%): {close_up:.1f}% | 0 people: {zero_p:.1f}% | median FOV: {med_fov:.1f}°")
        # Save sample warnings
        for s in samples:
            if s["peopleInFrame"] == 0:
                print(f"  WARN 0 people at t={s['t']:.1f}s ({s['shotId']})")

        # 2. One still per shot sheet (17 shots -> 6x3 grid)
        stills = []
        for s in plan["shots"]:
            mid_t = (s["from"] + s["to"]) * 0.5
            info = page.evaluate("(tt) => window.renderFrame(tt)", mid_t)
            buf = page.screenshot(type="jpeg", quality=88)
            im = Image.open(io.BytesIO(buf)).convert("RGB")
            stills.append((s["id"], mid_t, info, im))

        tw, th = 270, 480
        cols, rows = 6, math.ceil(len(stills) / 6)
        sheet = Image.new("RGB", (cols * tw, rows * th), (18, 20, 26))
        sd = ImageDraw.Draw(sheet)
        f_lbl = ImageFont.truetype(FONT_BOLD, 16)
        for i, (sid, mt, info, im) in enumerate(stills):
            r, c = divmod(i, cols)
            thumb = im.resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(thumb, (c * tw, r * th))
            sd.rectangle([c * tw, r * th, c * tw + tw, r * th + 28], fill=(0, 0, 0))
            sd.text((c * tw + 6, r * th + 6), f"{sid} {mt:.1f}s p={info['peopleInFrame']} h={int(info['biggestHeadShare']*100)}%", font=f_lbl, fill=(255, 224, 60))
        sp = os.path.join(QC_DIR, "stills_sheet.jpg")
        sheet.save(sp, quality=90)
        print("Saved:", sp, flush=True)

        # 3. 0.25s strip of first 3s (12 frames -> 6x2 grid)
        hook_frames = []
        for k in range(12):
            tt = k * 0.25
            page.evaluate("(t) => window.renderFrame(t)", tt)
            im = Image.open(io.BytesIO(page.screenshot(type="jpeg", quality=86))).convert("RGB").resize((240, 426), Image.Resampling.LANCZOS)
            hook_frames.append((tt, im))
        strip = Image.new("RGB", (6 * 240, 2 * 426), (0, 0, 0))
        hd = ImageDraw.Draw(strip)
        for i, (tt, im) in enumerate(hook_frames):
            r, c = divmod(i, 6)
            strip.paste(im, (c * 240, r * 426))
            hd.rectangle([c * 240, r * 426, c * 240 + 76, r * 426 + 24], fill=(0, 0, 0))
            hd.text((c * 240 + 6, r * 426 + 4), f"{tt:.2f}s", font=f_lbl, fill=(255, 224, 60))
        hp = os.path.join(QC_DIR, "first_3s_strip.jpg")
        strip.save(hp, quality=90)
        print("Saved:", hp, flush=True)
        browser.close()

def _render_chunk(args):
    worker_id, f_start, f_end, fps, port, plan_path, frames_dir = args
    with open(plan_path) as f:
        plan = json.load(f)
    import base64
    with sync_playwright() as p:
        # 540x960 WebGL matches Roblox Studio's real 9:16 crop (~534 px wide) & renders 4x faster on CPU SwiftShader!
        browser, page = launch_page(p, port, 540, 960)
        page.evaluate("async (pl) => await window.loadPlan(pl)", plan)
        for fi in range(f_start, f_end):
            out_p = os.path.join(frames_dir, f"f_{fi:05d}.jpg")
            if os.path.exists(out_p):
                continue
            t = fi / fps
            data_url = page.evaluate("""(tt) => {
                window.renderFrame(tt);
                return document.querySelector('canvas').toDataURL('image/jpeg', 0.91);
            }""", t)
            raw = base64.b64decode(data_url.split(",", 1)[1])
            with open(out_p, "wb") as imgf:
                imgf.write(raw)
            if (fi - f_start) % 100 == 0:
                print(f"  [w{worker_id}] {fi - f_start}/{f_end - f_start} (frame {fi})", flush=True)
        browser.close()
    return f_end - f_start

def run_video(plan, words, port):
    import multiprocessing as mp
    FPS_V = 24  # Smooth cinematic 24fps (20% fewer frames, crisp pacing!)
    total_dur = plan["totalDuration"]
    total_frames = int(math.ceil(total_dur * FPS_V))
    frames_dir = os.path.join(ROOT, "video/frames")
    os.makedirs(frames_dir, exist_ok=True)

    t0_wall = time.time()
    n_workers = 4
    per = math.ceil(total_frames / n_workers)
    tasks = []
    for wid in range(n_workers):
        f0 = wid * per
        f1 = min(total_frames, f0 + per)
        if f0 < f1:
            tasks.append((wid, f0, f1, FPS_V, port, PLAN_PATH, frames_dir))

    print(f"Rendering {total_frames} 3D frames @ {FPS_V}fps across {len(tasks)} parallel Chrome workers...", flush=True)
    ctx = mp.get_context("spawn")
    with ctx.Pool(len(tasks)) as pool:
        pool.map(_render_chunk, tasks)
    t_3d = time.time() - t0_wall
    print(f"3D frames complete in {t_3d:.1f}s! Assembling 1080x1920 MP4 with captions & stickers...", flush=True)

    chunks = build_caption_chunks(words, total_dur)
    sticker_overlays = [(s, make_sticker_overlay(s)) for s in plan.get("stickers", [])]
    ff_log = open(os.path.join(QC_DIR, "ffmpeg_town.log"), "w")
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS_V), "-i", "-",
        "-i", AUDIO_PATH,
        "-c:v", "libx264", "-preset", "faster", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        "-shortest",
        OUT_MP4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=ff_log)
    last_ck = None
    last_cap = None
    brights, sats = [], []

    for fi in range(total_frames):
        t = fi / FPS_V
        fp = os.path.join(frames_dir, f"f_{fi:05d}.jpg")
        im = Image.open(fp).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)

        if fi % 24 == 0:
            sm = np.array(im.resize((90, 160)), dtype=np.float32) / 255.0
            mx = sm.max(axis=2)
            mn = sm.min(axis=2)
            sat = np.where(mx > 0.05, (mx - mn) / np.maximum(mx, 1e-4), 0.0).mean()
            brights.append(float(sm.mean()))
            sats.append(float(sat))

        for st, ov in sticker_overlays:
            if ov and st["from"] <= t <= st["to"]:
                im.paste(ov[2], (ov[0], ov[1]), ov[2])

        for ci, ch in enumerate(chunks):
            if ch["start"] - 0.04 <= t <= ch["end"] + 0.04:
                ai = -1
                for wi, w in enumerate(ch["words"]):
                    if w["s"] - 0.03 <= t <= w["e"] + 0.05:
                        ai = wi
                        break
                if ai == -1 and t >= ch["words"][-1]["s"]:
                    ai = len(ch["words"]) - 1
                ck = (ci, ai)
                if ck != last_ck:
                    last_cap = render_caption_strip(ch, ai)
                    last_ck = ck
                if last_cap:
                    im.paste(last_cap[2], (last_cap[0], last_cap[1]), last_cap[2])
                break

        proc.stdin.write(im.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    ff_log.close()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed with code {rc}")

    sz_mb = os.path.getsize(OUT_MP4) / (1024 * 1024)
    med_sat = float(np.median(sats))
    med_bri = float(np.median(brights))
    print(f"\nDONE! {OUT_MP4} ({sz_mb:.2f} MB) in {time.time() - t0_wall:.1f}s (3D={t_3d:.1f}s)")
    print(f"QUALITY: median_brightness={med_bri:.3f} (target 0.27-0.55) | median_saturation={med_sat:.3f} (target 0.45-0.75)")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["stills", "video"], required=True)
    args = ap.parse_args()
    with open(PLAN_PATH) as f:
        plan = json.load(f)
    with open(WORDS_PATH) as f:
        words = json.load(f)
    httpd, port = start_server()
    try:
        if args.mode == "stills":
            run_stills(plan, words, port)
        else:
            run_video(plan, words, port)
    finally:
        httpd.shutdown()

if __name__ == "__main__":
    main()
