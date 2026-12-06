#!/usr/bin/env python3
"""Funniest Screenshot On Your Phone - make.fun entry.

Draws a phone lock screen, exactly as a real screenshot would look: the
time, the date, and a stack of Messages notifications from Mum that
escalate from "Call me" to "CALL ME" to "It's urgent" - and then the
punchline, "Never mind, I found the remote".

Pure Python standard library only (struct, zlib, os): no fonts, no
Pillow, no network. Text is rendered from a small built-in 5x7 bitmap
font, scaled up. The output is fully deterministic: same bytes on every
run.

Gate: /output/entry.png, PNG, at most 1 MiB and at most 1024x1024 px.
This image is 720x1024.
"""

import math
import os
import struct
import zlib

W, H = 720, 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- font --
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters, '#' = ink.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
}


# ------------------------------------------------------------- canvas ---
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i:i + 3] = bytes(rgb)

    def blend(self, x, y, rgb, alpha):
        """Alpha-blend rgb (0-255) over the pixel at x, y."""
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            a = alpha / 255.0
            for c in range(3):
                self.px[i + c] = int(self.px[i + c] * (1 - a) + rgb[c] * a)

    def fill_row(self, y, x0, x1, rgb):
        if y < 0 or y >= self.h:
            return
        x0, x1 = max(0, x0), min(self.w, x1)
        if x1 <= x0:
            return
        i = self._idx(x0, y)
        self.px[i:i + (x1 - x0) * 3] = bytes(rgb) * (x1 - x0)

    def fill_rect(self, x0, y0, x1, y1, rgb, alpha=255):
        for y in range(max(0, y0), min(self.h, y1)):
            if alpha == 255:
                self.fill_row(y, x0, x1, rgb)
            else:
                for x in range(max(0, x0), min(self.w, x1)):
                    self.blend(x, y, rgb, alpha)

    def circle(self, cx, cy, r, rgb, alpha=255):
        for y in range(max(0, cy - r), min(self.h, cy + r + 1)):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5)
            if alpha == 255:
                self.fill_row(y, cx - dx, cx + dx + 1, rgb)
            else:
                for x in range(max(0, cx - dx), min(self.w, cx + dx + 1)):
                    self.blend(x, y, rgb, alpha)

    def ellipse(self, cx, cy, rx, ry, rgb, alpha=255):
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            dx = int(rx * (1 - dy * dy) ** 0.5)
            if alpha == 255:
                self.fill_row(y, cx - dx, cx + dx + 1, rgb)
            else:
                for x in range(max(0, cx - dx), min(self.w, cx + dx + 1)):
                    self.blend(x, y, rgb, alpha)

    def round_rect(self, x0, y0, x1, y1, r, rgb, alpha=255):
        """Filled rounded rect, blended over what is underneath."""
        for y in range(max(0, y0), min(self.h, y1)):
            d = min(y - y0, y1 - 1 - y)
            if d < r:
                inset = int(r - (r * r - (r - d) * (r - d)) ** 0.5)
            else:
                inset = 0
            xa, xb = x0 + inset, x1 - inset
            if alpha == 255:
                self.fill_row(y, xa, xb, rgb)
            else:
                # Background here is the plain vertical gradient, so blend
                # against the stored pixel exactly.
                for x in range(max(0, xa), min(self.w, xb)):
                    self.blend(x, y, rgb, alpha)

    def text(self, x, y, s, string, rgb, bold=False):
        """Draw string with the 5x7 font at scale s. Returns width drawn."""
        cx = x
        for ch in string:
            glyph = FONT.get(ch, FONT["?"])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.fill_rect(cx + gx * s, y + gy * s,
                                       cx + (gx + 1) * s, y + (gy + 1) * s,
                                       rgb)
                        if bold:
                            self.fill_rect(cx + gx * s + 1, y + gy * s,
                                           cx + (gx + 1) * s + 1,
                                           y + (gy + 1) * s, rgb)
            cx += 6 * s
        return cx - x

    def text_width(self, s, string):
        return len(string) * 6 * s - s


# -------------------------------------------------------------- drawing --
WHITE = (255, 255, 255)
BLACK = (22, 22, 28)
GREY = (112, 112, 118)
GREEN = (52, 199, 89)
RED = (255, 69, 58)

# Vertical dusk gradient stops (y, rgb).
STOPS = [(0, (30, 30, 76)), (430, (96, 56, 128)), (760, (52, 32, 84)),
         (1024, (14, 11, 34))]


def gradient_row(y):
    for i in range(len(STOPS) - 1):
        y0, c0 = STOPS[i]
        y1, c1 = STOPS[i + 1]
        if y0 <= y <= y1:
            t = (y - y0) / max(1, y1 - y0)
            return tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3))
    return STOPS[-1][1]


