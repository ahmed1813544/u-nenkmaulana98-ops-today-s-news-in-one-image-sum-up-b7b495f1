#!/usr/bin/env python3
"""The Sunday Globe -- front page summing up Sunday 6 December 2026.

Pure Python stdlib: draws a 1024x1024 newspaper front page with a hand-built
5x7 bitmap font and a hand-rolled PNG encoder (zlib + struct). No network,
no third-party packages. Writes /output/entry.png (or $ENTRY_OUT).
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (163, 22, 33)
BLUE = (28, 68, 120)
GREY = (110, 105, 95)
LIGHT = (232, 226, 212)
GOLD = (198, 148, 42)
SKY = (140, 190, 220)
SEA = (38, 96, 128)
SAND = (214, 178, 120)
GREEN = (46, 110, 62)
ORANGE = (224, 110, 34)
FLAME = (238, 90, 20)
DARK = (40, 40, 48)
WHITE = (250, 250, 246)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, written as strings of '#' / '.'.
_FONT = {}
def _g(ch, rows):
    _FONT[ch] = rows

_g('A', ["01110","10001","10001","11111","10001","10001","10001"])
_g('B', ["11110","10001","10001","11110","10001","10001","11110"])
_g('C', ["01110","10001","10000","10000","10000","10001","01110"])
_g('D', ["11110","10001","10001","10001","10001","10001","11110"])
_g('E', ["11111","10000","10000","11110","10000","10000","11111"])
_g('F', ["11111","10000","10000","11110","10000","10000","10000"])
_g('G', ["01110","10001","10000","10111","10001","10001","01111"])
_g('H', ["10001","10001","10001","11111","10001","10001","10001"])
_g('I', ["01110","00100","00100","00100","00100","00100","01110"])
_g('J', ["00111","00010","00010","00010","00010","10010","01100"])
_g('K', ["10001","10010","10100","11000","10100","10010","10001"])
_g('L', ["10000","10000","10000","10000","10000","10000","11111"])
_g('M', ["10001","11011","10101","10101","10001","10001","10001"])
_g('N', ["10001","11001","10101","10011","10001","10001","10001"])
_g('O', ["01110","10001","10001","10001","10001","10001","01110"])
_g('P', ["11110","10001","10001","11110","10000","10000","10000"])
_g('Q', ["01110","10001","10001","10001","10101","10010","01101"])
_g('R', ["11110","10001","10001","11110","10100","10010","10001"])
_g('S', ["01111","10000","10000","01110","00001","00001","11110"])
_g('T', ["11111","00100","00100","00100","00100","00100","00100"])
_g('U', ["10001","10001","10001","10001","10001","10001","01110"])
_g('V', ["10001","10001","10001","10001","10001","01010","00100"])
_g('W', ["10001","10001","10001","10101","10101","10101","01010"])
_g('X', ["10001","10001","01010","00100","01010","10001","10001"])
_g('Y', ["10001","10001","01010","00100","00100","00100","00100"])
_g('Z', ["11111","00001","00010","00100","01000","10000","11111"])
_g('a', ["00000","00000","01110","00001","01111","10001","01111"])
_g('b', ["10000","10000","10110","11001","10001","10001","11110"])
_g('c', ["00000","00000","01110","10000","10000","10001","01110"])
_g('d', ["00001","00001","01101","10011","10001","10001","01111"])
_g('e', ["00000","00000","01110","10001","11111","10000","01110"])
_g('f', ["00110","01001","01000","11110","01000","01000","01000"])
_g('g', ["00000","01111","10001","10001","01111","00001","01110"])
_g('h', ["10000","10000","10110","11001","10001","10001","10001"])
_g('i', ["00100","00000","01100","00100","00100","00100","01110"])
_g('j', ["00010","00000","00110","00010","00010","10010","01100"])
_g('k', ["10000","10000","10010","10100","11000","10100","10010"])
_g('l', ["01100","00100","00100","00100","00100","00100","01110"])
_g('m', ["00000","00000","11010","10101","10101","10101","10101"])
_g('n', ["00000","00000","10110","11001","10001","10001","10001"])
_g('o', ["00000","00000","01110","10001","10001","10001","01110"])
_g('p', ["00000","00000","10110","11001","10001","11110","10000"])
_g('q', ["00000","00000","01101","10011","10001","01111","00001"])
_g('r', ["00000","00000","10110","11001","10000","10000","10000"])
_g('s', ["00000","00000","01111","10000","01110","00001","11110"])
_g('t', ["01000","01000","11100","01000","01000","01001","00110"])
_g('u', ["00000","00000","10001","10001","10001","10011","01101"])
_g('v', ["00000","00000","10001","10001","10001","01010","00100"])
_g('w', ["00000","00000","10001","10101","10101","10101","01010"])
_g('x', ["00000","00000","10001","01010","00100","01010","10001"])
_g('y', ["00000","00000","10001","10001","01111","00001","01110"])
_g('z', ["00000","00000","11111","00010","00100","01000","11111"])
_g('0', ["01110","10001","10011","10101","11001","10001","01110"])
_g('1', ["00100","01100","00100","00100","00100","00100","01110"])
_g('2', ["01110","10001","00001","00110","01000","10000","11111"])
_g('3', ["11111","00010","00100","00010","00001","10001","01110"])
_g('4', ["00010","00110","01010","10010","11111","00010","00010"])
_g('5', ["11111","10000","11110","00001","00001","10001","01110"])
_g('6', ["00110","01000","10000","11110","10001","10001","01110"])
_g('7', ["11111","00001","00010","00100","01000","01000","01000"])
_g('8', ["01110","10001","10001","01110","10001","10001","01110"])
_g('9', ["01110","10001","10001","01111","00001","00010","01100"])
_g(' ', ["00000","00000","00000","00000","00000","00000","00000"])
_g('.', ["00000","00000","00000","00000","00000","01100","01100"])
_g(',', ["00000","00000","00000","00000","01100","00100","01000"])
_g(':', ["00000","01100","01100","00000","01100","01100","00000"])
_g(';', ["00000","01100","01100","00000","01100","00100","01000"])
_g('!', ["00100","00100","00100","00100","00100","00000","00100"])
_g('?', ["01110","10001","00001","00110","00100","00000","00100"])
_g('-', ["00000","00000","00000","01110","00000","00000","00000"])
_g("'", ["00100","00100","01000","00000","00000","00000","00000"])
_g('"', ["01010","01010","01010","00000","00000","00000","00000"])
_g('(', ["00010","00100","01000","01000","01000","00100","00010"])
_g(')', ["01000","00100","00010","00010","00010","00100","01000"])
_g('/', ["00001","00010","00010","00100","01000","01000","10000"])
_g('&', ["01100","10010","10100","01000","10101","10010","01101"])
_g('%', ["11001","11010","00010","00100","01000","01011","10011"])
_g('+', ["00000","00100","00100","01110","00100","00100","00000"])
_g('=', ["00000","00000","11111","00000","11111","00000","00000"])
_g('*', ["00000","00100","10101","01110","10101","00100","00000"])
_g('#', ["01010","01010","11111","01010","11111","01010","01010"])

BLANK = ["00000"] * 7


class Canvas:
    """RGB pixel buffer with rect/circle/line/text drawing."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, dx * 2 + 1, 1, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * (t ** 0.5)) if t > 0 else 0
            self.rect(cx - dx, cy + dy, dx * 2 + 1, 1, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for y in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= y < max(ay, by):
                    xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
            if len(xs) >= 2:
                self.rect(int(min(xs)), y, int(max(xs)) - int(min(xs)) + 1, 1, c)

    # ------------------------------------------------------------ text
    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            rows = _FONT.get(ch, BLANK)
            for r, row in enumerate(rows):
                for col, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def draw_text_center(self, x, y, w, s, scale, c):
        tw = self.text_width(s, scale)
        self.draw_text(x + (w - tw) // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines that fit max_w."""
        lines, cur = [], ""
        for word in s.split(" "):
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, x, y, s, scale, max_w, c, leading=None):
        lh = leading if leading is not None else 10 * scale
        for line in self.wrap(s, scale, max_w):
            self.draw_text(x, y, line, scale, c)
            y += lh
        return y

    # ------------------------------------------------------------ PNG out
    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(tag, data):
            out = struct.pack(">I", len(data)) + tag + data
            out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            return out

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", ihdr)
        png += chunk(b"IDAT", comp)
        png += chunk(b"IEND", b"")
        d = os.path.dirname(path)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(path, "wb") as f:
            f.write(png)
        return len(png)

# ---------------------------------------------------------------- scenes
# Each scene draws a small pictorial illustration inside (x, y, w, h).

def scene_hormuz(cv, x, y, w, h):
    """Strait of Hormuz: dusk sky, sea, two tankers, smoke, a jet."""
    cv.rect(x, y, w, h, (246, 178, 110))
    cv.rect(x, y + h // 2, w, h - h // 2, SEA)
    cv.disc(x + int(w * 0.78), y + int(h * 0.30), 26, (250, 200, 90))
    # distant tanker
    cv.rect(x + 30, y + h // 2 - 26, 150, 26, (60, 60, 66))
    cv.rect(x + 150, y + h // 2 - 46, 10, 20, (60, 60, 66))
    cv.rect(x + 60, y + h // 2 - 40, 34, 14, (90, 90, 96))
    # burning tanker, foreground
    cv.rect(x + w - 260, y + h - 78, 230, 44, (44, 44, 50))
    cv.rect(x + w - 200, y + h - 108, 16, 30, (44, 44, 50))
    cv.rect(x + w - 150, y + h - 100, 60, 22, (70, 70, 78))
    # flames
    for fx, fh in ((x + w - 250, 34), (x + w - 190, 46), (x + w - 120, 30),
                   (x + w - 70, 40)):
        cv.triangle([(fx, y + h - 78), (fx + 14, y + h - 78 - fh),
                     (fx + 28, y + h - 78)], FLAME)
        cv.triangle([(fx + 6, y + h - 78), (fx + 14, y + h - 78 - fh + 12),
                     (fx + 22, y + h - 78)], GOLD)
    # smoke plumes (kept inside the scene box)
    for sx, sy, sr in ((x + w - 235, y + 58, 15),
                       (x + w - 208, y + 40, 18),
                       (x + w - 165, y + 32, 13),
                       (x + w - 125, y + 54, 15)):
        cv.disc(sx, sy, sr, (96, 96, 100))
        cv.disc(sx + 6, sy - 4, max(4, sr - 7), (120, 120, 124))
    # jet silhouette in the sky
    jx, jy = x + 60, y + 34
    cv.triangle([(jx, jy), (jx + 58, jy + 8), (jx, jy + 12)], DARK)
    cv.triangle([(jx + 30, jy + 2), (jx + 44, jy - 12), (jx + 48, jy + 6)],
                DARK)
    cv.line(jx + 58, jy + 8, jx + 78, jy + 4, DARK)
    # sea glints
    for gx in range(x + 20, x + w - 20, 46):
        cv.hline(gx, y + h - 30, 26, (120, 180, 205))


def scene_mine(cv, x, y, w, h):
    """Reko Diq mine camp: desert dusk, mountains, camp huts, floodlight."""
    cv.rect(x, y, w, h, (240, 196, 140))
    cv.disc(x + int(w * 0.82), y + 30, 22, (250, 214, 130))
    cv.triangle([(x, y + h // 2), (x + int(w * 0.30), y + 12),
                 (x + int(w * 0.55), y + h // 2)], (176, 128, 84))
    cv.triangle([(x + int(w * 0.40), y + h // 2),
                 (x + int(w * 0.68), y + 4),
                 (x + w, y + h // 2)], (150, 106, 66))
    cv.rect(x, y + h // 2, w, h - h // 2, (206, 158, 96))
    # camp huts
    for hx in (x + 26, x + 110, x + 196):
        cv.rect(hx, y + h - 62, 66, 40, (120, 84, 52))
        cv.triangle([(hx - 4, y + h - 62), (hx + 33, y + h - 80),
                     (hx + 70, y + h - 62)], (88, 58, 36))
        cv.rect(hx + 26, y + h - 34, 14, 12, GOLD)
    # floodlight mast and beam
    cv.vline(x + w - 34, y + 8, h - 22, DARK)
    cv.disc(x + w - 34, y + 8, 6, GOLD)
    cv.triangle([(x + w - 34, y + 8), (x + w - 190, y + h - 20),
                 (x + w - 120, y + h - 20)], (250, 224, 140))
    # mine tipple silhouette
    cv.rect(x + w - 96, y + 10, 10, h - 32, DARK)
    cv.line(x + w - 96, y + 10, x + w - 40, y + h - 26, DARK)
    cv.line(x + w - 86, y + 10, x + w - 40, y + h - 26, DARK)


def scene_gambia(cv, x, y, w, h):
    """Gambia votes: ballot drum, glass marbles, flag stripes, sun."""
    cv.rect(x, y, w, h, SKY)
    cv.disc(x + int(w * 0.80), y + 24, 15, (250, 214, 110))
    cv.rect(x, y + h - 16, w, 16, GREEN)
    # flag stripes across the top
    for i, c in enumerate((RED, BLUE, GREEN)):
        cv.rect(x, y + 4 + i * 8, w, 8, c)
    # ballot drum
    dx, dy = x + int(w * 0.30), y + 34
    cv.ellipse(dx, dy + 36, 50, 10, (120, 84, 52))
    cv.rect(dx - 50, dy, 100, 36, (150, 106, 66))
    cv.ellipse(dx, dy, 50, 10, (190, 140, 90))
    cv.ellipse(dx, dy, 26, 6, DARK)
    # marbles dropping in
    cv.disc(dx - 12, dy - 10, 6, (30, 120, 200))
    cv.disc(dx + 10, dy - 16, 6, (220, 60, 60))
    cv.disc(dx + 24, dy - 8, 6, (40, 160, 90))
    # hand with a marble
    cv.rect(dx + 56, dy - 14, 26, 10, (196, 140, 100))
    cv.disc(dx + 82, dy - 9, 6, (196, 140, 100))
    cv.disc(dx + 56, dy - 20, 6, GOLD)
    # voter queue silhouettes
    for vx in (x + w - 84, x + w - 54, x + w - 24):
        cv.disc(vx, y + h - 30, 8, DARK)
        cv.rect(vx - 6, y + h - 22, 12, 18, DARK)


def scene_tunnel(cv, x, y, w, h):
    """Highway tunnel fire: dark arch, truck, flames, headlights."""
    cv.rect(x, y, w, h, (52, 52, 60))
    cv.ellipse(x + w // 2, y + h, int(w * 0.42), int(h * 0.92),
               (24, 24, 30))
    # erase the ellipse's lower half, which spills below the scene box
    cv.rect(x, y + h, w, 80, WHITE)
    cv.rect(x, y + h - 12, w, 12, (70, 70, 76))
    # truck
    tx, ty = x + int(w * 0.30), y + h - 38
    cv.rect(tx, ty, 96, 26, (150, 150, 158))
    cv.rect(tx + 96, ty + 8, 34, 18, (200, 60, 50))
    cv.rect(tx + 102, ty + 12, 20, 10, SKY)
    cv.disc(tx + 20, ty + 28, 6, DARK)
    cv.disc(tx + 76, ty + 28, 6, DARK)
    cv.disc(tx + 112, ty + 28, 6, DARK)
    # flames from the truck bed
    for fx, fh in ((tx + 6, 20), (tx + 40, 24), (tx + 70, 18)):
        cv.triangle([(fx, ty), (fx + 12, ty - fh), (fx + 24, ty)],
                    FLAME)
        cv.triangle([(fx + 6, ty), (fx + 12, ty - fh + 10),
                     (fx + 18, ty)], GOLD)
    # headlights of a car behind
    cv.disc(x + 30, y + h - 20, 5, GOLD)
    cv.disc(x + 50, y + h - 20, 5, GOLD)


def scene_heat(cv, x, y, w, h):
    """Australia heatwave: huge red sun, dry bush, gum tree, flame."""
    cv.rect(x, y, w, h, (250, 214, 150))
    cv.disc(x + int(w * 0.74), y + 26, 22, (226, 74, 32))
    cv.disc(x + int(w * 0.74), y + 26, 14, (240, 110, 50))
    cv.rect(x, y + h - 16, w, 16, (196, 138, 66))
    # gum tree
    cv.rect(x + 30, y + 34, 10, h - 44, (96, 66, 40))
    cv.line(x + 35, y + 44, x + 14, y + 28, (96, 66, 40))
    cv.line(x + 35, y + 50, x + 62, y + 32, (96, 66, 40))
    for gx, gy, gr in ((x + 18, y + 24, 17), (x + 54, y + 28, 16),
                       (x + 36, y + 16, 14)):
        cv.disc(gx, gy, gr, (74, 130, 70))
    # dry grass tufts
    for gx in range(x + 90, x + w - 10, 30):
        cv.line(gx, y + h - 16, gx - 5, y + h - 30, (150, 110, 50))
        cv.line(gx, y + h - 16, gx + 5, y + h - 32, (150, 110, 50))
    # small bushfire flame
    fx = x + w - 64
    cv.triangle([(fx, y + h - 16), (fx + 12, y + h - 38),
                 (fx + 24, y + h - 16)], FLAME)
    cv.triangle([(fx + 6, y + h - 16), (fx + 12, y + h - 28),
                 (fx + 18, y + h - 16)], GOLD)
    # thermometer
    cv.rect(x + w - 24, y + 10, 9, 36, WHITE)
    cv.rect(x + w - 22, y + 12, 5, 24, RED)
    cv.disc(x + w - 20, y + 50, 8, RED)


def scene_nuclear(cv, x, y, w, h):
    """Zaporizhzhia plant: cooling towers, power lines, bright sky."""
    cv.rect(x, y, w, h, (168, 205, 228))
    cv.disc(x + 40, y + 26, 18, (250, 226, 130))
    # cooling towers
    for tx in (x + 30, x + 120, x + 210):
        cv.rect(tx, y + 40, 64, h - 40, (228, 228, 222))
        cv.rect(tx - 4, y + 34, 72, 10, (200, 200, 194))
        cv.rect(tx + 8, y + 40, 48, 8, (190, 190, 184))
    cv.rect(x, y + h - 30, w, 30, (96, 128, 84))
    # pylon and power lines
    px = x + w - 46
    cv.line(px, y + h - 30, px, y + 18, DARK)
    cv.line(px - 22, y + 34, px + 22, y + 34, DARK)
    cv.line(px - 16, y + 52, px + 16, y + 52, DARK)
    cv.line(px - 22, y + 34, x + 60, y + 14, DARK)
    cv.line(px + 22, y + 34, x + w, y + 18, DARK)
    cv.line(px - 16, y + 52, x + 60, y + 30, DARK)
    # steam wisps
    for sx, sy, sr in ((x + 62, y + 22, 10), (x + 152, y + 18, 12),
                       (x + 242, y + 24, 10)):
        cv.disc(sx, sy, sr, (240, 244, 246))


# ---------------------------------------------------------------- page
def rule(cv, x, y, w, c=INK, t=2):
    cv.rect(x, y, w, t, c)


def source_line(cv, x, y, source, scale=2):
    cv.draw_text(x, y, "Source: " + source + "  -  6 December 2026",
                 scale, GREY)


def source_two_lines(cv, x, y, source):
    """Source + date stacked on two lines (narrow cards)."""
    cv.draw_text(x, y, "Source: " + source, 2, GREY)
    cv.draw_text(x, y + 18, "6 December 2026", 2, GREY)


def card(cv, x, y, w, h):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 2, RED)
    cv.rect(x, y, 2, h, INK)
    cv.rect(x + w - 2, y, 2, h, INK)
    cv.rect(x, y + h - 2, w, 2, INK)


def build_page():
    cv = Canvas(W, H, PAPER)
    M = 24                      # outer margin
    CW = W - 2 * M              # content width

    # ---- masthead
    rule(cv, M, 18, CW, INK, 4)
    cv.draw_text_center(M, 30, CW, "THE SUNDAY GLOBE", 8, INK)
    rule(cv, M, 100, CW, INK, 2)
    cv.draw_text_center(M, 110, CW,
                        "SUNDAY 6 DECEMBER 2026  -  WORLD NEWS IN ONE PAGE",
                        2, RED)
    cv.draw_text(M, 110, "No. 340", 2, GREY)
    cv.draw_text(W - M - cv.text_width("EST. 2026", 2), 110,
                 "EST. 2026", 2, GREY)

    # ---- lead story: Strait of Hormuz
    lx, ly, lw, lh = M, 140, CW, 320
    card(cv, lx, ly, lw, lh)
    cv.draw_text(lx + 16, ly + 14, "LEAD STORY", 2, RED)
    cv.draw_text(lx + 16, ly + 36,
                 "F-16 DOWN AS FIVE TANKERS", 5, INK)
    cv.draw_text(lx + 16, ly + 78,
                 "BURN IN HORMUZ STRAIT", 5, INK)
    scene_hormuz(cv, lx + 16, ly + 128, 470, 172)
    bx = lx + 502
    bw = lw - 518
    by = cv.paragraph(bx, ly + 128,
                      "A US Air Force F-16 went down near the Strait "
                      "of Hormuz, and five oil tankers caught fire, "
                      "Iran's navy said. Tehran: the strait stays "
                      "shut.",
                      3, bw, INK, leading=26)
    source_line(cv, lx + 16, ly + lh - 24,
                "Reuters and Associated Press")

    # ---- row 2: two cards
    ry, rh = 476, 240
    rw = (CW - 16) // 2
    # Reko Diq
    x1 = M
    card(cv, x1, ry, rw, rh)
    cv.draw_text(x1 + 14, ry + 12, "GUNMEN STORM PAKISTAN", 3, INK)
    cv.draw_text(x1 + 14, ry + 38, "MINE CAMP; 8 KILLED", 3, INK)
    scene_mine(cv, x1 + 14, ry + 70, rw - 28, 84)
    cv.paragraph(x1 + 14, ry + 160,
                 "Militants stormed the Reko Diq mine camp in "
                 "Balochistan. All attackers were killed; eight "
                 "workers died.",
                 2, rw - 28, INK, leading=19)
    source_line(cv, x1 + 14, ry + rh - 20, "The Hindu")
    # Gambia
    x2 = M + rw + 16
    card(cv, x2, ry, rw, rh)
    cv.draw_text(x2 + 14, ry + 12, "GAMBIA VOTES AS BARROW", 3, INK)
    cv.draw_text(x2 + 14, ry + 38, "SEEKS THIRD TERM", 3, INK)
    scene_gambia(cv, x2 + 14, ry + 70, rw - 28, 84)
    cv.paragraph(x2 + 14, ry + 160,
                 "Gambians voted on Saturday, dropping glass marbles "
                 "into drums. Results are due today, Sunday.",
                 2, rw - 28, INK, leading=19)
    source_line(cv, x2 + 14, ry + rh - 20, "AP")

    # ---- row 3: three cards
    ry3, rh3 = 732, 264
    rw3 = (CW - 32) // 3
    stories = [
        ("26 KILLED", "IN TUNNEL FIRE", scene_tunnel,
         "A truck tyre caught fire in a tunnel in Fujian, China, "
         "late Friday. 26 people were killed.",
         "Reuters"),
        ("AUSTRALIA BRACES", "FOR 40C HEAT", scene_heat,
         "Severe heat above 40C is forecast across Australian "
         "states, with a serious bushfire risk.",
         "Reuters"),
        ("ZAPORIZHZHIA", "BACK ON THE GRID", scene_nuclear,
         "The IAEA confirmed the Zaporizhzhia plant was "
         "reconnected to the grid after line repairs.",
         "IAEA"),
    ]
    for i, (h1, h2, scene, body, src) in enumerate(stories):
        x = M + i * (rw3 + 16)
        card(cv, x, ry3, rw3, rh3)
        cv.draw_text(x + 12, ry3 + 12, h1, 3, INK)
        cv.draw_text(x + 12, ry3 + 38, h2, 3, INK)
        scene(cv, x + 12, ry3 + 70, rw3 - 24, 64)
        cv.paragraph(x + 12, ry3 + 142, body, 2, rw3 - 24, INK,
                     leading=19)
        source_two_lines(cv, x + 12, ry3 + rh3 - 38, src)

    # ---- footer
    rule(cv, M, 1002, CW, INK, 2)
    cv.draw_text_center(
        M, 1008, CW,
        "All stories reported on Sunday 6 December 2026 (UTC).",
        2, GREY)
    return cv


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    cv = build_page()
    size = cv.save_png(out)
    print("wrote %s (%dx%d, %d bytes)" % (out, W, H, size))


if __name__ == "__main__":
    main()
