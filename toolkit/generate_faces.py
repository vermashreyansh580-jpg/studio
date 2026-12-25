"""Generate a crisp 1024x1024 transparent R6 Roblox-style face set (male & female).

Follows references/characters_and_faces.md section 3:
- 1024x1024 RGBA, features inside middle ~70%
- Eyes at ~42% height, mouth at ~65% height
- Smooth thick polygon/supersampled strokes (no jagged wide lines)
- Male and female variants (subtle lashes, finer brows)
"""
import math
import os
from PIL import Image, ImageDraw

OUT_DIR = "/home/antigravity/vermashreyansh580-jpg/studio/assets/faces"
QC_PATH = "/home/antigravity/vermashreyansh580-jpg/studio/video/qc/face_sheet.jpg"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(QC_PATH), exist_ok=True)

# Draw at 2048 then downsample with LANCZOS for silky-smooth anti-aliased edges
S = 2048
FINAL = 1024
BLK = (22, 18, 20, 255)
WHT = (255, 255, 255, 255)
RED = (210, 48, 56, 255)
PINK = (242, 118, 134, 155)
CYAN = (108, 198, 255, 225)
DARK_MOUTH = (48, 22, 26, 255)

def poly_curve(draw, pts, width, fill=BLK):
    """Draw a smooth thick rounded stroke as overlapping circles + quads."""
    r = width / 2.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln * r, dx / ln * r
        draw.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], fill=fill)
    for x, y in pts:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)

def arc_pts(cx, cy, rx, ry, a0_deg, a1_deg, n=28):
    out = []
    for i in range(n + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / n)
        out.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return out

def draw_brow(d, cx, cy, w, tilt_deg, curve=0, thick=56):
    pts = []
    rad = math.radians(tilt_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    for i in range(15):
        u = (i / 14.0) * 2.0 - 1.0
        lx = u * w * 0.5
        ly = -curve * (1.0 - u * u)
        px = cx + lx * ca - ly * sa
        py = cy + lx * sa + ly * ca
        pts.append((px, py))
    poly_curve(d, pts, thick, BLK)

def draw_eye_oval(d, cx, cy, rx=66, ry=92, pupil_shift=(0, 0), shine=True, female=False):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=BLK)
    if shine:
        sr = max(14, int(min(rx, ry) * 0.34))
        sx = cx - rx * 0.24 + pupil_shift[0]
        sy = cy - ry * 0.28 + pupil_shift[1]
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=WHT)
    if female:
        side = -1 if cx < S * 0.5 else 1
        # Two crisp subtle eyelashes on outer upper edge
        p0 = (cx + side * rx * 0.72, cy - ry * 0.55)
        p1 = (cx + side * (rx + 46), cy - ry * 0.85)
        poly_curve(d, [p0, p1], 24, BLK)
        p2 = (cx + side * rx * 0.88, cy - ry * 0.18)
        p3 = (cx + side * (rx + 40), cy - ry * 0.32)
        poly_curve(d, [p2, p3], 20, BLK)

