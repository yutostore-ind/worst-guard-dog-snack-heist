#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

Wordless sight gag, drawn with the Python standard library only:
a dopey guard dog (cap + star badge) proudly holds a sack wide open
while a tiny raccoon on the kitchen counter tosses cookies into it.
Writes a 1024x1024 PNG to /output/entry.png. No text anywhere.
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor for smooth edges
W = H = 1024
PW, PH = W * S, H * S
buf = bytearray(PW * PH * 3)

INK = (43, 32, 28)
WALL = (255, 238, 214)
TILE = (244, 219, 184)
WOOD = (146, 92, 54)
WOOD_D = (116, 70, 40)
CABINET = (38, 128, 128)
CABINET_D = (28, 102, 104)
DOG = (232, 164, 76)
DOG_D = (198, 128, 52)
CREAM = (255, 232, 190)
EAR = (150, 90, 44)
PINK = (244, 130, 150)
TONGUE = (238, 110, 130)
NAVY = (35, 55, 110)
GOLD = (250, 200, 60)
GRAY = (128, 138, 150)
GRAY_D = (92, 100, 114)
MASK = (45, 48, 58)
FACE = (232, 236, 240)
SACK = (176, 132, 82)
SACK_D = (140, 100, 58)
COOKIE = (205, 145, 80)
CHIP = (92, 56, 32)
GLASS = (190, 225, 235)
WHITE = (255, 255, 255)


def put(x, y, c):
    if 0 <= x < PW and 0 <= y < PH:
        i = (y * PW + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(PH, y1)):
        i = (y * PW + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, ang=0.0, ow=0):
    if ow:
        ellipse(cx, cy, rx + ow, ry + ow, INK, ang)
    ca, sa = math.cos(ang), math.sin(ang)
    ext = math.hypot(rx, ry) + 2
    for py in range(int((cy - ext) * S), int((cy + ext) * S)):
        dy = py / S - cy
        for px in range(int((cx - ext) * S), int((cx + ext) * S)):
            dx = px / S - cx
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                put(px, py, c)


def circle(cx, cy, r, c, ow=0):
    ellipse(cx, cy, r, r, c, 0.0, ow)


def capsule(x0, y0, x1, y1, r, c, ow=0):
    if ow:
        capsule(x0, y0, x1, y1, r + ow, INK)
    vx, vy = x1 - x0, y1 - y0
    L2 = vx * vx + vy * vy or 1.0
    lo_x, hi_x = min(x0, x1) - r - 2, max(x0, x1) + r + 2
    lo_y, hi_y = min(y0, y1) - r - 2, max(y0, y1) + r + 2
    for py in range(int(lo_y * S), int(hi_y * S)):
        y = py / S
        for px in range(int(lo_x * S), int(hi_x * S)):
            x = px / S
            t = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / L2))
            if (x - x0 - t * vx) ** 2 + (y - y0 - t * vy) ** 2 <= r * r:
                put(px, py, c)


def poly(pts, c, ow=0):
    ys = [p[1] for p in pts]
    for py in range(int(min(ys) * S), int(max(ys) * S)):
        y = py / S
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) / (y1 - y0) * (x1 - x0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for px in range(int(a * S), int(b * S)):
                put(px, py, c)
    if ow:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            capsule(x0, y0, x1, y1, ow / 2, INK)


def arc(cx, cy, r, a0, a1, width, c):
    steps = max(8, int(abs(a1 - a0) * r / 6))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], width / 2, c)
        prev = p


def rrect(x0, y0, x1, y1, r, c, ow=0):
    if ow:
        rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, INK)
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def star(cx, cy, r, c, ow=3):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, c, ow)


def cookie(cx, cy, r, ang=0.0):
    circle(cx, cy, r, COOKIE, ow=5)
    for dx, dy in ((-0.4, -0.3), (0.35, -0.45), (0.05, 0.1),
                   (-0.45, 0.4), (0.5, 0.35), (0.0, -0.65)):
        ca, sa = math.cos(ang), math.sin(ang)
        circle(cx + (dx * ca - dy * sa) * r, cy + (dx * sa + dy * ca) * r,
               r * 0.16, CHIP)


