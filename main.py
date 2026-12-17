"""Editorial cartoon, drawn in pure Python: the golden retriever denial.

Writes /output/entry.png (1024x1024) with a hand-rolled PNG encoder
(zlib + struct, standard library only) and a tiny rasteriser: filled
ellipses, polygons and thick strokes on an RGB buffer. The scene is
staged for the gag at a glance: a teal sofa, one cushion burst open
with white fluff erupting and drifting everywhere, and a golden
retriever sitting proudly dead-centre in the wreckage, chin up, eyes
half closed in smug innocence, one paw planted on the torn cushion,
a tuft of fluff on its head, under a caption that denies everything.
"""

import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

WALL = (246, 231, 203)
FLOOR = (196, 141, 96)
FLOOR_D = (172, 118, 76)
SOFA = (38, 122, 128)
SOFA_D = (27, 92, 99)
SOFA_L = (64, 152, 157)
INK = (43, 36, 32)
GOLD = (232, 170, 74)
GOLD_D = (196, 128, 46)
CREAM = (250, 226, 178)
FLUFF = (255, 253, 248)
FLUFF_SH = (214, 208, 196)
PINK = (232, 130, 130)
RED = (198, 62, 52)


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        seg = bytes(color) * (min(W, x1) - max(0, x0))
        buf[row + max(0, x0) * 3: row + min(W, x1) * 3] = seg


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * (1 - t * t) ** 0.5)
        rect(cx - dx, y, cx + dx + 1, y + 1, color)


def ring(cx, cy, rx, ry, width, color):
    ellipse(cx, cy, rx, ry, color)
    ellipse(cx, cy, rx - width, ry - width, WALL)  # caller repaints inside


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            rect(a, y, b + 1, y + 1, color)


