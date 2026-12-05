#!/usr/bin/env python3
"""Draw the front page of 5 December 2026's world news, 1024x1024 PNG.

Pure Python 3.13 standard library: hand-rolled 5x7 bitmap font, vector
drawing primitives and a minimal PNG encoder (zlib + CRC32). No network,
no third-party packages, fully deterministic output.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('#' = ink).
FONT = {
    'A': (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'B': ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    'C': (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    'D': ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    'E': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    'F': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    'G': (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    'H': ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'I': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    'J': ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    'K': ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    'L': ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    'M': ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    'N': ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    'O': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'P': ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    'Q': (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    'R': ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    'S': (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    'T': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    'U': ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'V': ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'W': ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'X': ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    'Y': ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    'Z': ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    '0': (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
    '1': ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    '2': (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    '3': ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    '4': ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    '5': ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    '6': (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    '7': ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    '8': (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    '9': (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    'a': ("     ", "     ", " ### ", "    #", " ####", "#   #", " ####"),
    'b': ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#### "),
    'c': ("     ", "     ", " ####", "#    ", "#    ", "#    ", " ####"),
    'd': ("    #", "    #", " ####", "#   #", "#   #", "#   #", " ####"),
    'e': ("     ", "     ", " ### ", "#   #", "#####", "#    ", " ### "),
    'f': ("  ## ", " #  #", " #   ", "#### ", " #   ", " #   ", " #   "),
    'g': ("     ", "     ", " ####", "#   #", "#   #", " ####", "    #"),
    'h': ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    'i': ("     ", "  #  ", "     ", " ##  ", "  #  ", "  #  ", " ### "),
    'j': ("     ", "   # ", "     ", "  ## ", "   # ", "   # ", "#  # "),
    'k': ("#    ", "#    ", "#  # ", "# #  ", "##   ", "# #  ", "#  # "),
    'l': (" ##  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    'm': ("     ", "     ", "## # ", "# # #", "# # #", "# # #", "# # #"),
    'n': ("     ", "     ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    'o': ("     ", "     ", " ### ", "#   #", "#   #", "#   #", " ### "),
    'p': ("     ", "     ", "#### ", "#   #", "#   #", "#### ", "#    "),
    'q': ("     ", "     ", " ####", "#   #", "#   #", " ####", "    #"),
    'r': ("     ", "     ", "# ## ", "##  #", "#    ", "#    ", "#    "),
    's': ("     ", "     ", " ####", "#    ", " ### ", "    #", "#### "),
    't': (" #   ", " #   ", "#### ", " #   ", " #   ", " #   ", "  ## "),
    'u': ("     ", "     ", "#   #", "#   #", "#   #", "#  ##", " ## #"),
    'v': ("     ", "     ", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'w': ("     ", "     ", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'x': ("     ", "     ", "#   #", " # # ", "  #  ", " # # ", "#   #"),
    'y': ("     ", "     ", "#   #", "#   #", "#   #", " ####", "    #"),
    'z': ("     ", "     ", "#####", "   # ", "  #  ", " #   ", "#####"),
    ' ': ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    '.': ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ',': ("     ", "     ", "     ", "     ", "     ", " ##  ", " #   "),
    "'": (" #   ", " #   ", " #   ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", " # # ", "     ", "     ", "     ", "     "),
    '-': ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    ':': ("     ", "     ", " ##  ", " ##  ", "     ", " ##  ", " ##  "),
    ';': ("     ", "     ", " ##  ", " ##  ", "     ", " ##  ", " #   "),
    '(': ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ')': ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    '%': ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    '&': (" ### ", "#   #", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    '/': ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    '!': ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    '?': (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    '$': ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    '+': ("     ", "     ", "  #  ", " ### ", "  #  ", "     ", "     "),
    '=': ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    '*': ("     ", " # # ", " ### ", "#####", " ### ", " # # ", "     "),
}

# ------------------------------------------------------------- canvas ----
W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
NAVY = (27, 58, 107)
RED = (178, 38, 30)
TEAL = (15, 107, 92)
ORANGE = (217, 123, 41)
GREEN = (46, 125, 50)
GREY = (90, 86, 76)
LIGHT_LINE = (196, 188, 168)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def fill(self, x0, y0, x1, y1, c):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        row = bytes(c) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect(self, x0, y0, x1, y1, c, t=1):
        self.fill(x0, y0, x1, y0 + t, c)
        self.fill(x0, y1 - t, x1, y1, c)
        self.fill(x0, y0, x0 + t, y1, c)
        self.fill(x1 - t, y0, x1, y1, c)

    def hline(self, x0, x1, y, c, t=1):
        self.fill(x0, y, x1, y + t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.fill(x, y0, x + t, y1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.fill(x, y, x + t, y + t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy; x += sx
            if e2 < dx:
                err += dx; y += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for a in range(360):
            import math
            x = int(cx + r * math.cos(math.radians(a)))
            y = int(cy + r * math.sin(math.radians(a)))
            self.fill(x, y, x + t, y + t, c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)


# -------------------------------------------------------------- text -----
def text_w(s, scale):
    return sum((6 if ch == ' ' else 6) for ch in s) * scale - scale


def draw_text(cv, x, y, s, scale, c, bold=False):
    """Draw text; returns width in px. Glyph advance is 6*scale."""
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            cx += 6 * scale
            continue
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == '#':
                    px, py = cx + col * scale, y + r * scale
                    cv.fill(px, py, px + scale, py + scale, c)
                    if bold:
                        cv.fill(px + 1, py, px + scale + 1, py + scale, c)
        cx += 6 * scale
    return cx - x - scale


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w px."""
    words = s.split(' ')
    lines, cur = [], ''
    for wd in words:
        trial = wd if not cur else cur + ' ' + wd
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_lines(cv, x, y, lines, scale, c, leading, bold=False):
    for ln in lines:
        draw_text(cv, x, y, ln, scale, c, bold)
        y += 7 * scale + leading
    return y

