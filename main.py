"""Cat crime scene: wordless comedy illustration, pure stdlib PNG.
The paw prints tell the whole story.
"""

import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def fill(c):
    for y in range(H):
        for x in range(W):
            set_px(x, y, c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, c)


def tri(x0, y0, x1, y1, x2, y2, c):
    minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
    miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
    d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if d == 0:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d
            b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                set_px(x, y, c)


def line(x0, y0, x1, y1, c, w=6):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = int(x0 + (x1 - x0) * i / steps)
        y = int(y0 + (y1 - y0) * i / steps)
        ellipse(x, y, w, w, c)


def main():
    fill((250, 243, 226))
    rect(0, 760, W, H, (222, 196, 160))
    line(0, 760, W, 760, (190, 160, 120), 4)
    # soil fan from pot
    ellipse(720, 860, 240, 70, (92, 64, 42))
    ellipse(640, 840, 160, 55, (110, 78, 50))
    # paw prints from pot to cat
    for i, (x, y) in enumerate([(620, 880), (545, 905), (475, 885), (405, 910)]):
        ellipse(x, y, 22, 16, (70, 48, 32))
        for dx in (-18, -6, 6, 18):
            ellipse(x + dx, y - 20, 7, 9, (70, 48, 32))
    # tipped pot
    tri(700, 700, 900, 780, 720, 900, (184, 96, 58))
    ellipse(905, 785, 45, 95, (160, 80, 48))
    ellipse(905, 785, 28, 72, (120, 58, 36))
    # leaves
    for (x, y, rx, ry) in [(820, 640, 90, 28), (760, 600, 70, 24), (880, 690, 80, 26)]:
        ellipse(x, y, rx, ry, (72, 150, 80))
    line(720, 760, 850, 640, (52, 120, 62), 7)
    # cat body sitting proud
    ellipse(300, 700, 150, 190, (245, 170, 90))
    ellipse(300, 740, 95, 140, (255, 225, 190))
    ellipse(300, 430, 130, 115, (245, 170, 90))
    tri(195, 370, 215, 250, 285, 340, (245, 170, 90))
    tri(405, 370, 385, 250, 315, 340, (245, 170, 90))
    tri(215, 350, 228, 285, 265, 335, (255, 180, 180))
    tri(385, 350, 372, 285, 335, 335, (255, 180, 180))
    # closed smug eyes
    line(225, 435, 275, 445, (60, 40, 30), 6)
    line(325, 445, 375, 435, (60, 40, 30), 6)
    ellipse(300, 475, 14, 10, (230, 120, 130))
    line(300, 485, 300, 500, (60, 40, 30), 4)
    line(300, 500, 275, 512, (60, 40, 30), 4)
    line(300, 500, 325, 512, (60, 40, 30), 4)
    # stripes
    for y in (360, 390):
        line(270, y, 330, y, (210, 130, 60), 7)
    # leaf on head
    ellipse(355, 300, 55, 20, (72, 150, 80))
    # front paws with soil
    ellipse(240, 890, 55, 28, (245, 170, 90))
    ellipse(360, 890, 55, 28, (245, 170, 90))
    ellipse(240, 905, 40, 14, (92, 64, 42))
    ellipse(360, 905, 40, 14, (92, 64, 42))
    # tail
    for t in range(0, 101, 4):
        a = math.radians(200 - t * 1.4)
        x = int(300 + 210 * math.cos(a))
        y = int(820 + 90 * math.sin(a))
        ellipse(x, y, 26, 22, (245, 170, 90))
    os.makedirs("/output", exist_ok=True)
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw))
    png += chunk(b"IEND", b"")
    with open("/output/entry.png", "wb") as f:
        f.write(png)
    print("wrote /output/entry.png", len(png))


if __name__ == "__main__":
    main()
