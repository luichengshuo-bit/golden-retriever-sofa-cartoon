import os
import math
import struct
import zlib

W, H = 960, 960
img = bytearray(W * H * 3)

# Palette
BG_WALL      = (242, 237, 224)
BG_WAINS     = (222, 212, 196)
BG_FLOOR     = (184, 134, 88)
BG_PLANK     = (160, 114, 70)
FRAME_WOOD   = (92, 64, 45)
FRAME_ART    = (215, 195, 175)
SOFA_BASE    = (42, 86, 108)
SOFA_SHAD    = (26, 56, 74)
SOFA_FLAP    = (60, 115, 145)
FOAM_TAN     = (210, 160, 100)
FLUFF_WHITE  = (252, 252, 255)
FLUFF_SHAD   = (210, 222, 238)
DOG_GOLD     = (224, 148, 56)
DOG_CREAM    = (248, 222, 180)
DOG_NOSE     = (35, 30, 28)
OUTLINE      = (36, 28, 24)

def set_pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        idx = (y * W + x) * 3
        img[idx] = color[0]
        img[idx+1] = color[1]
        img[idx+2] = color[2]

def draw_rect(x0, y0, x1, y1, color):
    x_min, x_max = max(0, min(x0, x1)), min(W, max(x0, x1))
    y_min, y_max = max(0, min(y0, y1)), min(H, max(y0, y1))
    for y in range(y_min, y_max):
        row = (y * W + x_min) * 3
        r, g, b = color
        for x in range(x_min, x_max):
            img[row] = r
            img[row+1] = g
            img[row+2] = b
            row += 3

def draw_circle(cx, cy, radius, color):
    r2 = radius * radius
    y_min, y_max = max(0, cy - radius), min(H, cy + radius + 1)
    x_min, x_max = max(0, cx - radius), min(W, cx + radius + 1)
    for y in range(y_min, y_max):
        dy = y - cy
        dy2 = dy * dy
        for x in range(x_min, x_max):
            dx = x - cx
            if dx*dx + dy2 <= r2:
                set_pixel(x, y, color)

def draw_ellipse(cx, cy, rx, ry, color):
    y_min, y_max = max(0, cy - ry), min(H, cy + ry + 1)
    x_min, x_max = max(0, cx - rx), min(W, cx + rx + 1)
    rx2, ry2 = rx * rx, ry * ry
    for y in range(y_min, y_max):
        dy = y - cy
        dy2 = dy * dy * rx2
        for x in range(x_min, x_max):
            dx = x - cx
            if dx * dx * ry2 + dy2 <= rx2 * ry2:
                set_pixel(x, y, color)

def draw_poly(pts, color):
    if not pts: return
    min_y = max(0, min(p[1] for p in pts))
    max_y = min(H, max(p[1] for p in pts) + 1)
    for y in range(min_y, max_y):
        nodes = []
        j = len(pts) - 1
        for i in range(len(pts)):
            xi, yi = pts[i]
            xj, yj = pts[j]
            if (yi < y and yj >= y) or (yj < y and yi >= y):
                nodes.append(int(xi + (y - yi) / (yj - yi) * (xj - xi)))
            j = i
        nodes.sort()
        for i in range(0, len(nodes), 2):
            x1 = max(0, nodes[i])
            x2 = min(W, nodes[i+1] if i+1 < len(nodes) else nodes[i]+1)
            for x in range(x1, x2):
                set_pixel(x, y, color)

def ink_circle(cx, cy, r, color):
    draw_circle(cx, cy, r + 5, OUTLINE)
    draw_circle(cx, cy, r, color)

def ink_ellipse(cx, cy, rx, ry, color):
    draw_ellipse(cx, cy, rx + 5, ry + 5, OUTLINE)
    draw_ellipse(cx, cy, rx, ry, color)

def ink_poly(pts, color):
    expanded = []
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    for x, y in pts:
        dx, dy = x - cx, y - cy
        dist = math.hypot(dx, dy)
        if dist > 0.001:
            expanded.append((int(x + 5 * dx / dist), int(y + 5 * dy / dist)))
        else:
            expanded.append((x, y))
    draw_poly(expanded, OUTLINE)
    draw_poly(pts, color)

# --- SCENE RENDERING ---

# 1. Background Wall & Floor
draw_rect(0, 0, W, 580, BG_WALL)
draw_rect(0, 550, W, 580, BG_WAINS)
draw_rect(0, 580, W, H, BG_FLOOR)
for y in range(600, H, 45):
    draw_rect(0, y, W, y + 4, BG_PLANK)

# 2. Crooked Picture Frame
frame_pts = [(710, 110), (840, 130), (835, 270), (705, 250)]
draw_poly([(770, 0), (770, 110)], OUTLINE)
ink_poly(frame_pts, FRAME_WOOD)
draw_rect(730, 135, 815, 245, FRAME_ART)

