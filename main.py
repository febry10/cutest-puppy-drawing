#!/usr/bin/env python3
"""Golden Puppy Close-Up — draws the cutest puppy with pure Python stdlib.

A program/v1 entry for "Draw the Cutest Puppy" (make.fun).
Renders a close-up portrait of a golden retriever puppy — big amber eyes,
floppy ears, pink nose, soft muzzle — entirely with procedural shapes
(circles / rotated ellipses / layered gradients) at 2x supersampling,
then downsamples to 1024x1024 and writes a single PNG to /output/entry.png.

No PIL, no network, no randomness: two runs produce byte-identical output.
"""

import math
import os
import struct
import zlib

SCALE = 2                 # supersampling factor
W = H = 1024 * SCALE      # render buffer: 2048 x 2048
OUT_W = OUT_H = 1024
OUT_PATH = "/output/entry.png"


# ---------------------------------------------------------------- canvas ---
class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.rows = [bytearray(w * 3) for _ in range(h)]

    def fill_row_span(self, y, x0, x1, color):
        """Opaque horizontal span fill on row y (clipped)."""
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(math.floor(x0)))
        x1 = min(self.w, int(math.ceil(x1)))
        if x1 <= x0:
            return
        row = self.rows[y]
        row[x0 * 3:x1 * 3] = bytes(color) * (x1 - x0)

    def fill_ellipse(self, cx, cy, rx, ry, color, rot_deg=0.0):
        """Filled ellipse, optionally rotated (degrees, clockwise positive)."""
        if rx <= 0 or ry <= 0:
            return
        th = math.radians(rot_deg)
        c, s = math.cos(th), math.sin(th)
        # half height of the rotated ellipse's bounding box
        hh = math.sqrt((rx * s) ** 2 + (ry * c) ** 2)
        a = (c * c) / (rx * rx) + (s * s) / (ry * ry)
        bcoef = 2.0 * (c * s / (rx * rx) - s * c / (ry * ry))
        ccoef_base = (s * s) / (rx * rx) + (c * c) / (ry * ry)
        y0 = max(0, int(math.floor(cy - hh)))
        y1 = min(self.h - 1, int(math.ceil(cy + hh)))
        for y in range(y0, y1 + 1):
            dy = y - cy
            b = bcoef * dy
            cc = ccoef_base * dy * dy - 1.0
            disc = b * b - 4.0 * a * cc
            if disc < 0:
                continue
            sq = math.sqrt(disc)
            x_left = cx + (-b - sq) / (2.0 * a)
            x_right = cx + (-b + sq) / (2.0 * a)
            self.fill_row_span(y, x_left, x_right, color)

    def fill_circle(self, cx, cy, r, color):
        self.fill_ellipse(cx, cy, r, r, color)

    def layered_ellipse(self, cx, cy, rx, ry, inner, outer, layers=24, rot_deg=0.0):
        """Soft radial gradient ellipse: `layers` concentric opaque ellipses.

        Outermost layer is `outer`, innermost is `inner`. Because every layer
        is opaque, colours are pre-blended; after 2x downsampling the steps
        are invisible.
        """
        for i in range(layers, 0, -1):
            t = i / layers
            col = tuple(
                round(outer[k] + (inner[k] - outer[k]) * (1.0 - t))
                for k in range(3)
            )
            self.fill_ellipse(cx, cy, rx * t, ry * t, col, rot_deg)

    def dot(self, cx, cy, r, color):
        self.fill_circle(cx, cy, r, color)


def lerp(a, b, t):
    return tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3))


# ------------------------------------------------------------- palette -----
CREAM_TOP = (253, 243, 227)
CREAM_BOT = (246, 224, 196)
GLOW = (252, 214, 160)          # warm peach glow behind the head
FUR_DARK = (201, 143, 62)
FUR = (232, 185, 106)
FUR_LIGHT = (242, 200, 132)
FUR_PALE = (250, 222, 170)
EAR_INNER = (233, 190, 124)
MUZZLE = (251, 235, 210)
NOSE = (224, 110, 126)
NOSE_DARK = (185, 78, 99)
EYE_OUTLINE = (90, 58, 26)
IRIS = (180, 118, 42)
IRIS_DARK = (140, 86, 24)
PUPIL = (42, 26, 12)
MOUTH = (107, 66, 38)
BLUSH = (242, 160, 168)
BOW = (228, 87, 79)
BOW_DARK = (199, 67, 60)
PAW = (185, 138, 82)


