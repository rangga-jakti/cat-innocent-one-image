#!/usr/bin/env python3
"""The Cat Is Innocent: a flat vector style picture drawn with pure Python.

A saintly orange cat sits with its eyes closed and its front paws tucked
into two oversized white oven mitts, as if that settled the matter. It
does not: a tipped paint can, a trail of red pawprints leading straight
to the cat, red paint on one ear tip and a red smear on one mitt tell
the whole story at thumbnail size.

The program writes one 1024x1024 PNG to /output/entry.png (override the
folder with MAKEFUN_OUTPUT_DIR). No third party packages: shapes are
rasterised at double size, box downsampled for smooth edges, and the PNG
is encoded with zlib and struct from the standard library.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2
W = SIZE * SS
H = SIZE * SS

# Palette: warm cream room, teal rug, orange cat, one loud red.
WALL = (246, 231, 199)
WALL_SHADE = (238, 216, 176)
FLOOR = (196, 141, 92)
FLOOR_LINE = (176, 120, 74)
BASEBOARD = (255, 248, 232)
SPOT = (252, 240, 205)
RUG = (42, 128, 128)
RUG_RING = (31, 104, 108)
CAT = (240, 144, 52)
CAT_DARK = (214, 110, 34)
CAT_CREAM = (255, 236, 205)
PINK = (244, 150, 150)
INK = (62, 42, 32)
RED = (214, 40, 40)
RED_DARK = (178, 28, 34)
MITT = (255, 252, 246)
MITT_SHADE = (232, 222, 205)
CAN = (120, 132, 140)
CAN_DARK = (92, 104, 112)
FRAME = (120, 78, 48)
PICTURE = (190, 220, 226)

canvas = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i:i + 3] = bytes(color)


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        span(y, int(x0 * SS), int(x1 * SS), color)


def ellipse(cx, cy, rx, ry, color):
    cy_i = int(cy * SS)
    ry_i = int(ry * SS)
    for y in range(cy_i - ry_i, cy_i + ry_i + 1):
        t = (y - cy_i) / max(1, ry_i)
        if abs(t) > 1:
            continue
        dx = int(rx * SS * math.sqrt(1 - t * t))
        span(y, int(cx * SS) - dx, int(cx * SS) + dx, color)


def polygon(points, color):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, int(nodes[i]), int(nodes[i + 1]), color)


def capsule(x1, y1, x2, y2, radius, color):
    r = radius * SS
    ax, ay, bx, by = x1 * SS, y1 * SS, x2 * SS, y2 * SS
    lo_x = int(min(ax, bx) - r)
    hi_x = int(max(ax, bx) + r)
    lo_y = int(min(ay, by) - r)
    hi_y = int(max(ay, by) + r)
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy or 1
    for y in range(lo_y, hi_y + 1):
        for x in range(lo_x, hi_x + 1):
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / length2))
            px, py = ax + t * dx, ay + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                put(x, y, color)


def arc(cx, cy, rx, ry, start_deg, end_deg, radius, color):
    steps = 40
    prev = None
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        point = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev is not None:
            capsule(prev[0], prev[1], point[0], point[1], radius, color)
        prev = point


def pawprint(cx, cy, scale, angle_deg, color):
    """One red pawprint: a pad and four toes, rotated as a group."""
    a = math.radians(angle_deg)
    cos_a, sin_a = math.cos(a), math.sin(a)

    def place(dx, dy):
        return (cx + (dx * cos_a - dy * sin_a) * scale,
                cy + (dx * sin_a + dy * cos_a) * scale)

    pad_x, pad_y = place(0, 9)
    ellipse(pad_x, pad_y, 16 * scale, 16 * scale, color)
    for dx, dy, r in ((-21, -7, 7), (-8, -16, 7.5), (8, -16, 7.5), (21, -7, 7)):
        toe_x, toe_y = place(dx, dy)
        ellipse(toe_x, toe_y, r * scale, r * scale, color)


def room():
    rect(0, 0, SIZE, 768, WALL)
    rect(0, 768, SIZE, SIZE, FLOOR)
    for x in range(-200, SIZE + 200, 170):
        capsule(x, 1024, x + 130, 768, 3, FLOOR_LINE)
    rect(0, 744, SIZE, 772, BASEBOARD)
    ellipse(640, 470, 360, 360, SPOT)
    # A crooked picture frame: the room noticed, even if the cat did not.
    polygon([(96, 120), (330, 92), (352, 300), (118, 328)], FRAME)
    polygon([(118, 140), (312, 116), (330, 282), (136, 306)], PICTURE)
    ellipse(222, 212, 62, 30, (90, 150, 170))
    polygon([(278, 212), (316, 184), (316, 240)], (90, 150, 170))
    ellipse(192, 204, 7, 7, INK)
    # Rug under the accused.
    ellipse(640, 906, 370, 96, RUG_RING)
    ellipse(640, 900, 348, 84, RUG)


def paint_can_and_trail():
    # Spilled red puddle first, then the can lying on its side.
    ellipse(196, 884, 150, 40, RED)
    ellipse(150, 866, 96, 30, RED)
    ellipse(272, 902, 92, 26, RED_DARK)
    polygon([(104, 724), (238, 700), (276, 862), (140, 888)], CAN)
    polygon([(112, 764), (246, 740), (258, 800), (124, 824)], CAT_CREAM)
    pawprint(184, 782, 0.9, 0, RED)
    ellipse(256, 782, 58, 82, CAN_DARK)
    ellipse(256, 782, 43, 67, RED)
    ellipse(244, 760, 17, 28, (232, 84, 76))


def trail():
    # Drawn last, in the foreground: the trail walks in a gentle curve
    # across the rug and stops right at the cat's clean hind paws.
    steps = [
        (336, 922, 1.55, 82),
        (432, 954, 1.6, 96),
        (524, 924, 1.65, 84),
    ]
    for x, y, scale, angle in steps:
        pawprint(x, y, scale, angle, RED)


def mitt(cx, cy, tilt, smear):
    """One oversized white oven mitt, quilted, with a red cuff."""
    a = math.radians(tilt)
    cos_a, sin_a = math.cos(a), math.sin(a)

    def place(dx, dy):
        return (cx + dx * cos_a - dy * sin_a, cy + dx * sin_a + dy * cos_a)

    # Thumb first so the palm overlaps its root. The paw points down,
    # so the cuff sits at the top, around the wrist.
    thumb = place(-62 if tilt < 0 else 62, 18)
    ellipse(thumb[0], thumb[1], 28, 44, MITT)
    ellipse(cx, cy, 60, 84, MITT)
    # Quilt diamonds, kept faint so the mitt still reads white.
    for dx in (-36, -12, 12, 36):
        p1 = place(dx - 16, -30)
        p2 = place(dx + 16, 58)
        capsule(p1[0], p1[1], p2[0], p2[1], 3, MITT_SHADE)
    # Cuff at the wrist, with a white stripe.
    cuff = [place(-56, -96), place(56, -96), place(60, -44), place(-60, -44)]
    polygon(cuff, RED)
    stripe = [place(-58, -58), place(58, -58), place(59, -46), place(-59, -46)]
    polygon(stripe, MITT)
    if smear:
        spot = place(26, 8)
        ellipse(spot[0], spot[1], 24, 17, RED)
        drip = place(40, 34)
        ellipse(drip[0], drip[1], 10, 18, RED)


def cat():
    # Tail curls around the rug, striped, tip flicked up at the end.
    arc(648, 812, 252, 92, 8, 168, 30, CAT)
    for angle in (28, 58, 88, 118, 146):
        a = math.radians(angle)
        x = 648 + 252 * math.cos(a)
        y = 812 + 92 * math.sin(a)
        capsule(x - 8, y - 24, x + 8, y + 24, 9, CAT_DARK)
    ellipse(904, 806, 34, 30, CAT)
    # Sitting body: a calm pear, cream belly, haunches either side.
    ellipse(512, 796, 104, 118, CAT)
    ellipse(772, 796, 104, 118, CAT)
    ellipse(642, 700, 196, 232, CAT)
    ellipse(642, 748, 138, 172, CAT_CREAM)
    # Ears, one tip dipped in red paint.
    polygon([(492, 330), (512, 168), (624, 262)], CAT)
    polygon([(792, 330), (772, 168), (660, 262)], CAT)
    polygon([(516, 306), (528, 214), (592, 268)], PINK)
    polygon([(768, 306), (756, 214), (692, 268)], PINK)
    ellipse(766, 196, 15, 20, RED)
    ellipse(756, 228, 8, 12, RED)
    # Head, round and composed.
    ellipse(642, 386, 198, 176, CAT)
    ellipse(642, 452, 118, 92, CAT_CREAM)
    # Forehead stripes.
    for dx in (-62, 0, 62):
        capsule(642 + dx, 232, 642 + dx, 282, 10, CAT_DARK)
    # Closed eyes: serene arcs, not a care in the world.
    arc(556, 382, 44, 30, 15, 165, 8, INK)
    arc(728, 382, 44, 30, 15, 165, 8, INK)
    # Brows lifted in mild surprise that anyone would ask.
    arc(556, 338, 40, 22, 200, 340, 6, CAT_DARK)
    arc(728, 338, 40, 22, 200, 340, 6, CAT_DARK)
    # Nose and the smallest possible smile.
    polygon([(624, 446), (660, 446), (642, 468)], PINK)
    arc(618, 472, 26, 18, 20, 150, 6, INK)
    arc(666, 472, 26, 18, 30, 160, 6, INK)
    # Cheek blush, plus one red dot the mitts failed to prevent.
    ellipse(508, 458, 34, 20, (248, 178, 150))
    ellipse(776, 458, 34, 20, (248, 178, 150))
    ellipse(792, 432, 13, 13, RED)
    # Whiskers.
    for side in (-1, 1):
        for dy, lift in ((-16, -14), (2, 0), (20, 16)):
            capsule(642 + side * 92, 452 + dy,
                    642 + side * 216, 452 + dy + lift, 4, INK)
    # Front legs go straight down into the mitts, held up like evidence
    # bags the cat prepared itself. One mitt carries a red smear.
    capsule(560, 640, 548, 742, 40, CAT)
    capsule(724, 640, 736, 742, 40, CAT)
    mitt(540, 806, -10, smear=False)
    mitt(748, 806, 10, smear=True)
    # Hind paws peek out at the base, clean and pointedly visible.
    ellipse(500, 914, 66, 30, CAT)
    ellipse(784, 914, 66, 30, CAT)
    for x in (478, 506, 534, 762, 790, 818):
        capsule(x, 896, x, 922, 5, CAT_DARK)
    # Tail wraps around the front of the rug, striped, tip by the paws.
    arc(642, 862, 306, 78, 24, 156, 26, CAT)
    for angle in (44, 72, 100, 128):
        a = math.radians(angle)
        x = 642 + 306 * math.cos(a)
        y = 862 + 78 * math.sin(a)
        capsule(x - 6, y - 20, x + 6, y + 20, 8, CAT_DARK)


def downsample():
    out = bytearray(SIZE * SIZE * 3)
    for y in range(SIZE):
        for x in range(SIZE):
            i = (y * SIZE + x) * 3
            for c in range(3):
                total = 0
                for dy in range(SS):
                    row = ((y * SS + dy) * W + x * SS) * 3 + c
                    total += canvas[row] + canvas[row + 3]
                out[i + c] = total // (SS * SS)
    return bytes(out)


def write_png(path, pixels):
    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    raw = b"".join(
        b"\x00" + pixels[y * SIZE * 3:(y + 1) * SIZE * 3]
        for y in range(SIZE)
    )
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as handle:
        handle.write(png)
    return len(png)


def main():
    room()
    paint_can_and_trail()
    cat()
    trail()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, downsample())
    assert size <= 1024 * 1024, size
    print(f"wrote {path}: {SIZE}x{SIZE}, {size} bytes")


if __name__ == "__main__":
    main()