def stroke(points, width, color):
    r = width // 2
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            ellipse(x0 + (x1 - x0) * s // steps, y0 + (y1 - y0) * s // steps, r, r, color)


def outlined_ellipse(cx, cy, rx, ry, color, width=7):
    ellipse(cx, cy, rx, ry, INK)
    ellipse(cx, cy, rx - width, ry - width, color)


def fluff(cx, cy, r):
    for dx, dy, rr in ((0, 0, r), (-r // 2, r // 4, r * 2 // 3),
                       (r // 2, r // 5, r * 3 // 4), (0, -r // 3, r * 2 // 3)):
        ellipse(cx + dx, cy + dy + 5, rr, int(rr * 0.82), FLUFF_SH)
    for dx, dy, rr in ((0, 0, r), (-r // 2, r // 4, r * 2 // 3),
                       (r // 2, r // 5, r * 3 // 4), (0, -r // 3, r * 2 // 3)):
        ellipse(cx + dx, cy + dy, rr, int(rr * 0.82), FLUFF)


FONT = {
    "I": ["111", "010", "010", "010", "111"],
    "T": ["111", "010", "010", "010", "010"],
    "W": ["10001", "10001", "10101", "10101", "01010"],
    "A": ["010", "101", "111", "101", "101"],
    "S": ["011", "100", "010", "001", "110"],
    "N": ["101", "111", "111", "101", "101"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "E": ["111", "100", "110", "100", "111"],
    "'": ["010", "010", "000", "000", "000"],
    ".": ["000", "000", "000", "000", "010"],
    " ": ["000"] * 5,
}


def caption(text, cx, cy, scale, color):
    widths = [len(FONT[c][0]) for c in text]
    total = (sum(widths) + len(text) - 1) * scale
    x = cx - total // 2
    for c, w in zip(text, widths):
        for row, line in enumerate(FONT[c]):
            for col, bit in enumerate(line):
                if bit == "1":
                    rect(x + col * scale, cy + row * scale,
                         x + (col + 1) * scale - 2, cy + (row + 1) * scale - 2, color)
        x += (w + 1) * scale


def draw():
    rect(0, 0, W, H, WALL)
    rect(0, 760, W, H, FLOOR)
    for x in range(0, W, 128):
        rect(x, 760, x + 5, H, FLOOR_D)
    rect(0, 752, W, 762, INK)
    # Picture frame, knocked crooked by the incident.
    polygon([(120, 90), (330, 60), (350, 240), (140, 270)], INK)
    polygon([(140, 105), (318, 80), (334, 226), (156, 250)], (190, 220, 228))
    ellipse(240, 150, 42, 42, (250, 205, 90))
    polygon([(150, 240), (240, 160), (300, 240)], (110, 170, 110))

    # Sofa: back, arms, seat.
    rect(150, 330, 874, 700, INK)
    rect(162, 342, 862, 688, SOFA)
    rect(162, 342, 862, 430, SOFA_L)
    rect(500, 342, 512, 560, SOFA_D)
    outlined_ellipse(168, 560, 78, 170, SOFA, 8)
    outlined_ellipse(856, 560, 78, 170, SOFA, 8)
    rect(200, 560, 824, 700, INK)
    rect(212, 572, 812, 688, SOFA_L)
    rect(500, 572, 512, 688, SOFA_D)
    rect(210, 700, 250, 770, INK)
    rect(774, 700, 814, 770, INK)

    # The burst cushion on the right seat: torn hole, seam, eruption.
    polygon([(590, 600), (700, 560), (800, 610), (770, 685), (640, 690), (575, 645)], INK)
    polygon([(605, 605), (695, 575), (780, 615), (755, 672), (650, 675), (595, 640)], (90, 70, 60))
    stroke([(590, 600), (660, 640), (700, 560)], 6, FLUFF)
    stroke([(800, 610), (720, 645), (770, 685)], 6, FLUFF)
    for cx, cy, r in [(700, 520, 62), (640, 470, 48), (765, 465, 52),
                      (705, 405, 44), (600, 540, 40), (815, 545, 42)]:
        fluff(cx, cy, r)

    # Dog, sitting proudly centre-stage in the wreckage.
    stroke([(330, 690), (250, 700), (215, 650)], 44, GOLD_D)   # tail
    outlined_ellipse(512, 640, 165, 150, GOLD, 8)              # body
    ellipse(512, 665, 105, 115, CREAM)                         # chest
    outlined_ellipse(415, 745, 62, 42, GOLD, 7)                # haunches
    outlined_ellipse(610, 745, 62, 42, GOLD, 7)
    rect(452, 640, 492, 760, GOLD)                             # front legs
    rect(532, 640, 572, 760, GOLD)
    stroke([(452, 645), (452, 755)], 7, INK)
    stroke([(572, 645), (572, 755)], 7, INK)
    outlined_ellipse(472, 772, 48, 26, CREAM, 6)               # paws
    outlined_ellipse(552, 772, 48, 26, CREAM, 6)
    # One paw planted possessively on the torn cushion.
    stroke([(610, 660), (680, 640)], 40, GOLD)
    outlined_ellipse(695, 638, 46, 30, CREAM, 6)

    # Head: chin up, smug half-closed eyes, flat innocent mouth.
    outlined_ellipse(400, 415, 58, 118, GOLD_D, 7)             # ears
    outlined_ellipse(624, 415, 58, 118, GOLD_D, 7)
    outlined_ellipse(512, 400, 148, 132, GOLD, 8)              # skull
    ellipse(512, 455, 92, 72, CREAM)                           # muzzle
    outlined_ellipse(512, 425, 34, 24, INK, 4)                 # nose
    ellipse(500, 417, 10, 7, (255, 255, 255))
    stroke([(512, 449), (512, 472)], 7, INK)
    stroke([(512, 472), (478, 486)], 7, INK)                   # smirk
    stroke([(512, 472), (548, 480)], 7, INK)
    stroke([(415, 386), (468, 382)], 11, INK)                  # smug lids
    stroke([(609, 386), (556, 382)], 11, INK)
    ellipse(443, 398, 11, 8, INK)
    ellipse(581, 398, 11, 8, INK)
    stroke([(408, 340), (470, 328)], 10, GOLD_D)               # raised brows
    stroke([(616, 340), (554, 328)], 10, GOLD_D)
    ellipse(392, 465, 30, 18, PINK)                            # cheeks
    ellipse(632, 465, 30, 18, PINK)
    fluff(512, 262, 40)                                        # tuft on head
    # Red collar with a tag: a dog with nothing to hide.
    stroke([(425, 512), (512, 540), (600, 512)], 22, RED)
    outlined_ellipse(512, 548, 20, 20, (250, 205, 90), 5)

    # Fluff drifts: seat, arms, floor, mid-air.
    for cx, cy, r in [(300, 610, 46), (250, 500, 36), (180, 430, 34),
                      (860, 420, 38), (350, 820, 52), (680, 845, 58),
                      (880, 800, 46), (150, 840, 44), (512, 880, 40),
                      (120, 620, 36), (915, 620, 38), (760, 300, 34),
                      (280, 300, 30), (640, 180, 28), (430, 140, 24)]:
        fluff(cx, cy, r)

    # Caption banner.
    rect(212, 918, 812, 1000, INK)
    rect(224, 930, 800, 988, FLUFF)
    caption("IT WASN'T ME.", 512, 940, 8, INK)


def png_bytes():
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    data = png_bytes()
    assert len(data) <= 1024 * 1024, len(data)
    with open("/output/entry.png", "wb") as fh:
        fh.write(data)
    print(f"wrote /output/entry.png {len(data)} bytes")


if __name__ == "__main__":
    main()