def draw_face(expr, female=False):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    lx, rx_pos = S * 0.36, S * 0.64
    ey = S * 0.43
    my = S * 0.66
    bt = 40 if female else 56

    # Optional blush
    if expr in ("happy", "blush", "laugh"):
        for bx in (lx - 105, rx_pos + 105):
            d.ellipse([bx - 88, ey + 150, bx + 88, ey + 245], fill=PINK)

    # Eyes & brows
    if expr == "blink":
        for ex in (lx, rx_pos):
            poly_curve(d, arc_pts(ex, ey + 18, 76, 30, 10, 170), 34, BLK)
            draw_brow(d, ex, ey - 145, 165, -4 if ex == lx else 4, curve=16, thick=bt)
    elif expr == "shocked":
        for ex in (lx, rx_pos):
            d.ellipse([ex - 110, ey - 125, ex + 110, ey + 125], fill=WHT, outline=BLK, width=24)
            d.ellipse([ex - 28, ey - 28, ex + 28, ey + 28], fill=BLK)
        draw_brow(d, lx, ey - 220, 175, -18, curve=28, thick=bt)
        draw_brow(d, rx_pos, ey - 220, 175, 18, curve=28, thick=bt)
    elif expr == "scared":
        for ex in (lx, rx_pos):
            d.ellipse([ex - 98, ey - 112, ex + 98, ey + 112], fill=WHT, outline=BLK, width=22)
            d.ellipse([ex - 24, ey - 18, ex + 24, ey + 30], fill=BLK)
        draw_brow(d, lx, ey - 195, 175, -24, curve=20, thick=bt)
        draw_brow(d, rx_pos, ey - 195, 175, 24, curve=20, thick=bt)
        # Sweat drop
        sx, sy = S * 0.78, S * 0.34
        d.polygon([(sx, sy - 70), (sx - 44, sy + 20), (sx + 44, sy + 20)], fill=CYAN)
        d.ellipse([sx - 44, sy - 10, sx + 44, sy + 76], fill=CYAN)
    elif expr == "surprised":
        for ex in (lx, rx_pos):
            draw_eye_oval(d, ex, ey, 78, 108, shine=True, female=female)
        draw_brow(d, lx, ey - 205, 168, -10, curve=30, thick=bt)
        draw_brow(d, rx_pos, ey - 205, 168, 10, curve=30, thick=bt)
    elif expr == "angry":
        for ex in (lx, rx_pos):
            draw_eye_oval(d, ex, ey + 12, 66, 86, shine=True, female=female)
        draw_brow(d, lx, ey - 135, 195, 24, curve=-8, thick=bt + 10)
        draw_brow(d, rx_pos, ey - 135, 195, -24, curve=-8, thick=bt + 10)
    elif expr == "evil":
        for ex in (lx, rx_pos):
            draw_eye_oval(d, ex, ey + 10, 68, 80, shine=False, female=female)
            d.ellipse([ex - 16, ey + 2, ex + 16, ey + 34], fill=(255, 65, 65, 255))
        draw_brow(d, lx, ey - 130, 200, 28, curve=-10, thick=bt + 10)
        draw_brow(d, rx_pos, ey - 130, 200, -28, curve=-10, thick=bt + 10)
    elif expr == "smug":
        for ex in (lx, rx_pos):
            draw_eye_oval(d, ex, ey + 12, 66, 66, pupil_shift=(18, 0), shine=True, female=female)
            # Heavy upper lid bar
            d.rectangle([ex - 80, ey - 70, ex + 80, ey - 18], fill=(0, 0, 0, 0))
            poly_curve(d, [(ex - 78, ey - 22), (ex + 78, ey - 22)], 30, BLK)
        draw_brow(d, lx, ey - 130, 168, -6, curve=12, thick=bt)
        draw_brow(d, rx_pos, ey - 168, 168, 14, curve=26, thick=bt)
    elif expr == "suspicious":
        for ex in (lx, rx_pos):
            draw_eye_oval(d, ex, ey + 12, 70, 56, pupil_shift=(22, 0), shine=True, female=female)
            poly_curve(d, [(ex - 80, ey - 22), (ex + 80, ey - 22)], 30, BLK)
        draw_brow(d, lx, ey - 125, 180, 14, curve=0, thick=bt)
        draw_brow(d, rx_pos, ey - 155, 180, -6, curve=18, thick=bt)
    elif expr == "bored":
        for ex in (lx, rx_pos):
            draw_eye_oval(d, ex, ey + 18, 66, 62, shine=True, female=female)
            d.rectangle([ex - 80, ey - 65, ex + 80, ey - 6], fill=(0, 0, 0, 0))
            poly_curve(d, [(ex - 76, ey - 8), (ex + 76, ey - 8)], 32, BLK)
        draw_brow(d, lx, ey - 120, 165, 0, curve=0, thick=bt)
        draw_brow(d, rx_pos, ey - 120, 165, 0, curve=0, thick=bt)
    elif expr == "worried":
        for ex in (lx, rx_pos):
            draw_eye_oval(d, ex, ey, 68, 92, shine=True, female=female)
        draw_brow(d, lx, ey - 165, 170, -22, curve=12, thick=bt)
        draw_brow(d, rx_pos, ey - 165, 170, 22, curve=12, thick=bt)
    elif expr == "laugh":
        for ex in (lx, rx_pos):
            poly_curve(d, arc_pts(ex, ey + 30, 82, 58, 195, 345), 38, BLK)
        draw_brow(d, lx, ey - 155, 168, -10, curve=26, thick=bt)
        draw_brow(d, rx_pos, ey - 155, 168, 10, curve=26, thick=bt)
    elif expr == "confused":
        draw_eye_oval(d, lx, ey, 72, 98, shine=True, female=female)
        draw_eye_oval(d, rx_pos, ey + 10, 56, 72, shine=True, female=female)
        draw_brow(d, lx, ey - 190, 170, -14, curve=26, thick=bt)
        draw_brow(d, rx_pos, ey - 125, 168, 14, curve=-4, thick=bt)
    elif expr == "happy":
        for ex in (lx, rx_pos):
            draw_eye_oval(d, ex, ey, 72, 98, shine=True, female=female)
        draw_brow(d, lx, ey - 172, 168, -8, curve=26, thick=bt)
        draw_brow(d, rx_pos, ey - 172, 168, 8, curve=26, thick=bt)
    else:
        # neutral, talk_a/b/c, smile, grin, blush
        for ex in (lx, rx_pos):
            draw_eye_oval(d, ex, ey, 66, 92, shine=True, female=female)
        draw_brow(d, lx, ey - 155, 165, -5, curve=14, thick=bt)
        draw_brow(d, rx_pos, ey - 155, 165, 5, curve=14, thick=bt)

    # Mouths
    cx = S * 0.5
    if expr in ("neutral", "blink", "bored"):
        poly_curve(d, [(cx - 108, my + 12), (cx, my + 24), (cx + 108, my + 12)], 34, BLK)
    elif expr in ("smile", "blush"):
        poly_curve(d, arc_pts(cx, my - 35, 165, 108, 18, 162), 36, BLK)
    elif expr == "smug":
        poly_curve(d, [(cx - 110, my + 28), (cx + 10, my + 48), (cx + 148, my - 26)], 36, BLK)
    elif expr == "suspicious":
        poly_curve(d, [(cx - 115, my + 18), (cx - 10, my + 2), (cx + 115, my + 24)], 34, BLK)
    elif expr == "worried":
        poly_curve(d, arc_pts(cx, my + 95, 130, 74, 200, 340), 34, BLK)
    elif expr == "confused":
        poly_curve(d, [(cx - 118, my + 28), (cx - 38, my - 6), (cx + 38, my + 34), (cx + 118, my + 2)], 34, BLK)
    elif expr in ("grin", "happy", "laugh"):
        # Big open D-smile with clean white teeth bar
        d.pieslice([cx - 188, my - 135, cx + 188, my + 145], 0, 180, fill=DARK_MOUTH, outline=BLK, width=28)
        d.rectangle([cx - 142, my - 4, cx + 142, my + 42], fill=WHT)
        d.pieslice([cx - 188, my - 135, cx + 188, my + 145], 0, 180, fill=None, outline=BLK, width=28)
        d.ellipse([cx - 88, my + 62, cx + 88, my + 138], fill=(224, 92, 102, 255))
        d.pieslice([cx - 188, my - 135, cx + 188, my + 145], 0, 180, fill=None, outline=BLK, width=28)
    elif expr == "evil":
        # Wide toothy menacing grin
        pts = arc_pts(cx, my - 45, 220, 135, 12, 168)
        poly_curve(d, pts, 42, BLK)
        poly_curve(d, [(cx - 180, my + 16), (cx, my + 45), (cx + 180, my + 16)], 20, WHT)
    elif expr == "angry":
        # Gritted yelling mouth
        d.rounded_rectangle([cx - 165, my - 45, cx + 165, my + 82], radius=44, fill=WHT, outline=BLK, width=26)
        poly_curve(d, [(cx - 150, my + 18), (cx + 150, my + 18)], 18, BLK)
        for tx in (cx - 62, cx + 62):
            poly_curve(d, [(tx, my - 35), (tx, my + 70)], 14, BLK)
    elif expr == "shocked":
        d.ellipse([cx - 110, my - 72, cx + 110, my + 132], fill=DARK_MOUTH, outline=BLK, width=26)
        d.ellipse([cx - 68, my + 44, cx + 68, my + 118], fill=(222, 86, 98, 255))
        d.ellipse([cx - 110, my - 72, cx + 110, my + 132], fill=None, outline=BLK, width=26)
    elif expr == "scared":
        d.rounded_rectangle([cx - 150, my - 32, cx + 150, my + 95], radius=46, fill=DARK_MOUTH, outline=BLK, width=24)
        d.rounded_rectangle([cx - 122, my - 18, cx + 122, my + 24], radius=16, fill=WHT)
    elif expr == "surprised":
        d.ellipse([cx - 72, my - 48, cx + 72, my + 92], fill=DARK_MOUTH, outline=BLK, width=24)
    elif expr == "talk_a":
        d.ellipse([cx - 88, my - 26, cx + 88, my + 76], fill=DARK_MOUTH, outline=BLK, width=24)
        d.ellipse([cx - 50, my + 24, cx + 50, my + 66], fill=(222, 92, 102, 255))
    elif expr == "talk_b":
        d.rounded_rectangle([cx - 112, my - 14, cx + 112, my + 46], radius=24, fill=DARK_MOUTH, outline=BLK, width=22)
        d.rectangle([cx - 88, my - 4, cx + 88, my + 14], fill=WHT)
    elif expr == "talk_c":
        d.ellipse([cx - 52, my - 22, cx + 52, my + 66], fill=DARK_MOUTH, outline=BLK, width=22)

    return im.resize((FINAL, FINAL), Image.Resampling.LANCZOS)