# 3. Sofa Base & Side Cushions
draw_ellipse(480, 780, 360, 40, (10, 10, 10)) # Sofa floor shadow
ink_poly([(120, 420), (840, 420), (840, 760), (120, 760)], SOFA_BASE)
# Left and Right intact cushions
ink_ellipse(240, 580, 110, 140, SOFA_BASE)
ink_ellipse(720, 580, 110, 140, SOFA_BASE)

# 4. Center Crater & Torn Flaps
ink_ellipse(480, 600, 150, 120, SOFA_SHAD)
# Exposed Foam
ink_ellipse(480, 620, 90, 70, FOAM_TAN)
ink_circle(440, 640, 30, FOAM_TAN)
ink_circle(520, 640, 30, FOAM_TAN)
# Torn Fabric Flaps
ink_poly([(350, 520), (430, 580), (380, 650)], SOFA_FLAP)
ink_poly([(610, 520), (530, 580), (580, 650)], SOFA_FLAP)
ink_poly([(420, 720), (480, 680), (540, 720)], SOFA_FLAP)

# 5. Billowing Cotton Fluff Drifts
fluff_drifts = [
    (180, 680, 80), (240, 740, 95), (320, 780, 90),
    (640, 780, 90), (720, 740, 95), (780, 680, 80),
    (420, 810, 85), (540, 810, 85), (370, 840, 75), (590, 840, 75)
]
for fx, fy, fr in fluff_drifts:
    ink_circle(fx, fy - 10, fr, FLUFF_SHAD)
    ink_circle(fx, fy, fr - 8, FLUFF_WHITE)

# 6. Dog Body & Paws (Seated in Crater)
ink_ellipse(480, 620, 100, 110, DOG_GOLD) # Torso in pit
# Chest ruff
ink_ellipse(480, 530, 75, 65, DOG_CREAM)
# Paws neatly together
ink_circle(430, 690, 25, DOG_GOLD)
ink_circle(530, 690, 25, DOG_GOLD)
draw_circle(425, 695, 8, DOG_CREAM)
draw_circle(435, 695, 8, DOG_CREAM)
draw_circle(525, 695, 8, DOG_CREAM)
draw_circle(535, 695, 8, DOG_CREAM)

# 7. Dog Head & Floppy Ears
ink_ellipse(480, 420, 85, 80, DOG_GOLD)
ink_ellipse(400, 440, 35, 75, DOG_GOLD) # Left floppy ear
ink_ellipse(560, 440, 35, 75, DOG_GOLD) # Right floppy ear

# 8. Smug Innocent Face
# Eyebrows (raised innocent arch)
ink_poly([(435, 360), (455, 350), (475, 360)], DOG_GOLD)
ink_poly([(485, 360), (505, 350), (525, 360)], DOG_GOLD)
# Big expressive eyes with white catchlights
ink_circle(455, 385, 14, DOG_NOSE)
ink_circle(505, 385, 14, DOG_NOSE)
draw_circle(450, 380, 5, (255, 255, 255))
draw_circle(500, 380, 5, (255, 255, 255))
# Muzzle & Nose
ink_ellipse(480, 435, 45, 35, DOG_CREAM)
ink_circle(480, 425, 16, DOG_NOSE)
draw_circle(475, 420, 4, (255, 255, 255)) # Nose highlight
# Polite closed smile
draw_ellipse(480, 455, 20, 8, DOG_NOSE)
draw_ellipse(480, 453, 16, 6, DOG_CREAM)

# 9. Head Fluff Tuft (Single funny white tuft on top)
ink_circle(480, 335, 22, FLUFF_SHAD)
ink_circle(480, 340, 18, FLUFF_WHITE)

# 10. Floating Mid-Air Fluff Wisps (12+ instances)
wisps = [
    (280, 320, 18), (340, 220, 22), (200, 480, 15),
    (680, 240, 25), (760, 360, 18), (820, 480, 20),
    (320, 520, 16), (640, 520, 19), (380, 280, 14),
    (580, 280, 22), (500, 240, 16), (440, 220, 18)
]
for wx, wy, wr in wisps:
    ink_circle(wx, wy, wr, FLUFF_WHITE)

# --- PNG EXPORT ---
os.makedirs("/output", exist_ok=True)
out_path = "/output/entry.png"
try:
    with open(out_path, "wb") as f:
        pass
except OSError:
    out_path = "entry.png"

def make_chunk(tag, data):
    return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", 0xFFFFFFFF & zlib.crc32(tag + data))

raw_data = bytearray()
for y in range(H):
    raw_data.append(0)
    raw_data.extend(img[y*W*3:(y+1)*W*3])

compressed = zlib.compress(raw_data, level=6)
png_bytes = b"\x89PNG\r\n\x1a\n" + \
            make_chunk(b"IHDR", struct.pack("!IIBBBBB", W, H, 8, 2, 0, 0, 0)) + \
            make_chunk(b"IDAT", compressed) + \
            make_chunk(b"IEND", b"")

with open(out_path, "wb") as f:
    f.write(png_bytes)
print(f"Saved {out_path}")