# ------------------------------------------------------------- icons -----
import math


def icon_burst(cv, cx, cy, r, c1, c2):
    for k in range(12):
        a = math.radians(k * 30)
        x1 = cx + int(0.35 * r * math.cos(a))
        y1 = cy + int(0.35 * r * math.sin(a))
        x2 = cx + int(r * math.cos(a))
        y2 = cy + int(r * math.sin(a))
        cv.line(x1, y1, x2, y2, c1, 5)
    cv.disc(cx, cy, int(r * 0.32), c2)


def icon_atom(cv, cx, cy, r, c):
    cv.ring(cx, cy, r, c, 3)
    for tilt in (35, -35):
        t = math.radians(tilt)
        for a in range(0, 360, 4):
            ar = math.radians(a)
            x = cx + int(r * math.cos(ar) * math.cos(t) - 0.45 * r * math.sin(ar) * math.sin(t))
            y = cy + int(r * math.sin(ar))
            cv.fill(x, y, x + 2, y + 2, c)
    cv.disc(cx, cy, 6, c)


def icon_bank(cv, x, y, w, h, c):
    cv.poly([(x, y + int(h * 0.35)), (x + w // 2, y), (x + w, y + int(h * 0.35))], c)
    cv.fill(x, y + int(h * 0.42), x + w, y + int(h * 0.48), c)
    for i in range(3):
        cx = x + int(w * (0.2 + 0.3 * i))
        cv.fill(cx - 4, y + int(h * 0.5), cx + 4, y + int(h * 0.88), c)
    cv.fill(x, y + int(h * 0.9), x + w, y + h, c)


def icon_bitcoin(cv, cx, cy, r):
    cv.disc(cx, cy, r, ORANGE)
    draw_text(cv, cx - 13, cy - 16, "B", 4, (255, 255, 255), bold=True)
    cv.vline(cx - 20, cy - 18, cy + 18, (255, 255, 255), 3)
    cv.vline(cx - 14, cy - 18, cy + 18, (255, 255, 255), 3)


def icon_scales(cv, cx, cy, s, c):
    cv.vline(cx, cy - 30, cy + 34, c, 4)
    cv.hline(cx - 30, cx + 30, cy - 30, c, 4)
    cv.disc(cx, cy - 30, 5, c)
    for sx in (-30, 30):
        cv.line(cx, cy - 30, sx + cx, cy - 8, c, 3)
        cv.poly([(sx + cx - 14, cy - 8), (sx + cx + 14, cy - 8),
                 (sx + cx, cy + 10)], c)
    cv.fill(cx - 24, cy + 34, cx + 24, cy + 40, c)


def icon_chess(cv, x, y, s, c1, c2):
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                cv.fill(x + col * s, y + r * s, x + (col + 1) * s, y + (r + 1) * s, c1)
    cv.rect(x, y, x + 4 * s, y + 4 * s, INK, 2)
    # pawn standing on the board
    px, py = x + 4 * s + 14, y + 4 * s
    cv.disc(px, py - 26, 9, c2)
    cv.poly([(px - 13, py), (px + 13, py), (px + 7, py - 20), (px - 7, py - 20)], c2)
    cv.fill(px - 15, py, px + 15, py + 5, c2)


# ------------------------------------------------------------ layout -----
STORIES = [
    dict(kicker="LEBANON  -  MIDDLE EAST", color=RED, icon="burst",
         headline="GRENADE WOUNDS 3 SOLDIERS AS HEZBOLLAH PROTESTS ROCK BEIRUT",
         body="A grenade and gunfire hit an army patrol on the airport road. Hezbollah called a \"Friday of Rage\" over an explosives case sent to a special court."),
    dict(kicker="RUSSIA", color=RED, icon="atom",
         headline="SAROV NUCLEAR CENTRE BLAST KILLS FIVE",
         body="A gunpowder charge blew up at Russia's main nuclear-weapons research site. Officials say no radiation leaked and the fire was quickly put out."),
    dict(kicker="INDIA  -  ECONOMY", color=GREEN, icon="bank",
         headline="INDIA'S BANK LIFTS RATES TO 6% IN SURPRISE JUMBO HIKE",
         body="The Reserve Bank raised its repo rate by half a point, the biggest rise since 2022, as inflation ran past its 6% limit."),
    dict(kicker="MARKETS", color=ORANGE, icon="bitcoin",
         headline="BITCOIN SLIDES UNDER $50,000 AS SECURITY FEARS GROW",
         body="The crypto fell under $50,000 as worries over encryption security shook traders and market fear hit a record low."),
    dict(kicker="UNITED STATES", color=NAVY, icon="scales",
         headline="BOLTON JAILED SIX MONTHS OVER CLASSIFIED NOTES",
         body="Ex-Trump adviser John Bolton was jailed for sending classified diary notes to family. He was also fined $2.25m."),
    dict(kicker="SPORT  -  CHESS", color=TEAL, icon="chess",
         headline="SINDAROV HOLDS LEAD AS GAME 9 ENDS IN A DRAW",
         body="Gukesh and Sindarov drew in 41 moves in Geneva. The Uzbek leads 5.5-3.5 in the World Chess Championship."),
]

TICKER_1 = "ALSO TODAY:  Four cheetah cubs born at Kuno, India - total now 66"
TICKER_2 = "5 December is World Soil Day and International Volunteer Day"


def draw_icon(cv, kind, cx, cy, r, color):
    if kind == "burst":
        icon_burst(cv, cx, cy, r, RED, ORANGE)
    elif kind == "atom":
        icon_atom(cv, cx, cy, r, RED)
    elif kind == "bank":
        icon_bank(cv, cx - r, cy - r, 2 * r, 2 * r, GREEN)
    elif kind == "bitcoin":
        icon_bitcoin(cv, cx, cy, r)
    elif kind == "scales":
        icon_scales(cv, cx, cy, r, NAVY)
    elif kind == "chess":
        icon_chess(cv, cx - r - 8, cy - r, 13, INK, TEAL)


def card(cv, x, y, w, h, st):
    cv.fill(x, y, x + w, y + h, (255, 253, 247))
    cv.rect(x, y, x + w, y + h, INK, 2)
    ix = x + w - 16 - 56
    iy = y + 12
    cv.fill(ix - 4, iy - 4, ix + 60, iy + 60, PAPER)
    cv.rect(ix - 4, iy - 4, ix + 60, iy + 60, LIGHT_LINE, 1)
    draw_icon(cv, st["icon"], ix + 26, iy + 26, 24, st["color"])
    draw_text(cv, x + 16, y + 14, st["kicker"], 2, st["color"], bold=True)
    hl = wrap(st["headline"], 3, w - 32 - 72)
    draw_lines(cv, x + 16, y + 40, hl, 3, INK, 4, bold=True)
    hy = y + 40 + len(hl) * (21 + 4)
    bl = wrap(st["body"], 2, w - 32)
    draw_lines(cv, x + 16, hy + 6, bl, 2, (40, 38, 32), 3)


def draw_page():
    cv = Canvas(W, H, PAPER)
    cv.rect(8, 8, 1016, 1016, INK, 2)
    cv.rect(14, 14, 1010, 1010, INK, 1)

    # masthead
    title = "THE WORLD TODAY"
    tw = text_w(title, 6)
    draw_text(cv, (W - tw) // 2, 30, title, 6, INK, bold=True)
    cv.hline(60, 964, 84, INK, 2)
    date = "SATURDAY, 5 DECEMBER 2026"
    dw = text_w(date, 3)
    draw_text(cv, (W - dw) // 2, 96, date, 3, RED, bold=True)
    sub = "THE DAY'S WORLD NEWS IN ONE IMAGE"
    sw = text_w(sub, 2)
    draw_text(cv, (W - sw) // 2, 124, sub, 2, INK)
    cv.hline(24, 1000, 146, INK, 3)
    cv.hline(24, 1000, 151, INK, 1)

    # lead story
    st = STORIES[0]
    cv.fill(24, 162, 1000, 366, (255, 253, 247))
    cv.rect(24, 162, 1000, 366, INK, 2)
    draw_text(cv, 40, 178, st["kicker"], 2, st["color"], bold=True)
    hl = wrap(st["headline"], 4, 730)
    draw_lines(cv, 40, 204, hl, 4, INK, 5, bold=True)
    hy = 204 + len(hl) * (28 + 5)
    bl = wrap(st["body"], 2, 730)
    draw_lines(cv, 40, hy + 10, bl, 2, (40, 38, 32), 3)
    cv.fill(776, 178, 984, 350, PAPER)
    cv.rect(776, 178, 984, 350, LIGHT_LINE, 1)
    draw_icon(cv, st["icon"], 880, 264, 62, st["color"])

    # grid of four stories
    cols = [24, 524]
    rows = [378, 598]
    for i, st in enumerate(STORIES[1:5]):
        card(cv, cols[i % 2], rows[i // 2], 476, 208, st)

    # bottom strip: chess
    st = STORIES[5]
    cv.fill(24, 818, 1000, 922, (255, 253, 247))
    cv.rect(24, 818, 1000, 922, INK, 2)
    cv.fill(40, 832, 136, 908, PAPER)
    cv.rect(40, 832, 136, 908, LIGHT_LINE, 1)
    draw_icon(cv, st["icon"], 88, 870, 30, st["color"])
    draw_text(cv, 152, 832, st["kicker"], 2, st["color"], bold=True)
    hl = wrap(st["headline"], 3, 830)
    draw_lines(cv, 152, 856, hl, 3, INK, 4, bold=True)
    hy = 856 + len(hl) * (21 + 4)
    bl = wrap(st["body"], 2, 830)
    draw_lines(cv, 152, hy + 4, bl, 2, (40, 38, 32), 3)

    # ticker
    cv.fill(24, 934, 1000, 1010, NAVY)
    draw_text(cv, 40, 944, TICKER_1, 2, (255, 255, 255), bold=True)
    draw_text(cv, 40, 970, TICKER_2, 2, (220, 226, 238))
    return cv


# -------------------------------------------------------------- png ------
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    cv = draw_page()
    data = encode_png(cv)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    with open(out, "wb") as f:
        f.write(data)
    print(f"wrote {out} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
