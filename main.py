#!/usr/bin/env python3
"""News front page for Thursday 3 December 2026 (make.fun news-image-20261203).

Draws a restrained one-page newspaper front page, 1024x1024, with a
hand-rolled PNG encoder (zlib/struct) and an in-code 5x7 bitmap font.
Python 3.13 standard library only: no Pillow, no system fonts, no network.

Layout: masthead with the date, two hero panels (Buffett, Kim), a 3x2 grid
of world scenes, two wide lower panels (OpenAI, MSF Gaza), and a two-row
news ticker. Every story is drawn from verified reporting of 3 Dec 2026.
The program is deterministic: two runs write byte-identical PNGs.
"""
import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (248, 244, 233)
INK = (25, 25, 25)
GREY = (90, 88, 82)
RED = (179, 38, 30)
NAVY = (31, 56, 100)
GOLD = (201, 162, 39)
TEAL = (15, 118, 110)
BLUE = (29, 78, 216)
SKY = (135, 206, 235)
SEA = (23, 94, 140)
DARK = (18, 18, 20)
WHITE = (255, 255, 255)
CREAM = (242, 234, 214)

# 5x7 bitmap font. Each glyph is 7 rows of 5 bits ("1" = ink).
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
}
FONT.update({
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
})
FONT.update({
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
})
FONT.update({
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "$": ("00100", "01110", "10100", "01110", "00101", "01110", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
})


def new_canvas():
    img = bytearray(W * H * 3)
    for i in range(0, len(img), 3):
        img[i] = PAPER[0]
        img[i + 1] = PAPER[1]
        img[i + 2] = PAPER[2]
    return img


def put(img, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        img[o] = color[0]
        img[o + 1] = color[1]
        img[o + 2] = color[2]


def fill_rect(img, x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            o = base + (xx - x0) * 3
            img[o] = color[0]
            img[o + 1] = color[1]
            img[o + 2] = color[2]


def rect_border(img, x, y, w, h, color, t=2):
    fill_rect(img, x, y, w, t, color)
    fill_rect(img, x, y + h - t, w, t, color)
    fill_rect(img, x, y, t, h, color)
    fill_rect(img, x + w - t, y, t, h, color)


def disc(img, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                put(img, xx, yy, color)


def ring(img, cx, cy, r, color, t=3):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if (r - t) * (r - t) <= d2 <= (r + t) * (r + t):
                put(img, xx, yy, color)


def line(img, x0, y0, x1, y1, color, t=2):
    dx = x1 - x0
    dy = y1 - y0
    n = max(abs(dx), abs(dy), 1)
    for i in range(n + 1):
        x = x0 + dx * i // n
        y = y0 + dy * i // n
        fill_rect(img, x - t // 2, y - t // 2, t, t, color)


def tri(img, pts, color):
    (x0, y0), (x1, y1), (x2, y2) = pts
    minx = max(0, min(x0, x1, x2))
    maxx = min(W - 1, max(x0, x1, x2))
    miny = max(0, min(y0, y1, y2))
    maxy = min(H - 1, max(y0, y1, y2))
    d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if d == 0:
        return
    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
            b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
            c = 1 - a - b
            if a >= 0 and b >= 0 and c >= 0:
                put(img, xx, yy, color)


def text_width(text, scale):
    return len(text) * (5 * scale + 1) - 1


def draw_text(img, x, y, text, scale, color, bold=False):
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    px = cx + col * scale
                    py = y + row * scale
                    fill_rect(img, px, py, scale, scale, color)
                    if bold:
                        fill_rect(img, px + 1, py, scale, scale, color)
        cx += 5 * scale + 1
    return cx


def draw_center(img, cx, y, text, scale, color, bold=False):
    w = text_width(text, scale)
    draw_text(img, cx - w // 2, y, text, scale, color, bold)


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(img):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += img[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    return png


# ---- scene illustrations (flat, high-contrast, one idea each) ----

def ill_buffett(img, x, y, w, h):
    fill_rect(img, x, y, w, h, NAVY)
    disc(img, x + w // 2, y + h // 2 - 6, 52, GOLD)
    ring(img, x + w // 2, y + h // 2 - 6, 52, (232, 196, 90), 3)
    draw_text(img, x + w // 2 - 14, y + h // 2 - 32, "$", 7, NAVY, bold=True)
    for i, bh in enumerate((18, 34, 26, 48, 40)):
        bx = x + 26 + i * 30
        fill_rect(img, bx, y + h - 12 - bh, 20, bh, WHITE)
    line(img, x + 16, y + h - 12, x + w - 16, y + h - 12, WHITE, 3)


def ill_kim(img, x, y, w, h):
    fill_rect(img, x, y, w, h, (122, 12, 12))
    fill_rect(img, x, y + h - 46, w, 46, (60, 6, 6))
    fill_rect(img, x + 30, y + h - 96, w - 60, 52, (20, 20, 20))
    for i in range(6):
        wx = x + 44 + i * 34
        fill_rect(img, wx, y + h - 86, 22, 20, (255, 214, 90))
    disc(img, x + 52, y + h - 26, 11, INK)
    disc(img, x + w - 52, y + h - 26, 11, INK)
    line(img, x + w - 70, y + 12, x + w - 70, y + 58, WHITE, 3)
    tri(img, [(x + w - 70, y + 12), (x + w - 34, y + 24), (x + w - 70, y + 36)], RED)
    disc(img, x + w - 52, y + 24, 4, WHITE)


def ill_kyiv(img, x, y, w, h):
    fill_rect(img, x, y, w, h, (38, 48, 74))
    for i, bh in enumerate((34, 52, 44, 62, 38)):
        bx = x + 14 + i * 30
        fill_rect(img, bx, y + h - bh, 22, bh, (16, 20, 34))
        fill_rect(img, bx + 5, y + h - bh + 8, 4, 4, (255, 214, 90))
        fill_rect(img, bx + 13, y + h - bh + 20, 4, 4, (255, 214, 90))
    cx = x + w - 58
    cy = y + 34
    for dx, dy in ((0, -26), (18, -18), (26, 0), (18, 18), (0, 26),
                   (-18, 18), (-26, 0), (-18, -18)):
        tri(img, [(cx, cy), (cx + dx, cy + dy), (cx + dy // 2, cy - dx // 2)], (255, 122, 26))
    disc(img, cx, cy, 12, (255, 190, 60))


def ill_un(img, x, y, w, h):
    fill_rect(img, x, y, w, h, (27, 90, 160))
    r = h // 2 - 2
    cx = x + w // 2
    cy = y + h // 2
    disc(img, cx, cy, r, WHITE)
    ring(img, cx, cy, r, (200, 220, 245), 2)
    fill_rect(img, cx - 20, cy - 14, 40, 28, (27, 90, 160))
    for i in range(4):
        ly = cy - 9 + i * 6
        fill_rect(img, cx - 15, ly, 30, 3, WHITE)
    fill_rect(img, x + 12, y + h - 6, w - 24, 3, WHITE)


def ill_clipper(img, x, y, w, h):
    fill_rect(img, x, y, w, h, (8, 10, 26))
    for sx, sy in ((30, 14), (90, 26), (150, 10), (210, 30), (260, 16)):
        disc(img, x + sx, y + sy, 2, WHITE)
    disc(img, x + 62, y + h - 34, 26, (37, 120, 220))
    disc(img, x + 54, y + h - 40, 12, (46, 160, 90))
    disc(img, x + 72, y + h - 26, 8, (46, 160, 90))
    fill_rect(img, x + w - 110, y + 22, 52, 20, (200, 205, 215))
    tri(img, [(x + w - 58, y + 32), (x + w - 30, y + 22), (x + w - 30, y + 42)], (240, 240, 240))
    fill_rect(img, x + w - 128, y + 26, 16, 12, GOLD)
    line(img, x + 88, y + h - 34, x + w - 110, y + 32, (255, 214, 90), 2)


def ill_mauritania(img, x, y, w, h):
    fill_rect(img, x, y, w, h, SEA)
    fill_rect(img, x, y, w, h // 4, (70, 70, 78))
    for i in range(3):
        wy = y + h - 12 - i * 10
        for xx in range(x + 8, x + w - 8, 26):
            line(img, xx, wy, xx + 14, wy - 4, WHITE, 2)
    hull_y = y + h // 2 + 2
    fill_rect(img, x + w // 2 - 62, hull_y, 124, 12, (60, 30, 18))
    tri(img, [(x + w // 2 - 40, hull_y), (x + w // 2, y + 4),
              (x + w // 2 + 8, hull_y)], WHITE)
    line(img, x + w // 2, y + 4, x + w // 2, hull_y, (200, 200, 200), 3)


def ill_china(img, x, y, w, h):
    fill_rect(img, x, y, w, h, (12, 14, 20))
    r = h // 2 - 4
    cx = x + w // 2
    cy = y + h // 2
    disc(img, cx, cy, r, (60, 10, 10))
    ring(img, cx, cy, r, RED, 3)
    s = r // 3
    for dx, dy in ((0, -s), (s, 0), (0, s), (-s, 0)):
        disc(img, cx + dx, cy + dy, 3, GOLD)
    disc(img, cx, cy, 4, GOLD)
    fill_rect(img, x + 12, y + h - 16, 30, 10, (200, 205, 215))
    fill_rect(img, x + w - 42, y + 6, 30, 10, (200, 205, 215))
    line(img, x + 42, y + h - 11, x + w - 42, y + 11, (255, 214, 90), 2)


def ill_caine(img, x, y, w, h):
    fill_rect(img, x, y, w, h, (24, 22, 18))
    r = h // 2 - 5
    cx = x + 52
    cy = y + h // 2
    disc(img, cx, cy, r, (40, 38, 34))
    ring(img, cx, cy, r, GOLD, 3)
    for dx, dy in ((0, -r + 8), (r - 8, 0), (0, r - 8), (-r + 8, 0)):
        disc(img, cx + dx, cy + dy, 5, GOLD)
    disc(img, cx, cy, 5, GOLD)
    sx = x + w - 150
    fill_rect(img, sx, y + 8, 130, 6, GOLD)
    fill_rect(img, sx, y + h - 14, 130, 6, GOLD)
    for i in range(3):
        fy = y + 20 + i * 9
        fill_rect(img, sx, fy, 130, 3, (201, 162, 39))


def ill_openai(img, x, y, w, h):
    fill_rect(img, x, y, w, h, (16, 163, 127))
    disc(img, x + w // 2, y + h // 2, 40, WHITE)
    ring(img, x + w // 2, y + h // 2, 40, (200, 245, 235), 2)
    draw_text(img, x + w // 2 - 22, y + h // 2 - 17, "AI", 5, (16, 163, 127), bold=True)
    fill_rect(img, x + 14, y + h - 12, w - 28, 3, WHITE)


def ill_msf(img, x, y, w, h):
    fill_rect(img, x, y, w, h, (240, 238, 230))
    fill_rect(img, x + 16, y + h - 40, 26, 40, (120, 118, 112))
    fill_rect(img, x + 48, y + h - 52, 22, 52, (90, 88, 82))
    fill_rect(img, x + 76, y + h - 34, 30, 34, (140, 138, 130))
    tri(img, [(x + 16, y + h - 40), (x + 29, y + h - 52), (x + 42, y + h - 40)], (120, 118, 112))
    cx = x + w - 56
    cy = y + h // 2
    fill_rect(img, cx - 8, cy - 26, 16, 52, RED)
    fill_rect(img, cx - 26, cy - 8, 52, 16, RED)


def draw_masthead(img):
    fill_rect(img, 0, 0, W, 150, PAPER)
    draw_center(img, W // 2, 16, "THE WORLD IN ONE PAGE", 2, RED, bold=True)
    draw_center(img, W // 2, 46, "THURSDAY 3 DECEMBER 2026", 4, INK, bold=True)
    draw_center(img, W // 2, 96, "THE DAY'S WORLD NEWS - IN ONE IMAGE", 2, GREY, bold=True)
    fill_rect(img, 16, 126, W - 32, 4, INK)
    fill_rect(img, 16, 136, W - 32, 2, INK)


def draw_hero(img, x, y, w, h, ill, head_lines, sub):
    rect_border(img, x, y, w, h, INK, 3)
    fill_rect(img, x + 3, y + 3, w - 6, h - 6, PAPER)
    ill(img, x + 3, y + 3, w - 6, 150)
    ty = y + 3 + 150 + 16
    for ln in head_lines:
        draw_text(img, x + 16, ty, ln, 3, INK, bold=True)
        ty += 27
    draw_text(img, x + 16, ty + 4, sub, 2, INK, bold=True)


def draw_cell(img, x, y, w, h, ill, head_lines, sub):
    rect_border(img, x, y, w, h, INK, 2)
    fill_rect(img, x + 2, y + 2, w - 4, h - 4, PAPER)
    ill(img, x + 2, y + 2, w - 4, 62)
    ty = y + 2 + 62 + 8
    for ln in head_lines:
        draw_text(img, x + 12, ty, ln, 3, INK, bold=True)
        ty += 25
    draw_text(img, x + 12, ty + 2, sub, 2, INK, bold=True)


def draw_wide(img, x, y, w, h, ill, head, sub):
    rect_border(img, x, y, w, h, INK, 2)
    fill_rect(img, x + 2, y + 2, w - 4, h - 4, PAPER)
    ill(img, x + 2, y + 2, 130, h - 4)
    tx = x + 2 + 130 + 16
    draw_text(img, tx, y + 34, head, 3, INK, bold=True)
    draw_text(img, tx, y + 72, sub, 2, INK, bold=True)
    fill_rect(img, x + 2 + 130, y + 2, 2, h - 4, INK)


def draw_ticker(img):
    fill_rect(img, 0, 910, W, 100, DARK)
    fill_rect(img, 0, 910, W, 3, GOLD)
    fill_rect(img, 0, 956, W, 2, (70, 70, 74))
    row1 = ("DELIMITATION BILL PASSES", "BRENT ABOVE $96",
            "PANTONE AQUA SPLASH", "CLOUD ONE HACKED")
    row2 = ("SINNER KNEE SURGERY", "SCHUMER KEEPS SENATE JOB",
            "YEN BREAKS 160", "SLOPAGANDA WORD OF YEAR")
    for items, ty in ((row1, 922), (row2, 966)):
        total = sum(text_width(t, 2) for t in items)
        gaps = 3 * 26
        x = (W - total - gaps) // 2
        for i, t in enumerate(items):
            draw_text(img, x, ty, t, 2, WHITE, bold=True)
            x += text_width(t, 2)
            if i < len(items) - 1:
                disc(img, x + 13, ty + 7, 3, GOLD)
                x += 26


def build():
    img = new_canvas()
    draw_masthead(img)
    draw_hero(img, 16, 160, 490, 260, ill_buffett,
              ["BUFFETT DIES", "AT 96"], "ORACLE OF OMAHA")
    draw_hero(img, 518, 160, 490, 260, ill_kim,
              ["KIM ENDS BEIJING", "VISIT"], "FIRST STATE VISIT SINCE 1982")
    cells = [
        (16, 430, ill_kyiv, ["KYIV DRONE", "STRIKES"], "17+ DEAD, EMBASSY HIT"),
        (348, 430, ill_un, ["UN: WAR CRIMES", "IN LEBANON"], "REPORT FINDS ABUSES"),
        (680, 430, ill_clipper, ["CLIPPER FLIES", "BY EARTH"], "GRAVITY BOOST TO JUPITER"),
        (16, 601, ill_mauritania, ["MAURITANIA BOAT", "DISASTER"], "224 FEARED DEAD"),
        (348, 601, ill_china, ["CHINA SPACE", "WEAPON"], "PENTAGON CONFIRMS TEST"),
        (680, 601, ill_caine, ["CAINE DIES AT 93"], "160 FILMS, TWO OSCARS"),
    ]
    for cx, cy, ill, head, sub in cells:
        draw_cell(img, cx, cy, 320, 159, ill, head, sub)
    draw_wide(img, 16, 770, 490, 130, ill_openai,
              "OPENAI SUES APPLE", "TRADE SECRETS CASE")
    draw_wide(img, 518, 770, 490, 130, ill_msf,
              "MSF STAFF KILLED", "GAZA CLINIC STRIKE")
    draw_ticker(img)
    return encode_png(img)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    data = build()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, 1024x1024)" % (path, len(data)))


if __name__ == "__main__":
    main()