def draw_background(cv):
    # vertical warm gradient
    for y in range(cv.h):
        t = y / (cv.h - 1)
        cv.fill_row_span(y, 0, cv.w, lerp(CREAM_TOP, CREAM_BOT, t))
    # soft peach glow behind where the head will sit
    cv.layered_ellipse(1024, 1080, 1150, 1050, GLOW, CREAM_BOT, layers=28)
    # gentle vignette baked into the background: darker cream corners
    edge = (238, 210, 172)
    for i in range(18, 0, -1):
        t = i / 18.0
        col = lerp(CREAM_BOT, edge, (1.0 - t) * 0.55)
        cv.fill_ellipse(1024, 1024, 1500 * t + 40, 1500 * t + 40, col)


def draw_ear(cv, cx, cy, rot):
    cv.fill_ellipse(cx, cy, 265, 500, FUR_DARK, rot)
    cv.fill_ellipse(cx, cy, 240, 470, FUR, rot)
    cv.layered_ellipse(cx, cy, 165, 360, EAR_INNER, FUR, layers=14, rot_deg=rot)


def draw_eye(cv, cx, cy, side):
    # soft shadow socket under the eye
    cv.layered_ellipse(cx, cy + 12, 200, 188, FUR_PALE, FUR, layers=10)
    # outline + iris + pupil + highlights (bigger eyes = bigger "aww")
    cv.fill_circle(cx, cy, 186, EYE_OUTLINE)
    cv.fill_circle(cx, cy, 168, IRIS_DARK)
    cv.fill_circle(cx, cy, 154, IRIS)
    cv.layered_ellipse(cx, cy, 106, 106, (205, 146, 62), IRIS, layers=8)
    cv.fill_circle(cx, cy, 73, PUPIL)
    # big glossy highlight (the "aww" sparkle) + small secondary sparkle
    cv.fill_circle(cx - 46, cy - 52, 44, (255, 255, 255))
    cv.fill_circle(cx + 42, cy + 46, 18, (255, 255, 255))
    # tiny lashes at the OUTER top corner (mirrored per eye)
    for (dx, dy) in ((118, -128), (142, -104), (92, -146)):
        cv.dot(cx + side * dx, cy + dy, 9, EYE_OUTLINE)


def draw_mouth(cv):
    # vertical philtrum line from the nose down
    for i in range(0, 46, 6):
        cv.dot(1024, 1470 + i, 11, MOUTH)
    # two smile arcs: each dips down from the centre then rises to the side
    # (a proper U-smile, not a frown)
    for side in (-1, 1):
        for i in range(0, 41):
            t = i / 40.0
            x = 1024 + side * (8 + 150 * t)
            y = 1516 + 58 * math.sin(math.pi * t)
            cv.dot(x, y, 11, MOUTH)


def draw_paw_print(cv, cx, cy, scale, rot_deg=0.0):
    th = math.radians(rot_deg)
    c, s = math.cos(th), math.sin(th)

    def place(dx, dy, r):
        x = cx + dx * c - dy * s
        y = cy + dx * s + dy * c
        cv.fill_circle(x, y, r, PAW)

    place(0, 0, 52 * scale)                       # main pad
    place(-58, -58, 22 * scale)                   # toes
    place(-20, -72, 22 * scale)
    place(20, -72, 22 * scale)
    place(58, -58, 22 * scale)