def draw_status_bar(cv):
    # Cellular bars, bottom-aligned at y=42.
    heights = (8, 13, 18, 23)
    for i, h in enumerate(heights):
        x = 548 + i * 10
        cv.fill_rect(x, 42 - h, x + 7, 42, WHITE)
    # Wi-Fi: three arcs above a dot, centred on (606, 42).
    cx, cy = 606, 42
    for r in (9, 15, 21):
        for deg in range(-55, 56, 4):
            a = math.radians(deg)
            x = int(cx + r * math.sin(a))
            y = int(cy - r * math.cos(a))
            cv.fill_rect(x - 1, y - 1, x + 2, y + 2, WHITE)
    cv.circle(cx, cy - 2, 3, WHITE)
    # Battery outline + nub, 20% fill in low-battery red.
    cv.round_rect(640, 22, 688, 40, 5, WHITE, alpha=255)
    cv.round_rect(643, 25, 685, 37, 3, (20, 20, 40), alpha=255)
    cv.fill_rect(643, 25, 652, 37, RED)
    cv.fill_rect(688, 27, 693, 35, WHITE)


def draw_lock(cv):
    # Small padlock above the clock: U-shaped shackle + body.
    cv.fill_rect(354, 56, 358, 72, WHITE)   # shackle left
    cv.fill_rect(362, 56, 366, 72, WHITE)   # shackle right
    cv.fill_rect(354, 56, 366, 61, WHITE)   # shackle top
    cv.round_rect(348, 70, 372, 88, 4, WHITE)


def draw_notification(cv, y, time_label, message):
    x0, x1, h, r = 20, 700, 150, 28
    cv.round_rect(x0, y, x1, y + h, r, (255, 255, 255), alpha=205)
    # Messages app icon: green rounded square + white speech bubble.
    cv.round_rect(44, y + 18, 88, y + 62, 10, GREEN)
    cv.ellipse(66, y + 38, 13, 10, WHITE)
    cv.circle(58, y + 46, 5, WHITE)
    cv.text(100, y + 24, 2, "MESSAGES", GREY)
    tw = cv.text_width(2, time_label)
    cv.text(x1 - 24 - tw, y + 24, 2, time_label, GREY)
    cv.text(44, y + 72, 3, "Mum", BLACK, bold=True)
    cv.text(44, y + 108, 3, message, BLACK)


def draw_bottom(cv):
    # Flashlight (left) and camera (right) shortcut buttons.
    for cx in (95, 625):
        cv.circle(cx, 962, 26, WHITE, alpha=70)
    # Flashlight glyph: round lamp head + narrow handle.
    cv.circle(95, 950, 6, WHITE)
    cv.round_rect(92, 955, 98, 974, 3, WHITE)
    # Camera glyph: body + lens.
    cv.round_rect(612, 952, 638, 972, 4, WHITE)
    cv.circle(625, 962, 6, (30, 30, 76))
    cv.circle(625, 962, 3, WHITE)
    # Home indicator.
    cv.round_rect(290, 1004, 430, 1010, 3, WHITE, alpha=230)


def main():
    cv = Canvas(W, H)
    # Wallpaper: vertical dusk gradient.
    for y in range(H):
        cv.fill_row(y, 0, W, gradient_row(y))
    # Moon with a soft glow, top right - small so it never crowds the clock.
    cv.circle(612, 112, 62, (190, 175, 220), alpha=22)
    cv.circle(612, 112, 46, (210, 198, 235), alpha=38)
    cv.circle(612, 112, 32, (238, 232, 214))
    # Soft bokeh dots low on the wallpaper.
    cv.circle(120, 930, 26, (150, 110, 190), alpha=40)
    cv.circle(660, 920, 18, (190, 130, 170), alpha=40)

    draw_status_bar(cv)
    draw_lock(cv)

    # The clock.
    clock = "9:41"
    cw = cv.text_width(11, clock)
    cv.text((W - cw) // 2, 100, 11, clock, WHITE)
    # The date.
    date = "Sunday, December 6"
    dw = cv.text_width(3, date)
    cv.text((W - dw) // 2, 196, 3, date, WHITE)

    # The joke: four notifications from Mum.
    cards = [
        ("9:41 AM", "Call me"),
        ("9:41 AM", "CALL ME"),
        ("9:42 AM", "It's urgent"),
        ("9:42 AM", "Never mind, I found the remote"),
    ]
    y = 252
    for time_label, message in cards:
        draw_notification(cv, y, time_label, message)
        y += 166

    draw_bottom(cv)

    # --- PNG encode (colour type 2, 8-bit, filter 0 per row) ---
    def chunk(typ, data):
        return (struct.pack(">I", len(data)) + typ + data +
                struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))

    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += cv.px[yy * W * 3:(yy + 1) * W * 3]
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(png)
    print(f"wrote {OUT}: {len(png)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
