#!/usr/bin/env python3
"""Under Oath, Under Water: one flat picture drawn with pure Python.

A serene orange cat raises one paw and swears it is innocent. The
goldfish bowl stuck on its head, ears poking up into the water, the
fish still swimming inside, and the wet pawprint below say otherwise.
No text: the single clue carries the joke at thumbnail size.

Writes one 1024x1024 PNG to /output/entry.png (override the folder
with MAKEFUN_OUTPUT_DIR). Standard library only: shapes are
rasterised at double size, box downsampled for smooth edges, and the
PNG is encoded with zlib and struct.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2
W = SIZE * SS
H = SIZE * SS

CREAM = (248, 234, 201)
SPOT = (252, 242, 214)
INK = (35, 28, 24)
CAT = (243, 146, 55)
CAT_DARK = (205, 105, 32)
PINK = (246, 158, 148)
GLASS = (222, 242, 248)
WATER = (92, 190, 232)
WATER_DARK = (58, 150, 205)
FISH = (247, 140, 40)
FISH_DARK = (214, 102, 28)
DROP = (92, 180, 225)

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
    steps = 48
    prev = None
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        point = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev is not None:
            capsule(prev[0], prev[1], point[0], point[1], radius, color)
        prev = point


def outlined_ellipse(cx, cy, rx, ry, color, width=7):
    ellipse(cx, cy, rx + width, ry + width, INK)
    ellipse(cx, cy, rx, ry, color)


def outlined_polygon(points, color, width=7):
    polygon(points, color)
    for i in range(len(points)):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % len(points)]
        capsule(x1, y1, x2, y2, width, INK)


def outlined_capsule(x1, y1, x2, y2, radius, color, width=7):
    capsule(x1, y1, x2, y2, radius + width, INK)
    capsule(x1, y1, x2, y2, radius, color)


def droplet(cx, cy, scale):
    polygon([(cx, cy - 26 * scale), (cx + 15 * scale, cy + 8 * scale),
             (cx - 15 * scale, cy + 8 * scale)], DROP)
    ellipse(cx, cy + 8 * scale, 15 * scale, 12 * scale, DROP)
    ellipse(cx - 5 * scale, cy + 4 * scale, 4 * scale, 6 * scale, GLASS)


def wet_pawprint(cx, cy, scale, color):
    ellipse(cx, cy + 16 * scale, 30 * scale, 22 * scale, color)
    for dx, dy, r in ((-38, -8, 11), (-14, -22, 12), (12, -22, 12),
                      (36, -8, 11)):
        ellipse(cx + dx * scale, cy + dy * scale, r * scale, r * scale, color)


def ear(cx, flip):
    """One ear poking up through the bowl rim into the water."""
    points = [(cx - 62, 238), (cx - 34 * flip, 52), (cx + 58, 196),
              (cx + 52, 238)]
    outlined_polygon(points, CAT)
    inner = [(cx - 30, 205), (cx - 24 * flip, 96), (cx + 28, 182)]
    polygon(inner, PINK)
    for y in (128, 164):
        capsule(cx - 22, y, cx + 22, y + 6, 7, CAT_DARK)


def fish(cx, cy):
    # Tail, body, fins, eye: the witness, still swimming.
    outlined_polygon([(cx - 58, cy), (cx - 122, cy - 46),
                      (cx - 104, cy), (cx - 122, cy + 48)], FISH, 5)
    outlined_ellipse(cx, cy, 72, 44, FISH, 5)
    outlined_polygon([(cx - 8, cy - 38), (cx + 24, cy - 74),
                      (cx + 46, cy - 34)], FISH, 5)
    outlined_polygon([(cx + 2, cy + 34), (cx + 34, cy + 66),
                      (cx + 52, cy + 28)], FISH, 5)
    arc(cx + 34, cy, 22, 34, 110, 250, 5, FISH_DARK)
    ellipse(cx + 48, cy - 8, 7, 7, INK)
    for dx in (-28, -4, 20):
        arc(cx + dx, cy + 4, 16, 24, 100, 260, 4, FISH_DARK)


def bowl():
    # Glass body, water with a flat surface, rim on top.
    outlined_ellipse(545, 282, 302, 196, GLASS, 8)
    ellipse(545, 318, 278, 158, WATER)
    rect(272, 208, 818, 330, WATER)
    ellipse(545, 208, 273, 26, WATER)
    # Ears submerged: orange blocks under the surface, tips above rim.
    rect(340, 196, 478, 244, CAT)
    rect(612, 196, 750, 244, CAT)
    capsule(340, 244, 478, 244, 6, INK)
    capsule(612, 244, 750, 244, 6, INK)
    capsule(356, 222, 420, 222, 8, CAT_DARK)
    capsule(640, 222, 706, 222, 8, CAT_DARK)
    # Water surface line and ripples, redrawn over the ears.
    capsule(278, 208, 812, 208, 5, WATER_DARK)
    for x, y in ((330, 258), (700, 252), (640, 398), (356, 402)):
        arc(x, y, 34, 9, 15, 165, 4, WATER_DARK)
    for x, y, r in ((700, 330, 9), (724, 364, 12), (688, 372, 7),
                    (336, 336, 8), (360, 372, 6)):
        arc(x, y, r, r, 0, 360, 4, WATER_DARK)
    fish(545, 330)
    # Bowl outline and rim last so the glass reads as one object.
    arc(545, 282, 302, 196, 0, 360, 8, INK)
    ellipse(545, 112, 282, 40, GLASS)
    arc(545, 112, 282, 40, 0, 360, 8, INK)
    arc(545, 112, 238, 28, 0, 360, 4, WATER_DARK)
    # Ear tips last, poking up through the rim into the bowl.
    ear(408, 1)
    ear(682, -1)
    # Glass shine down the left side.
    arc(318, 292, 52, 128, 100, 215, 10, (255, 255, 255))


def cat_body():
    # Raised oath arm first, behind the paw pads.
    outlined_capsule(300, 820, 212, 500, 58, CAT, 8)
    # Body: one calm orange mass under the bowl, flat base line.
    outlined_ellipse(590, 700, 292, 202, CAT, 8)
    rect(300, 700, 880, 902, CAT)
    capsule(300, 902, 880, 902, 7, INK)
    capsule(232, 902, 908, 902, 7, INK)
    # Side stripes, kept inside the body silhouette.
    for x, y, tilt in ((392, 556, 18), (384, 626, 14), (792, 566, -18),
                       (800, 656, -14), (786, 766, -12)):
        capsule(x - 34, y, x + 34, y + tilt, 11, CAT_DARK)
    # Forehead stripes peeking under the bowl.
    for dx in (-70, 0, 70):
        polygon([(590 + dx - 16, 486), (590 + dx + 16, 486),
                 (590 + dx, 548)], CAT_DARK)
    # Serene closed eyes.
    arc(462, 590, 46, 34, 15, 165, 8, INK)
    arc(718, 590, 46, 34, 15, 165, 8, INK)
    # Nose and the smallest possible smile.
    polygon([(572, 646), (608, 646), (590, 668)], PINK)
    arc(564, 672, 28, 20, 20, 150, 7, INK)
    arc(616, 672, 28, 20, 30, 160, 7, INK)
    arc(590, 742, 52, 18, 25, 155, 6, CAT_DARK)
    # Whiskers, long and unbothered.
    for side in (-1, 1):
        for dy, lift in ((-18, -16), (2, 0), (22, 18)):
            capsule(590 + side * 96, 692 + dy,
                    590 + side * 252, 692 + dy + lift, 5, INK)
    # Tucked front paw at the base and one leg line.
    arc(452, 902, 92, 58, 180, 360, 7, INK)
    capsule(742, 812, 742, 902, 7, INK)


def oath_paw():
    # The raised paw, pads to the viewer, swearing innocence.
    outlined_ellipse(196, 428, 64, 84, CAT, 8)
    ellipse(196, 462, 34, 28, PINK)
    arc(196, 462, 34, 28, 0, 360, 5, INK)
    for dx, dy in ((-38, 392), (-13, 376), (14, 376), (40, 396)):
        ellipse(196 + dx, dy, 14, 18, PINK)
        arc(196 + dx, dy, 14, 18, 0, 360, 4, INK)


def scene():
    rect(0, 0, SIZE, SIZE, CREAM)
    ellipse(545, 500, 470, 470, SPOT)
    cat_body()
    bowl()
    oath_paw()
    # The evidence trail: droplets and one wet pawprint.
    droplet(168, 856, 1.0)
    droplet(150, 936, 0.8)
    droplet(934, 836, 0.9)
    droplet(902, 930, 0.75)
    droplet(742, 952, 0.55)
    wet_pawprint(545, 952, 1.15, CAT_DARK)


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
    scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, downsample())
    assert size <= 1024 * 1024, size
    print(f"wrote {path}: {SIZE}x{SIZE}, {size} bytes")


if __name__ == "__main__":
    main()