def draw(cv):
    draw_background(cv)

    # ---- floppy ears (behind the head) ----
    draw_ear(cv, 300, 860, 26)
    draw_ear(cv, 1748, 860, -26)

    # ---- head ----
    cv.fill_ellipse(1024, 1120, 800, 748, FUR_DARK)          # outline rim
    cv.layered_ellipse(1024, 1120, 782, 730, FUR_LIGHT, FUR, layers=26)
    # forehead tuft: three soft lighter locks
    cv.fill_ellipse(900, 480, 150, 90, FUR_PALE, -18)
    cv.fill_ellipse(1060, 445, 160, 95, FUR_PALE, 6)
    cv.fill_ellipse(1210, 490, 140, 85, FUR_PALE, 22)

    # ---- eyebrows (soft, raised = curious puppy) ----
    cv.fill_ellipse(730, 762, 100, 34, FUR_PALE, -12)
    cv.fill_ellipse(1318, 762, 100, 34, FUR_PALE, 12)

    # ---- eyes ----
    draw_eye(cv, 730, 1020, -1)
    draw_eye(cv, 1318, 1020, 1)

    # ---- blush ----
    cv.layered_ellipse(575, 1430, 125, 68, BLUSH, FUR_LIGHT, layers=10)
    cv.layered_ellipse(1473, 1430, 125, 68, BLUSH, FUR_LIGHT, layers=10)

    # ---- muzzle ----
    cv.layered_ellipse(1024, 1490, 345, 235, MUZZLE, FUR_LIGHT, layers=16)

    # ---- nose ----
    cv.fill_ellipse(1024, 1352, 148, 108, NOSE_DARK)
    cv.fill_ellipse(1024, 1346, 134, 96, NOSE)
    cv.fill_ellipse(985, 1318, 34, 22, (255, 205, 210), -20)  # shine
    cv.fill_ellipse(958, 1372, 26, 15, NOSE_DARK, -25)        # nostrils
    cv.fill_ellipse(1090, 1372, 26, 15, NOSE_DARK, 25)

    # ---- tongue peeking out ----
    cv.fill_ellipse(1024, 1645, 74, 58, (232, 122, 138))
    cv.fill_ellipse(1024, 1630, 58, 40, (240, 146, 160))
    for i in range(0, 32, 6):
        cv.dot(1024, 1630 + i, 7, (214, 96, 114))

    # ---- mouth (over the tongue's top edge) ----
    draw_mouth(cv)

    # ---- freckles on the muzzle ----
    for (x, y) in ((880, 1520), (920, 1560), (850, 1560),
                   (1168, 1520), (1128, 1560), (1198, 1560)):
        cv.dot(x, y, 7, (176, 128, 84))

    # ---- whiskers ----
    for side in (-1, 1):
        for k, (dy, tilt) in enumerate(((-30, -14), (0, -4), (30, 6))):
            x0 = 1024 + side * 300
            y0 = 1500 + dy
            for i in range(0, 26):
                t = i / 25.0
                cv.dot(x0 + side * 12 * i, y0 + tilt * t * 8, 4,
                       (222, 190, 148))

    # ---- coral bow on the right ear (original accent) ----
    # two separated loops + knot + tails, so it reads as a bow, not a blob
    cv.fill_ellipse(1620, 545, 100, 60, BOW, -30)
    cv.fill_ellipse(1900, 545, 100, 60, BOW, 30)
    cv.fill_circle(1760, 545, 38, BOW_DARK)
    cv.fill_circle(1760, 545, 27, BOW)
    cv.fill_ellipse(1722, 645, 32, 74, BOW, -14)
    cv.fill_ellipse(1798, 645, 32, 74, BOW, 14)

    # ---- tiny paw-print trail, bottom-left corner ----
    draw_paw_print(cv, 210, 1900, 0.62, -18)
    draw_paw_print(cv, 400, 1820, 0.5, 8)
    draw_paw_print(cv, 560, 1920, 0.4, -6)


# -------------------------------------------------------------- output -----
def downsample(cv):
    """2x2 box average, 2048 -> 1024, returns list of bytes rows."""
    out = []
    w2 = cv.w
    for oy in range(OUT_H):
        r0 = cv.rows[2 * oy]
        r1 = cv.rows[2 * oy + 1]
        row = bytearray(OUT_W * 3)
        for ox in range(OUT_W):
            i = ox * 6
            row[ox * 3] = (r0[i] + r0[i + 3] + r1[i] + r1[i + 3]) // 4
            row[ox * 3 + 1] = (r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4]) // 4
            row[ox * 3 + 2] = (r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5]) // 4
        out.append(bytes(row))
    return out


def png_bytes(rows):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", OUT_W, OUT_H, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + row for row in rows)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main():
    cv = Canvas(W, H)
    draw(cv)
    data = png_bytes(downsample(cv))
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
