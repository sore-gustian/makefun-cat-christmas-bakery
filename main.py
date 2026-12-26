#!/usr/bin/env python3
"""A cat secretly running a Christmas bakery at 3 AM.

Flat illustration rendered with the standard library only: a huge orange
cat in a chef hat and apron holds a tray of gingerbread men behind the
counter of a dark teal night bakery, oven glowing, moon in the window,
one mouse customer paying with a coin. Deterministic output.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)


def line(x0, y0, x1, y1, c, thick=4):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        circle(x, y, thick // 2, c)


# 5x7 bitmap font, only the glyphs the signs need.
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "3": "11110 00001 00001 01110 00001 00001 11110",
    "-": "00000 00000 00000 01110 00000 00000 00000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text(s, cx, y, scale, c):
    width = len(s) * 6 * scale - scale
    x = cx - width // 2
    for ch in s:
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rect(x + rx * scale, y + ry * scale,
                         x + (rx + 1) * scale, y + (ry + 1) * scale, c)
        x += 6 * scale


# Palette: dark teal night against warm bakery gold and orange cat.
TEAL = (16, 52, 58)
TEAL_D = (10, 36, 42)
CREAM = (252, 240, 214)
GOLD = (255, 190, 84)
ORANGE = (238, 128, 44)
ORANGE_D = (196, 92, 28)
PINK = (244, 150, 150)
RED = (198, 48, 52)
GREEN = (46, 140, 84)
BROWN = (122, 72, 38)
DARK = (38, 30, 34)
WHITE = (255, 252, 246)


def background():
    rect(0, 0, W, H, TEAL)
    # Vertical wall stripes, subtle.
    for x in range(0, W, 128):
        rect(x, 0, x + 64, 820, TEAL_D)
    # Floor boards.
    rect(0, 820, W, H, (74, 48, 34))
    for y in range(820, H, 42):
        rect(0, y, W, y + 5, (54, 34, 24))
    # Garland with baubles across the top.
    for x in range(0, W, 16):
        y = 26 + int(20 * math.sin(x / 90.0))
        circle(x, y, 13, GREEN)
    for i, x in enumerate(range(48, W, 96)):
        y = 40 + int(20 * math.sin(x / 90.0))
        circle(x, y, 12, RED if i % 2 else GOLD)
        circle(x - 4, y - 4, 4, WHITE)
    # Hanging sign.
    rect(212, 66, 812, 184, BROWN)
    rect(228, 82, 796, 168, (94, 54, 30))
    text("MIDNIGHT BAKERY", 512, 92, 6, GOLD)
    text("OPEN 3 AM", 512, 140, 3, CREAM)
    line(280, 78, 280, 40, DARK, 5)
    line(744, 78, 744, 40, DARK, 5)


def oven():
    # Brick oven left, mouth glowing, loaves inside.
    rect(36, 430, 300, 830, (110, 58, 46))
    for y in range(450, 830, 46):
        rect(36, y, 300, y + 5, (84, 42, 34))
    for x in range(80, 300, 72):
        rect(x, 430, x + 5, 830, (84, 42, 34))
    ellipse(168, 620, 104, 128, DARK)
    ellipse(168, 632, 88, 110, (255, 122, 36))
    ellipse(168, 668, 66, 76, (255, 176, 64))
    for cx in (122, 168, 214):
        ellipse(cx, 700, 30, 18, (214, 140, 70))
        line(cx - 14, 692, cx + 14, 692, BROWN, 4)
    rect(36, 400, 300, 434, BROWN)
    text("HOT", 168, 452, 4, GOLD)


def window():
    # Round window right: moon, stars, snow.
    circle(856, 380, 128, BROWN)
    circle(856, 380, 112, (18, 30, 66))
    circle(896, 330, 34, CREAM)
    circle(880, 320, 30, (18, 30, 66))
    rng = random.Random(7)
    for _ in range(46):
        x = rng.randint(756, 956)
        y = rng.randint(280, 480)
        if (x - 856) ** 2 + (y - 380) ** 2 < 104 ** 2:
            circle(x, y, rng.randint(2, 4), WHITE)
    line(856, 268, 856, 492, BROWN, 8)
    line(744, 380, 968, 380, BROWN, 8)
    ellipse(856, 478, 104, 20, WHITE)


def gingerbread(cx, cy, s):
    circle(cx, cy - 26 * s, 15 * s, (168, 102, 52))
    ellipse(cx, cy + 12 * s, 17 * s, 24 * s, (168, 102, 52))
    line(cx - 30 * s, cy - 4 * s, cx + 30 * s, cy - 4 * s, (168, 102, 52), 11 * s)
    circle(cx - 5 * s, cy - 30 * s, 3 * s, WHITE)
    circle(cx + 5 * s, cy - 30 * s, 3 * s, WHITE)
    circle(cx, cy + 4 * s, 4 * s, RED)
    circle(cx, cy + 18 * s, 4 * s, GREEN)


def cat():
    # Tail curling up behind the counter, striped.
    for i in range(26):
        t = i / 25.0
        x = 742 + int(120 * math.sin(t * 2.2))
        y = 760 - int(300 * t)
        circle(x, y, 30, ORANGE if i % 4 < 2 else ORANGE_D)
    # Body and apron.
    ellipse(512, 700, 196, 210, ORANGE)
    poly([(420, 560), (604, 560), (648, 860), (376, 860)], CREAM)
    rect(420, 540, 604, 578, RED)
    text("BOSS", 512, 640, 5, RED)
    circle(512, 740, 26, GOLD)
    circle(512, 740, 18, (255, 214, 120))
    # Ears, then the big head.
    poly([(340, 400), (338, 250), (452, 330)], ORANGE)
    poly([(684, 400), (686, 250), (572, 330)], ORANGE)
    poly([(364, 372), (362, 292), (428, 340)], PINK)
    poly([(660, 372), (662, 292), (596, 340)], PINK)
    ellipse(512, 430, 196, 168, ORANGE)
    # Forehead and cheek stripes.
    for dx in (-64, 0, 64):
        line(512 + dx, 282, 512 + dx, 330, ORANGE_D, 13)
    for sx in (336, 688):
        line(sx, 430, sx + (44 if sx < 512 else -44), 446, ORANGE_D, 11)
        line(sx, 478, sx + (44 if sx < 512 else -44), 486, ORANGE_D, 11)
    # Muzzle, nose, smug closed-eye grin: caught, and proud of it.
    ellipse(512, 512, 104, 66, CREAM)
    poly([(488, 486), (536, 486), (512, 514)], RED)
    line(512, 514, 512, 532, DARK, 5)
    for sx in (-1, 1):
        pts = [(512 + sx * int(58 * math.sin(a)), 550 - int(20 * math.sin(a)))
               for a in [i / 10.0 for i in range(11)]]
        for a, b in zip(pts, pts[1:]):
            line(a[0], a[1], b[0], b[1], DARK, 6)
    for sx in (-1, 1):  # happy shut eyes, arcs
        cx = 512 + sx * 92
        pts = [(cx + int(38 * math.cos(a)), 424 - int(24 * math.sin(a)))
               for a in [i / 12.0 * math.pi for i in range(13)]]
        for a, b in zip(pts, pts[1:]):
            line(a[0], a[1], b[0], b[1], DARK, 9)
        circle(512 + sx * 132, 492, 20, PINK)  # blush
    for sx in (-1, 1):  # whiskers
        for dy in (-14, 4, 22):
            line(512 + sx * 70, 500 + dy, 512 + sx * 196, 488 + dy * 2, WHITE, 4)
    # Chef hat, tilted, with a holly sprig.
    rect(408, 252, 616, 306, WHITE)
    circle(440, 252, 62, WHITE)
    circle(512, 226, 76, WHITE)
    circle(584, 252, 62, WHITE)
    rect(408, 292, 616, 306, (226, 220, 204))
    circle(604, 268, 13, RED)
    circle(626, 252, 11, RED)
    ellipse(588, 244, 20, 10, GREEN)
    ellipse(632, 278, 20, 10, GREEN)
    # Arms: left holds the tray high, right waves a rolling pin.
    line(356, 640, 252, 540, ORANGE, 56)
    circle(246, 532, 34, ORANGE)
    ellipse(246, 512, 128, 22, (170, 176, 188))
    ellipse(246, 504, 128, 20, (206, 212, 224))
    for cx in (168, 246, 324):
        gingerbread(cx, 452, 1)
    line(668, 640, 796, 520, ORANGE, 56)
    circle(802, 512, 34, ORANGE)
    line(802, 512, 884, 408, BROWN, 34)
    line(884, 408, 912, 372, (170, 110, 62), 20)


def counter():
    rect(96, 806, 928, 846, BROWN)
    rect(120, 846, 904, 1024, (94, 54, 30))
    for x in range(180, 904, 120):
        rect(x, 846, x + 6, 1024, (74, 40, 22))
    # Display cakes under glass domes on the counter.
    for cx, icing in ((220, PINK), (512, RED), (804, CREAM)):
        ellipse(cx, 806, 74, 16, (206, 212, 224))
        rect(cx - 52, 748, cx + 52, 800, (238, 196, 130))
        rect(cx - 52, 748, cx + 52, 772, icing)
        circle(cx, 736, 13, RED)
        circle(cx - 30, 760, 7, GREEN)
        circle(cx + 30, 760, 7, GOLD)
    # Flour paw prints marching across the counter: the secret, exposed.
    for i, cx in enumerate(range(330, 760, 72)):
        cy = 826 + (10 if i % 2 else -4)
        ellipse(cx, cy, 13, 10, WHITE)
        for dx in (-14, -5, 5, 14):
            circle(cx + dx, cy - 14, 5, WHITE)
    text("NO HUMANS", 512, 920, 6, GOLD)
    line(300, 948, 724, 902, RED, 10)


def mouse_customer():
    # One mouse on a stool, paying a gold coin, scarf on.
    rect(852, 880, 884, 1000, BROWN)
    ellipse(868, 876, 56, 14, BROWN)
    ellipse(868, 800, 52, 66, (150, 152, 168))
    circle(868, 716, 44, (150, 152, 168))
    circle(832, 682, 24, (150, 152, 168))
    circle(904, 682, 24, (150, 152, 168))
    circle(832, 682, 13, PINK)
    circle(904, 682, 13, PINK)
    ellipse(868, 736, 26, 18, CREAM)
    circle(868, 724, 7, RED)
    circle(850, 706, 6, DARK)
    circle(886, 706, 6, DARK)
    rect(824, 748, 912, 776, RED)
    line(896, 776, 920, 836, RED, 22)
    line(826, 796, 762, 756, (150, 152, 168), 20)
    circle(756, 750, 24, GOLD)
    circle(756, 750, 16, (255, 214, 120))
    text("3", 756, 738, 3, BROWN)
    for i in range(18):
        t = i / 17.0
        circle(916 + int(56 * math.sin(t * 3.0)), 856 + int(90 * t), 7, PINK)


def grain():
    # Seeded flour dust and print grain; also lands the file size.
    rng = random.Random(20261226)
    for _ in range(95000):
        x = rng.randrange(W)
        y = rng.randrange(H)
        i = (y * W + x) * 3
        d = rng.randint(-18, 18)
        for k in range(3):
            px[i + k] = max(0, min(255, px[i + k] + d))
    for _ in range(320):
        circle(rng.randrange(W), rng.randrange(240, H), rng.randint(1, 3), WHITE)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    background()
    oven()
    window()
    cat()
    counter()
    mouse_customer()
    grain()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
