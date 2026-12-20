"""Cookie Accomplice: a wordless snack-heist sight gag.

A dopey, beaming guard dog (backwards cap, cookie balanced on his nose,
tail wagging) proudly holds open a burglar sack while a tiny raccoon on
the kitchen counter tosses cookies into it and gives a thumbs-up.

Stdlib only: the scene is rasterised by hand into a 1024x1024 RGB
framebuffer and written as a PNG to /output/entry.png. No network,
no files read, no dependencies, and no lettering anywhere.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024
PX = bytearray(W * H * 3)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PX[i] = rgb[0]
        PX[i + 1] = rgb[1]
        PX[i + 2] = rgb[2]


def fill(rgb):
    PX[:] = bytes(rgb) * (W * H)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        row = bytes(rgb) * (min(W, x1) - max(0, x0))
        start = base + max(0, x0) * 3
        PX[start:start + len(row)] = row


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(cy - ry, cy + ry + 1):
        if y < 0 or y >= H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        rect(cx - dx, y, cx + dx + 1, y + 1, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def ring(cx, cy, r, width, rgb):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if r - width <= d <= r:
                put(x, y, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, rgb)


def thick_line(x0, y0, x1, y1, width, rgb):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)) * 2)
    for s in range(steps + 1):
        t = s / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
               max(1, width // 2), rgb)


def arc(cx, cy, r, a0, a1, width, rgb):
    steps = max(8, int(abs(a1 - a0) * r))
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
               max(1, width // 2), rgb)


# Palette
CREAM = (252, 238, 205)
WALL = (250, 226, 178)
TILE = (238, 205, 150)
FLOOR = (196, 138, 92)
FLOOR_D = (170, 112, 70)
CABINET = (94, 158, 160)
CABINET_D = (70, 128, 132)
COUNTER = (120, 76, 48)
COUNTER_TOP = (150, 98, 60)
DOG = (232, 170, 88)
DOG_LIGHT = (250, 214, 150)
DOG_DARK = (196, 126, 56)
EAR = (150, 90, 44)
CAP = (216, 54, 54)
CAP_D = (172, 36, 40)
SACK = (122, 88, 54)
SACK_D = (94, 64, 38)
COOKIE = (214, 150, 78)
CHIP = (92, 52, 28)
RACCOON = (138, 142, 150)
RACCOON_D = (84, 88, 98)
RACCOON_L = (214, 216, 220)
INK = (42, 34, 30)
WHITE = (255, 252, 246)
PINK = (244, 130, 140)
GLASS = (178, 220, 226)


def cookie(cx, cy, r):
    circle(cx, cy, r, COOKIE)
    ring(cx, cy, r, 3, (188, 122, 58))
    for dx, dy in ((-0.4, -0.3), (0.3, -0.45), (0.05, 0.1),
                   (-0.35, 0.4), (0.45, 0.35), (0.0, -0.05)):
        circle(cx + int(dx * r), cy + int(dy * r), max(3, r // 6), CHIP)


def kitchen():
    fill(WALL)
    # Backsplash tiles
    for x in range(0, W, 128):
        rect(x, 0, x + 4, 560, TILE)
    for y in range(0, 560, 128):
        rect(0, y, W, y + 4, TILE)
    # Window with moonlit night outside: the heist happens after dark
    rect(64, 56, 330, 322, (70, 52, 40))
    rect(80, 72, 314, 306, (38, 48, 92))
    circle(252, 128, 34, (250, 240, 200))
    circle(238, 118, 30, (38, 48, 92))
    for sx, sy in ((120, 110), (170, 180), (110, 250), (280, 230),
                   (205, 95), (145, 300)):
        circle(sx, sy, 4, WHITE)
    rect(190, 72, 202, 306, (70, 52, 40))
    rect(80, 182, 314, 194, (70, 52, 40))
    # Hanging pans, kept simple so the gag stays readable
    thick_line(430, 0, 430, 70, 6, INK)
    circle(430, 112, 44, (110, 114, 122))
    circle(430, 112, 34, (150, 154, 162))
    thick_line(545, 0, 545, 56, 6, INK)
    circle(545, 92, 36, (110, 114, 122))
    circle(545, 92, 27, (150, 154, 162))
    # Floor boards
    rect(0, 830, W, H, FLOOR)
    for y in (880, 935, 985):
        rect(0, y, W, y + 5, FLOOR_D)
    for x in range(60, W, 190):
        rect(x, 830, x + 5, H, FLOOR_D)
    # Rug under the accomplice
    ellipse(360, 955, 300, 52, (176, 72, 72))
    ellipse(360, 955, 252, 38, (204, 102, 92))
    ellipse(360, 955, 190, 26, (176, 72, 72))
    # Counter on the right, cabinets below
    rect(610, 560, W, 600, COUNTER_TOP)
    rect(610, 596, W, 612, COUNTER)
    rect(626, 612, W, 900, CABINET)
    for x in (626, 758, 890):
        rect(x, 612, x + 6, 900, CABINET_D)
    for cx in (692, 824, 956):
        rect(cx - 44, 640, cx + 44, 648, CABINET_D)
        rect(cx - 44, 640, cx - 36, 800, CABINET_D)
        rect(cx + 36, 640, cx + 44, 800, CABINET_D)
        rect(cx - 44, 792, cx + 44, 800, CABINET_D)
        circle(cx, 668, 9, (240, 200, 90))
    rect(626, 884, W, 900, CABINET_D)
    # Shelf with jars above the counter
    rect(640, 300, 1000, 318, COUNTER)
    for jx, body in ((690, (232, 120, 90)), (790, (120, 180, 120)),
                     (950, (240, 190, 90))):
        rect(jx - 34, 216, jx + 34, 300, body)
        rect(jx - 38, 200, jx + 38, 218, COUNTER)
        ellipse(jx, 258, 20, 26, WHITE)
    # The raided cookie jar, lid off and tipped toward the thief
    polygon([(838, 560), (850, 452), (946, 452), (958, 560)], GLASS)
    ellipse(898, 452, 52, 14, (150, 196, 204))
    ellipse(898, 452, 40, 9, (70, 52, 40))
    cookie(872, 512, 26)
    cookie(922, 528, 24)
    cookie(898, 482, 22)
    ellipse(790, 548, 46, 12, (150, 196, 204))
    circle(790, 540, 10, COUNTER)
    # Crumbs and a spilled trail across the counter
    for cx, cy in ((700, 578), (740, 586), (660, 588), (970, 582),
                   (640, 574)):
        circle(cx, cy, 6, COOKIE)
        circle(cx + 14, cy + 4, 4, CHIP)


def sack():
    # Burglar sack held wide open in the middle, already half full
    polygon([(398, 700), (612, 700), (648, 900), (590, 972),
             (420, 972), (362, 900)], SACK)
    polygon([(398, 700), (470, 700), (440, 972), (420, 972),
             (362, 900)], SACK_D)
    ellipse(505, 700, 112, 30, SACK_D)
    ellipse(505, 696, 96, 23, (52, 38, 24))
    cookie(452, 688, 30)
    cookie(528, 682, 34)
    cookie(492, 700, 26)
    cookie(566, 696, 24)
    # Stitched patch, no lettering: just a lighter square and crosses
    rect(470, 806, 548, 880, (150, 112, 72))
    for px in range(478, 544, 16):
        thick_line(px, 812, px + 8, 820, 4, SACK_D)
        thick_line(px, 866, px + 8, 874, 4, SACK_D)
    # Cookies mid-flight from the counter into the sack, with motion arcs
    arc(660, 620, 150, -2.4, -1.2, 6, (190, 150, 100))
    arc(660, 620, 105, -2.5, -1.3, 6, (190, 150, 100))
    cookie(642, 560, 27)
    cookie(586, 606, 24)
    cookie(700, 508, 22)
    # The dog's front paws grip the rim, holding it wide open for him
    thick_line(452, 652, 414, 706, 50, DOG)
    thick_line(540, 646, 600, 694, 50, DOG)
    circle(410, 714, 36, DOG_LIGHT)
    circle(606, 700, 36, DOG_LIGHT)
    for tx, ty in ((392, 696), (410, 690), (428, 696),
                   (588, 682), (606, 676), (624, 682)):
        thick_line(tx, ty, tx, ty + 20, 5, DOG_DARK)


def dog():
    # Wagging tail first, with motion arcs: he could not be happier
    thick_line(210, 820, 104, 724, 58, DOG)
    thick_line(104, 724, 84, 656, 50, DOG)
    circle(82, 648, 34, DOG)
    ellipse(82, 640, 20, 26, DOG_LIGHT)
    arc(120, 700, 78, -2.8, -1.9, 7, DOG_DARK)
    arc(120, 700, 112, -2.8, -2.0, 7, DOG_DARK)
    # Hind legs and big feet planted proudly on the rug
    ellipse(252, 872, 74, 92, DOG)
    ellipse(420, 884, 66, 80, DOG)
    ellipse(228, 956, 84, 30, DOG_LIGHT)
    ellipse(438, 956, 80, 30, DOG_LIGHT)
    for tx in (188, 228, 268, 402, 442, 478):
        thick_line(tx, 940, tx, 964, 5, DOG_DARK)
    # Round belly
    ellipse(330, 742, 168, 196, DOG)
    ellipse(338, 786, 112, 140, DOG_LIGHT)
    # Front legs reaching out to hold the sack open
    thick_line(430, 660, 420, 706, 54, DOG)
    thick_line(462, 640, 596, 694, 54, DOG)
    circle(414, 712, 34, DOG_LIGHT)
    circle(602, 698, 34, DOG_LIGHT)
    for tx, ty in ((398, 696), (414, 690), (430, 696),
                   (586, 682), (602, 676), (618, 682)):
        thick_line(tx, ty, tx, ty + 18, 5, DOG_DARK)
    # Floppy ears
    ellipse(206, 452, 52, 118, EAR)
    ellipse(478, 442, 50, 110, EAR)
    ellipse(214, 470, 30, 84, DOG_DARK)
    ellipse(470, 458, 28, 78, DOG_DARK)
    # Head, beaming
    ellipse(342, 452, 158, 142, DOG)
    ellipse(342, 522, 104, 72, DOG_LIGHT)
    # Backwards cap: dome on top, brim pointing behind him
    polygon([(196, 392), (150, 356), (168, 330), (238, 356)], CAP_D)
    ellipse(342, 372, 142, 74, CAP)
    rect(200, 366, 484, 398, CAP)
    ellipse(342, 398, 142, 18, CAP_D)
    circle(342, 306, 18, CAP_D)
    arc(342, 372, 96, math.pi, 2 * math.pi, 6, CAP_D)
    # Cross-eyed with delight, staring up at the cookie on his nose
    circle(282, 452, 30, WHITE)
    circle(404, 452, 30, WHITE)
    circle(296, 434, 13, INK)
    circle(390, 434, 13, INK)
    circle(300, 429, 4, WHITE)
    circle(394, 429, 4, WHITE)
    arc(282, 424, 38, math.pi * 1.15, math.pi * 1.85, 8, EAR)
    arc(404, 424, 38, math.pi * 1.15, math.pi * 1.85, 8, EAR)
    # Rosy cheeks
    ellipse(238, 528, 34, 20, PINK)
    ellipse(448, 528, 34, 20, PINK)
    # Nose with the balanced cookie on top of it
    ellipse(343, 512, 42, 30, INK)
    ellipse(330, 502, 14, 9, (110, 100, 96))
    cookie(343, 462, 34)
    # Enormous open grin, tongue lolling out
    polygon([(268, 548), (420, 548), (398, 622), (344, 640),
             (290, 622)], (120, 44, 44))
    rect(282, 548, 406, 574, WHITE)
    for tx in (312, 344, 376):
        rect(tx, 548, tx + 4, 574, (214, 204, 190))
    ellipse(352, 632, 40, 34, PINK)
    thick_line(352, 612, 352, 650, 5, (214, 96, 110))
    arc(344, 540, 88, 0.25, math.pi - 0.25, 9, INK)
    # Collar with a shiny tag: officially on duty, officially useless
    arc(342, 586, 118, 0.35, math.pi - 0.35, 26, (64, 120, 190))
    circle(342, 706, 20, (240, 200, 90))
    circle(342, 706, 12, (252, 222, 130))


def raccoon():
    # Striped tail curling up behind him on the counter
    thick_line(792, 540, 880, 430, 44, RACCOON)
    for tx, ty in ((826, 496), (852, 462), (874, 432)):
        thick_line(tx - 16, ty + 12, tx + 16, ty - 12, 16, RACCOON_D)
    circle(884, 424, 24, RACCOON)
    thick_line(866, 438, 900, 410, 14, RACCOON_D)
    # Little body, sitting among the loot
    ellipse(724, 500, 66, 62, RACCOON)
    ellipse(716, 518, 42, 42, RACCOON_L)
    ellipse(684, 556, 40, 18, RACCOON_D)
    ellipse(764, 556, 40, 18, RACCOON_D)
    # One arm tossing a cookie toward the sack
    thick_line(676, 478, 612, 442, 30, RACCOON)
    circle(606, 438, 20, RACCOON_D)
    cookie(578, 420, 24)
    # Other arm raised in a delighted thumbs-up
    thick_line(770, 472, 826, 404, 30, RACCOON)
    circle(832, 396, 21, RACCOON_D)
    thick_line(832, 392, 832, 352, 17, RACCOON_D)
    circle(832, 348, 11, RACCOON_D)
    # Pointy ears
    polygon([(676, 402), (668, 348), (712, 380)], RACCOON_D)
    polygon([(756, 402), (770, 348), (726, 380)], RACCOON_D)
    polygon([(682, 392), (678, 364), (700, 382)], PINK)
    polygon([(750, 392), (758, 364), (736, 382)], PINK)
    # Face with the burglar mask he was born wearing
    ellipse(718, 430, 64, 56, RACCOON_L)
    polygon([(654, 424), (718, 402), (782, 424), (772, 462),
             (718, 446), (664, 462)], RACCOON_D)
    circle(692, 432, 17, WHITE)
    circle(746, 432, 17, WHITE)
    circle(688, 430, 8, INK)
    circle(742, 430, 8, INK)
    circle(691, 427, 3, WHITE)
    circle(745, 427, 3, WHITE)
    # Smug little grin, cheeks stuffed with a stolen cookie
    ellipse(718, 470, 26, 18, RACCOON_L)
    circle(718, 460, 10, INK)
    arc(718, 462, 26, 0.3, math.pi - 0.3, 6, INK)
    ellipse(668, 468, 20, 15, PINK)
    ellipse(770, 468, 20, 15, PINK)
    cookie(782, 512, 20)


def sparkles():
    # Pure joy, drawn as little four-point stars around both thieves
    for cx, cy, r in ((150, 250, 20), (560, 300, 16), (620, 180, 20),
                      (520, 470, 14), (120, 560, 16), (920, 140, 18)):
        polygon([(cx, cy - r), (cx + r // 4, cy - r // 4),
                 (cx + r, cy), (cx + r // 4, cy + r // 4),
                 (cx, cy + r), (cx - r // 4, cy + r // 4),
                 (cx - r, cy), (cx - r // 4, cy - r // 4)],
                (250, 196, 64))


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(PX[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    kitchen()
    dog()
    sack()
    raccoon()
    sparkles()
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
