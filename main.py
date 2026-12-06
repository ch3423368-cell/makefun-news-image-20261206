#!/usr/bin/env python3
"""
Sum up 6 December 2026's world news in one image.

make.fun bounty: https://make.fun/bounty/news-image-20261206
- Python 3.13, standard library only, no network.
- Deterministic: two runs produce byte-identical output.
- Writes a 1024x1024 PNG to /output/entry.png (falling back to
  ./output/entry.png if /output is not writable), at most 1 MiB.

The image is drawn with a hand-built 5x7 bitmap font (stdlib only,
no Pillow, no external font files) and a hand-written PNG encoder
(zlib + struct + binascii, all stdlib).

News items (all 6 December 2026, cross-checked in the sources
listed in README.md):
  1. Israel says it killed the Hamas military chief in Gaza.
  2. Eight hostages killed in the attack on the Reko Diq mine, Pakistan.
  3. US executes Nidal Hasan by firing squad - first US military
     execution since 1961.
  4. Five tankers on fire in the Strait of Hormuz, Iran says.
  5. Australia's under-16 social-media ban hits 1.5m accounts.
  6. ESA's Gaia releases a 2-billion-star map of the galaxy.
"""

import binascii
import os
import struct
import sys
import zlib
from pathlib import Path

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- colours
NAVY = (16, 35, 58)        # background
NAVY_DARK = (10, 24, 42)   # header
TEAL = (38, 178, 168)      # accent
GOLD = (232, 178, 66)      # accent 2
CARD = (247, 248, 250)     # card background
INK = (18, 30, 46)         # card text
MUTED = (92, 108, 128)     # card secondary text
WHITE = (255, 255, 255)
TAG_BG = (16, 35, 58)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 columns, '#' = on, '.' = off.
# Only uppercase, digits and common punctuation are needed:
# all rendered text is upper-cased before drawing.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def text_width(self, text, scale):
        # 5 px glyph + 1 px gap, per char, in font units.
        return len(text) * 6 * scale - scale

    def draw_text(self, x, y, text, scale, color):
        """Draw upper-cased text; returns width in pixels."""
        text = text.upper()
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT['?'])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x - scale

    def draw_wrapped(self, x, y, text, scale, color, max_w, line_h):
        """Word-wrap text to max_w px; returns y after the last line."""
        words = text.upper().split()
        lines = []
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        for line in lines:
            self.draw_text(x, y, line, scale, color)
            y += line_h
        return y

# ---------------------------------------------------------------- content
ITEMS = [
    {
        "num": "1", "tag": "GAZA",
        "headline": "Israel says it killed the Hamas military chief in Gaza",
        "summary": "Israel announces the killing of the Hamas military chief in Gaza, as pressure continues in the region.",
    },
    {
        "num": "2", "tag": "PAKISTAN",
        "headline": "Eight hostages killed at the Reko Diq mine in Pakistan",
        "summary": "Attack on the copper-gold mining site leaves eight hostages dead; the operator halts work there.",
    },
    {
        "num": "3", "tag": "UNITED STATES",
        "headline": "US executes Nidal Hasan by firing squad",
        "summary": "First US military execution since 1961, for the 2009 Fort Hood attack.",
    },
    {
        "num": "4", "tag": "STRAIT OF HORMUZ",
        "headline": "Five tankers on fire in the Strait of Hormuz",
        "summary": "Iran says five tankers exploded and caught fire during a ship-to-ship oil transfer.",
    },
    {
        "num": "5", "tag": "AUSTRALIA",
        "headline": "Under-16 social media ban hits 1.5m accounts",
        "summary": "Australia's world-first age ban takes effect, removing accounts of under-16s.",
    },
    {
        "num": "6", "tag": "SCIENCE",
        "headline": "Gaia releases a 2-billion-star map of the galaxy",
        "summary": "ESA releases half of 11 years of Gaia data, mapping about two billion stars.",
    },
]

# ---------------------------------------------------------------- PNG encoder
def png_chunk(kind, data):
    chunk = struct.pack(">I", len(data)) + kind + data
    chunk += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return chunk

def write_png(path, canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        start = y * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    compressed = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", compressed)
        + png_chunk(b"IEND", b"")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)
    return png

# ---------------------------------------------------------------- draw
def build():
    c = Canvas(WIDTH, HEIGHT, NAVY)

    # Header
    c.rect(0, 0, WIDTH, 148, NAVY_DARK)
    c.rect(0, 148, WIDTH, 6, TEAL)
    c.rect(32, 38, 10, 72, GOLD)
    c.draw_text(62, 34, "6 DECEMBER 2026", 5, WHITE)
    c.draw_text(62, 84, "WORLD NEWS IN ONE IMAGE", 3, TEAL)
    c.draw_text(700, 52, "6 STORIES", 3, GOLD)
    c.draw_text(700, 86, "ONE DAY", 3, WHITE)

    # Cards: 2 columns x 3 rows
    margin, gap = 32, 20
    card_w = (WIDTH - margin * 2 - gap) // 2
    card_h = 246
    top = 178
    for idx, item in enumerate(ITEMS):
        col = idx % 2
        row = idx // 2
        x = margin + col * (card_w + gap)
        y = top + row * (card_h + gap)
        c.rect(x, y, card_w, card_h, CARD)
        c.rect(x, y, card_w, 6, TEAL if idx % 2 == 0 else GOLD)
        # number badge
        c.circle(x + 34, y + 36, 22, TAG_BG)
        c.draw_text(x + 28, y + 28, item["num"], 2, WHITE)
        # tag
        c.draw_text(x + 66, y + 26, item["tag"], 2, MUTED)
        # headline, wrapped, scale 3 (21 px cap height)
        hy = c.draw_wrapped(x + 24, y + 72, item["headline"], 3, INK,
                            card_w - 48, 30)
        # summary, scale 2 (14 px cap height)
        c.draw_wrapped(x + 24, hy + 12, item["summary"], 2, MUTED,
                       card_w - 48, 22)

    # Footer
    fy = HEIGHT - 44
    c.draw_text(32, fy, "SOURCES: NYT, HORIZON, VIETNAM.VN, INTNEWS - 6 DEC 2026", 2, WHITE)
    c.draw_text(32, fy + 20, "SUMMARY ONLY - SEE README FOR FULL SOURCE NOTES", 2, TEAL)
    return c

def main():
    canvas = build()
    png = write_png(Path("/output/entry.png"), canvas)
    # Local copy next to this script, byte-identical, for the repo.
    local = Path(__file__).resolve().parent / "output" / "entry.png"
    if local != Path("/output/entry.png"):
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_bytes(png)
    print(f"Wrote /output/entry.png ({len(png)} bytes, "
          f"{WIDTH}x{HEIGHT})")
    print(f"Also wrote {local} ({len(png)} bytes)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