def donut(cx, cy, r):
    circle(cx, cy, r, COOKIE, ow=5)
    ellipse(cx, cy - r * 0.12, r * 0.82, r * 0.72, PINK)
    circle(cx, cy, r * 0.34, WALL, ow=4)
    for dx, dy, c in ((-0.5, -0.4, WHITE), (0.45, -0.5, GOLD),
                      (0.6, 0.25, (90, 200, 220)), (-0.55, 0.3, GOLD)):
        capsule(cx + dx * r - 6, cy + dy * r, cx + dx * r + 6, cy + dy * r, 3.5, c)


def draw():
    # ---- kitchen: wall, counter, cabinets (kept plain) ----
    rect(0, 0, W, 548, WALL)
    for x in range(64, W, 128):                     # faint tile seams
        rect(x, 0, x + 3, 548, TILE)
    rect(0, 180, W, 183, TILE)
    rect(0, 360, W, 363, TILE)
    rect(0, 548, W, 596, WOOD)                      # counter slab
    rect(0, 548, W, 560, WOOD_D)
    rect(0, 596, W, H, CABINET)
    for x in (40, 360, 680):                        # cabinet doors
        rrect(x, 640, x + 290, 980, 18, CABINET_D)
        rrect(x + 14, 654, x + 276, 966, 14, CABINET)
        circle(x + 145, 690, 11, GOLD, ow=3)        # knobs

    # ---- snacks waiting on the counter (right side) ----
    rrect(868, 402, 986, 548, 26, GLASS, ow=6)      # cookie jar
    cookie(905, 505, 34, 0.4)
    cookie(952, 470, 32, 1.2)
    cookie(912, 448, 30, 2.1)
    ellipse(927, 402, 62, 14, GLASS, ow=5)          # jar mouth, wide open
    donut(812, 512, 36)                             # donut by the jar

    # ---- raccoon: tiny thief standing on the counter ----
    # ringed tail curling out behind
    for i, (tx, ty, tr) in enumerate(((790, 520, 42), (838, 478, 44),
                                      (858, 420, 42), (848, 362, 38))):
        circle(tx, ty, tr, GRAY if i % 2 == 0 else GRAY_D, ow=5)
    ellipse(705, 468, 78, 86, GRAY, ow=6)           # body
    ellipse(705, 492, 48, 58, FACE)                 # belly
    ellipse(668, 548, 34, 15, GRAY_D, ow=5)         # feet on the counter
    ellipse(744, 548, 34, 15, GRAY_D, ow=5)
    capsule(762, 448, 812, 398, 21, GRAY, ow=5)     # arm up, holding donut
    donut(828, 378, 34)
    capsule(650, 442, 592, 414, 21, GRAY, ow=5)     # tossing arm, flung out
    circle(588, 412, 24, GRAY_D, ow=5)              # paw just released
    # head with mask and stuffed cheeks
    poly([(648, 300), (636, 238), (688, 268)], GRAY, ow=5)   # ears
    poly([(762, 300), (774, 238), (722, 268)], GRAY, ow=5)
    poly([(652, 288), (648, 256), (676, 274)], PINK)
    poly([(758, 288), (762, 256), (734, 274)], PINK)
    circle(705, 338, 88, GRAY, ow=6)
    ellipse(705, 330, 86, 46, MASK, ang=-0.06)      # bandit mask
    ellipse(648, 392, 40, 34, FACE, ow=4)           # bulging stuffed cheeks
    ellipse(762, 392, 40, 34, FACE, ow=4)
    ellipse(705, 398, 46, 34, FACE)                 # muzzle
    circle(676, 332, 17, WHITE)                     # eyes glancing at the sack
    circle(734, 332, 17, WHITE)
    circle(668, 340, 8.5, INK)
    circle(726, 340, 8.5, INK)
    ellipse(705, 386, 15, 11, INK)                  # nose
    arc(705, 396, 30, 0.25, math.pi - 0.25, 7, INK)  # smug grin
    cookie(648, 392, 17, 0.7)                       # cookie poking from cheek

    # ---- cookies arcing down into the sack ----
    for i in range(9):                              # dotted flight path
        t = i / 8
        x = 580 - 62 * t
        y = 428 + 300 * t * t
        if i % 2 == 0:
            circle(x + 26, y - 18, 5, WOOD_D)
    cookie(588, 472, 30, 0.5)
    cookie(566, 576, 32, 1.4)
    cookie(512, 652, 30, 2.4)

    # ---- guard dog: huge, beaming, holding the sack open ----
    # wagging tail with motion arcs, far left
    capsule(178, 884, 108, 778, 30, DOG, ow=6)
    capsule(108, 778, 98, 688, 26, DOG, ow=6)
    arc(150, 758, 96, math.pi * 0.95, math.pi * 1.45, 9, WOOD_D)
    arc(150, 758, 128, math.pi * 1.0, math.pi * 1.4, 9, WOOD_D)
    ellipse(302, 792, 196, 248, DOG, ow=7)          # sitting body
    ellipse(302, 830, 122, 176, CREAM)              # belly
    ellipse(168, 990, 84, 40, DOG, ow=6)            # hind feet
    ellipse(438, 990, 84, 40, DOG, ow=6)
    # arms stretched to the sack rim (drawn before the sack)
    capsule(392, 680, 452, 758, 34, DOG, ow=6)
    capsule(428, 716, 656, 762, 34, DOG, ow=6)      # comically long reach

    # the sack, held wide open
    poly([(428, 752), (692, 752), (726, 930), (660, 1006),
          (462, 1006), (398, 926)], SACK, ow=7)
    ellipse(560, 752, 134, 42, SACK_D, ow=6)        # open mouth
    ellipse(560, 748, 112, 32, (74, 50, 30))        # dark inside
    cookie(508, 738, 30, 0.9)                       # loot already inside
    cookie(580, 730, 32, 2.0)
    donut(636, 742, 30)
    arc(560, 900, 120, 0.3, math.pi - 0.3, 6, SACK_D)   # burlap seam
    rrect(512, 852, 608, 930, 10, SACK_D)            # stitched patch
    rrect(524, 864, 596, 918, 8, SACK)
    circle(456, 762, 36, DOG, ow=6)                 # paws gripping the rim
    circle(664, 766, 36, DOG, ow=6)
    for px in (456, 664):                           # toe lines
        capsule(px - 14, 748, px - 14, 772, 4, DOG_D)
        capsule(px + 14, 748, px + 14, 772, 4, DOG_D)

    # head: floppy ears, guard cap, blissful face
    ellipse(152, 470, 58, 128, EAR, ang=0.28, ow=6)
    ellipse(452, 470, 58, 128, EAR, ang=-0.28, ow=6)
    ellipse(302, 462, 168, 152, DOG, ow=7)
    ellipse(302, 392, 120, 66, DOG)                 # forehead
    circle(196, 540, 30, PINK)                      # rosy cheeks
    circle(408, 540, 30, PINK)
    ellipse(302, 548, 102, 74, CREAM, ow=5)         # muzzle
    ellipse(302, 508, 34, 25, INK)                  # nose
    circle(290, 500, 9, WHITE)
    arc(302, 528, 62, 0.35, math.pi - 0.35, 9, INK)  # huge grin
    ellipse(348, 612, 30, 52, TONGUE, ang=0.25, ow=5)  # tongue lolling out
    capsule(348, 578, 356, 640, 5, (205, 80, 105))
    arc(222, 452, 34, math.pi * 1.08, math.pi * 1.92, 11, INK)  # happy shut eyes
    arc(382, 452, 34, math.pi * 1.08, math.pi * 1.92, 11, INK)
    arc(222, 404, 30, math.pi * 1.15, math.pi * 1.85, 8, EAR)   # raised brows
    arc(382, 404, 30, math.pi * 1.15, math.pi * 1.85, 8, EAR)
    # guard cap, tilted, with a gold star (no lettering)
    ellipse(292, 322, 138, 72, NAVY, ang=-0.10, ow=6)
    ellipse(292, 368, 168, 30, NAVY, ang=-0.10, ow=6)   # brim
    ellipse(292, 372, 168, 16, (24, 38, 78), ang=-0.10)
    star(292, 316, 30, GOLD)
    # collar with badge
    arc(302, 588, 104, 0.5, math.pi - 0.5, 26, NAVY)
    star(302, 694, 32, GOLD)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            i00 = ((2 * y) * PW + 2 * x) * 3
            i01 = i00 + 3
            i10 = i00 + PW * 3
            i11 = i10 + 3
            for ch in range(3):
                raw.append((buf[i00 + ch] + buf[i01 + ch] +
                            buf[i10 + ch] + buf[i11 + ch] + 2) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 6)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    try:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        size = write_png(out)
    except OSError:
        out = "entry.png"
        size = write_png(out)
    if size > 1024 * 1024:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB gate")
    print(f"wrote {out}: {W}x{H} PNG, {size} bytes")


if __name__ == "__main__":
    main()
