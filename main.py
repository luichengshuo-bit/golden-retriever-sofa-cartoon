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
SOFA_SHAD    = (24, 50, 68)
SOFA_FLAP    = (55, 105, 132)
FOAM_TAN     = (236, 212, 160)
FLUFF_WHITE  = (252, 253, 255)
FLUFF_SHAD   = (212, 224, 240)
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

def fluff_cloud(lobes):
    # Pass 1: Outline silhouette of entire multi-lobe cloud cluster
    for cx, cy, r in lobes:
        draw_circle(cx, cy, r + 4, OUTLINE)
    # Pass 2: Pale cool underside shadows
    for cx, cy, r in lobes:
        draw_circle(cx, cy + 4, r, FLUFF_SHAD)
    # Pass 3: Bright crisp white interior fill
    for cx, cy, r in lobes:
        draw_circle(cx, cy - 2, r - 2, FLUFF_WHITE)

# --- SCENE RENDERING ---

# 1. Background Wall & Wood Floor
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

# 3. Sofa Base, Armrests & Feet
draw_ellipse(480, 780, 380, 40, (15, 15, 15)) # Sofa floor shadow
# 4 Sofa Wooden Feet
for fx in [100, 150, 770, 820]:
    draw_rect(fx, 730, fx + 25, 765, FRAME_WOOD)
    draw_rect(fx - 2, 760, fx + 27, 770, OUTLINE)

# Main sofa base backing & body
ink_poly([(80, 390), (880, 390), (880, 740), (80, 740)], SOFA_BASE)

# Left & Right Armrests
ink_ellipse(120, 520, 55, 150, SOFA_BASE)
ink_ellipse(840, 520, 55, 150, SOFA_BASE)

# Intact Side Cushions
ink_ellipse(245, 560, 95, 140, SOFA_BASE)
ink_ellipse(715, 560, 95, 140, SOFA_BASE)

# 4. Center Burst Crater & Torn Flaps
ink_ellipse(480, 580, 145, 120, SOFA_SHAD)

# Exposed Foam Chunks
ink_ellipse(480, 610, 85, 60, FOAM_TAN)
ink_circle(425, 635, 28, FOAM_TAN)
ink_circle(535, 635, 28, FOAM_TAN)
ink_circle(480, 665, 22, FOAM_TAN)

# Torn Fabric Flaps & Dashed Stitching
ink_poly([(340, 490), (420, 570), (370, 640)], SOFA_FLAP)
ink_poly([(620, 490), (540, 570), (590, 640)], SOFA_FLAP)
ink_poly([(410, 690), (480, 660), (550, 690)], SOFA_FLAP)
# Stitching accents on flaps
for sx, sy in [(380, 530), (400, 550), (580, 530), (560, 550), (460, 675), (500, 675)]:
    draw_circle(sx, sy, 3, (255, 255, 255))

# 5. Billowing Fluff Clouds (Merger of overlapping lobes, NO internal black rings!)
fluff_cloud([
    (180, 680, 42), (220, 730, 48), (280, 770, 52), (340, 800, 45)
]) # Left floor drift
fluff_cloud([
    (780, 680, 42), (740, 730, 48), (680, 770, 52), (620, 800, 45)
]) # Right floor drift
fluff_cloud([
    (400, 790, 46), (480, 820, 52), (560, 790, 46), (440, 835, 38)
]) # Center floor mound
fluff_cloud([
    (310, 610, 36), (280, 660, 40), (350, 670, 38)
]) # Left side sofa spill
fluff_cloud([
    (650, 610, 36), (680, 660, 40), (610, 670, 38)
]) # Right side sofa spill

# 6. Dog Body, Feathered Tail & Paws (Seated proudly in crater)
# Fluffy Tail peeking to the left
ink_ellipse(370, 560, 45, 28, DOG_GOLD)
ink_ellipse(350, 545, 25, 20, DOG_CREAM)

# Torso & Chest Ruff
ink_ellipse(480, 600, 95, 105, DOG_GOLD)
ink_ellipse(480, 515, 72, 60, DOG_CREAM)

# Neat Front Paws together
ink_circle(435, 680, 24, DOG_GOLD)
ink_circle(525, 680, 24, DOG_GOLD)
draw_circle(428, 686, 7, DOG_CREAM)
draw_circle(442, 686, 7, DOG_CREAM)
draw_circle(518, 686, 7, DOG_CREAM)
draw_circle(532, 686, 7, DOG_CREAM)

# 7. Dog Head & Floppy Ears
ink_ellipse(480, 410, 82, 78, DOG_GOLD)
ink_ellipse(395, 435, 32, 72, DOG_GOLD) # Left floppy ear
ink_ellipse(565, 435, 32, 72, DOG_GOLD) # Right floppy ear

# 8. Smug Innocent Face (Sideways glancing eyes + catchlights)
# Raised innocent arched eyebrows
ink_poly([(435, 350), (455, 340), (475, 350)], DOG_GOLD)
ink_poly([(485, 350), (505, 340), (525, 350)], DOG_GOLD)

# Big expressive eyes looking slightly to the side ("innocent bystander")
ink_circle(458, 375, 13, DOG_NOSE)
ink_circle(502, 375, 13, DOG_NOSE)
draw_circle(462, 371, 5, (255, 255, 255)) # White catchlight offset
draw_circle(506, 371, 5, (255, 255, 255))

# Muzzle & Wet Black Nose with shine
ink_ellipse(480, 425, 42, 32, DOG_CREAM)
ink_circle(480, 415, 15, DOG_NOSE)
draw_circle(476, 411, 4, (255, 255, 255))

# Polite closed-mouth smile
draw_ellipse(480, 445, 18, 7, DOG_NOSE)
draw_ellipse(480, 443, 14, 5, DOG_CREAM)

# 9. Head Fluff Tuft (Jaunty 3-lobe cotton cluster on top of head)
fluff_cloud([
    (470, 315, 14), (490, 310, 16), (480, 295, 15)
])

# 10. Floating Mid-Air Fluff Wisps (8-10 charming multi-lobe clusters)
fluff_cloud([(270, 320, 14), (290, 305, 12)])
fluff_cloud([(330, 210, 16), (350, 225, 13)])
fluff_cloud([(190, 460, 12), (205, 445, 10)])
fluff_cloud([(690, 230, 18), (710, 215, 14)])
fluff_cloud([(770, 350, 15), (755, 335, 12)])
fluff_cloud([(830, 470, 16), (845, 455, 13)])
fluff_cloud([(310, 500, 13), (325, 515, 11)])
fluff_cloud([(650, 500, 14), (635, 515, 12)])
fluff_cloud([(585, 275, 15), (600, 260, 12)])
fluff_cloud([(395, 265, 14), (380, 250, 11)])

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