EXPRS = [
    "neutral", "talk_a", "talk_b", "talk_c", "blink",
    "smile", "grin", "happy", "laugh", "smug",
    "suspicious", "bored", "worried", "angry", "evil",
    "shocked", "scared", "surprised", "confused", "blush",
]

def main():
    cols = 5
    rows = 4
    tile = 210
    sheet = Image.new("RGB", (cols * tile, rows * tile * 2), (242, 224, 198))
    sd = ImageDraw.Draw(sheet)

    for variant, female in (("m", False), ("f", True)):
        y_off = 0 if variant == "m" else rows * tile
        for idx, e in enumerate(EXPRS):
            img = draw_face(e, female=female)
            path = os.path.join(OUT_DIR, f"{variant}_{e}.png")
            img.save(path)
            r, c = divmod(idx, cols)
            thumb = img.resize((160, 160), Image.Resampling.LANCZOS)
            tx = c * tile + 25
            ty = y_off + r * tile + 14
            sd.ellipse([tx - 6, ty - 6, tx + 166, ty + 166], fill=(246, 206, 152))
            sheet.paste(thumb, (tx, ty), thumb)
            sd.text((tx + 80, ty + 180), f"{variant}_{e}", fill=(30, 30, 30), anchor="mm")

    sheet.save(QC_PATH, quality=92)
    print(f"Generated {len(EXPRS)*2} faces -> {OUT_DIR}")
    print(f"Saved QC sheet -> {QC_PATH}")

if __name__ == "__main__":
    main()
