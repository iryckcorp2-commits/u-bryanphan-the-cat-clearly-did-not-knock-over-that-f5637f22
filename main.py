#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

One original square picture drawn entirely in code (stdlib only):
a calm orange tabby sitting beside a freshly tipped-over coffee mug,
coffee spreading across the table, wearing its most innocent face.
Deterministic: writes /output/entry.png (1024x1024) when /output
exists, otherwise ./entry.png next to this file.
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor
W = H = 1024
CW, CH = W * S, H * S
canvas = [bytearray(CW * 3) for _ in range(CH)]


def px(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        row = canvas[y]
        row[x * 3:x * 3 + 3] = bytes(c)


def fill_rect(x0, y0, x1, y1, c):
    x0, y0 = max(0, int(x0 * S)), max(0, int(y0 * S))
    x1, y1 = min(CW, int(x1 * S)), min(CH, int(y1 * S))
    seg = bytes(c) * (x1 - x0)
    for y in range(y0, y1):
        canvas[y][x0 * 3:x1 * 3] = seg


def ellipse(cx, cy, rx, ry, c):
    for y in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((y / S) - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = int((cx - dx) * S), int((cx + dx) * S)
        seg = bytes(c) * max(0, x1 - x0)
        if 0 <= y < CH:
            canvas[y][max(0, x0) * 3:x1 * 3] = seg


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def polygon(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys) * S), int(max(ys) * S) + 1):
        fy = y / S
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= fy < y2) or (y2 <= fy < y1):
                xs.append(x1 + (fy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            x0, x1 = int(xs[i] * S), int(xs[i + 1] * S)
            if 0 <= y < CH and x1 > x0:
                canvas[y][max(0, x0) * 3:x1 * 3] = bytes(c) * (x1 - x0)


def thick_line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def arc(cx, cy, r, a0, a1, w, c):
    steps = max(8, int(abs(a1 - a0) * r * S / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), w / 2, c)


# palette
WALL = (250, 238, 214)
WALL2 = (244, 224, 186)
TABLE = (176, 124, 78)
TABLE_D = (150, 102, 60)
ORANGE = (238, 150, 62)
ORANGE_D = (205, 112, 38)
CREAM = (255, 246, 230)
PINK = (244, 150, 160)
INK = (52, 40, 34)
MUG = (62, 128, 168)
MUG_D = (44, 98, 132)
COFFEE = (74, 44, 26)
COFFEE_L = (110, 72, 42)

# room: wall + window light + table
fill_rect(0, 0, W, H, WALL)
fill_rect(0, 640, W, H, TABLE)
fill_rect(0, 640, W, 656, TABLE_D)
for i in range(6):
    fill_rect(0, 700 + i * 52, W, 704 + i * 52, TABLE_D)
fill_rect(700, 70, 950, 360, (214, 236, 248))
fill_rect(700, 70, 950, 86, WALL2)
fill_rect(700, 344, 950, 360, WALL2)
fill_rect(700, 70, 716, 360, WALL2)
fill_rect(934, 70, 950, 360, WALL2)
fill_rect(817, 70, 833, 360, WALL2)
circle(880, 140, 34, (255, 214, 92))
ellipse(770, 300, 70, 26, (255, 255, 255))
ellipse(880, 320, 56, 20, (255, 255, 255))
# picture frame on wall
fill_rect(80, 90, 300, 300, WALL2)
fill_rect(100, 110, 280, 280, (255, 250, 238))
circle(190, 185, 44, ORANGE)
polygon([(158, 160), (166, 116), (192, 146)], ORANGE)
polygon([(222, 160), (214, 116), (188, 146)], ORANGE)
circle(174, 180, 6, INK)
circle(206, 180, 6, INK)
arc(190, 196, 16, 0.15 * math.pi, 0.85 * math.pi, 5, INK)

# coffee puddle first (under mug, spreading toward cat)
ellipse(720, 828, 230, 52, COFFEE)
ellipse(560, 852, 120, 30, COFFEE)
ellipse(880, 800, 90, 24, COFFEE)
ellipse(700, 818, 150, 30, COFFEE_L)
ellipse(470, 876, 46, 13, COFFEE)
circle(905, 862, 12, COFFEE)
circle(640, 890, 9, COFFEE)
# paw prints walking away from the scene
for (x, y, r) in [(520, 900, 13), (452, 928, 12), (388, 950, 11)]:
    ellipse(x, y, r, r * 0.8, COFFEE)
    for dx in (-r, -r / 3, r / 3, r):
        circle(x + dx, y - r * 0.95, r * 0.34, COFFEE)

# tipped mug on its side, mouth facing the puddle
polygon([(742, 700), (884, 742), (852, 838), (716, 792)], MUG)
polygon([(742, 700), (884, 742), (872, 776), (734, 734)], MUG_D)
ellipse(858, 790, 26, 50, (240, 248, 252))
ellipse(858, 790, 17, 38, COFFEE)
arc(742, 742, 44, 0.55 * math.pi, 1.55 * math.pi, 17, MUG_D)
thick_line(760, 724, 830, 746, 10, (255, 255, 255))

# cat shadow
ellipse(360, 884, 230, 34, (140, 94, 54))

# tail curling around, tip up, totally relaxed
arc(150, 800, 95, -0.4 * math.pi, 0.75 * math.pi, 46, ORANGE)
arc(150, 800, 95, 0.35 * math.pi, 0.75 * math.pi, 46, ORANGE_D)

# body sitting upright
ellipse(360, 700, 185, 205, ORANGE)
ellipse(360, 745, 112, 150, CREAM)
# haunches + front legs + paws (neatly together, nowhere near the mug)
ellipse(215, 845, 88, 52, ORANGE)
ellipse(505, 845, 88, 52, ORANGE)
fill_rect(300, 760, 348, 872, ORANGE)
fill_rect(374, 760, 422, 872, ORANGE)
ellipse(324, 876, 40, 20, CREAM)
ellipse(398, 876, 40, 20, CREAM)
for x in (310, 324, 338, 384, 398, 412):
    thick_line(x, 864, x, 884, 4, ORANGE_D)
# body stripes
for (x, y) in [(205, 640), (198, 700), (515, 640), (522, 700)]:
    thick_line(x - 26, y, x + 26, y + 14, 13, ORANGE_D)

# head
polygon([(238, 392), (258, 268), (348, 348)], ORANGE)
polygon([(482, 392), (462, 268), (372, 348)], ORANGE)
polygon([(262, 372), (274, 302), (326, 350)], PINK)
polygon([(458, 372), (446, 302), (394, 350)], PINK)
circle(360, 440, 152, ORANGE)
ellipse(360, 512, 92, 66, CREAM)
# forehead stripes
for dx in (-52, 0, 52):
    thick_line(360 + dx, 300, 360 + dx, 348, 14, ORANGE_D)
# innocent wide eyes, looking up and away from the mug
for cx in (296, 424):
    circle(cx, 438, 37, (255, 255, 255))
    circle(cx - 13, 424, 19, (70, 140, 90))
    circle(cx - 15, 422, 10, INK)
    circle(cx - 21, 414, 6, (255, 255, 255))
    arc(cx, 430, 40, 1.08 * math.pi, 1.92 * math.pi, 7, INK)
# raised brows of pure innocence
arc(296, 392, 34, 1.15 * math.pi, 1.85 * math.pi, 8, ORANGE_D)
arc(424, 392, 34, 1.15 * math.pi, 1.85 * math.pi, 8, ORANGE_D)
# nose + tiny mouth
polygon([(344, 500), (376, 500), (360, 518)], PINK)
arc(344, 516, 17, 0.05 * math.pi, 0.95 * math.pi, 6, INK)
arc(376, 516, 17, 0.05 * math.pi, 0.95 * math.pi, 6, INK)
# blush + whiskers
ellipse(248, 500, 30, 16, (248, 178, 168))
ellipse(472, 500, 30, 16, (248, 178, 168))
for (x1, y1, x2, y2) in [(268, 498, 168, 478), (268, 518, 172, 524),
                         (452, 498, 552, 478), (452, 518, 548, 524)]:
    thick_line(x1, y1, x2, y2, 5, (255, 255, 255))
# halo of innocence
arc(360, 238, 74, 0, 2 * math.pi, 13, (255, 205, 64))

# caption band
fill_rect(0, 930, W, H, INK)
FONT = {
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    ' ': ["00000"] * 7,
}
text = "CLEARLY NOT ME"
scale = 7
tw = len(text) * 6 * scale - scale
x = (W - tw) // 2
for ch in text:
    glyph = FONT[ch]
    for gy, row in enumerate(glyph):
        for gx, bit in enumerate(row):
            if bit == '1':
                fill_rect(x + gx * scale, 952 + gy * scale,
                          x + (gx + 1) * scale, 952 + (gy + 1) * scale,
                          (255, 246, 230))
    x += 6 * scale


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        r0, r1 = canvas[2 * y], canvas[2 * y + 1]
        for x in range(W):
            for ch in range(3):
                i = (2 * x) * 3 + ch
                j = (2 * x + 1) * 3 + ch
                raw.append((r0[i] + r0[j] + r1[i] + r1[j]) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    out = "/output/entry.png" if os.path.isdir("/output") else \
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    write_png(out)
    print(out)
