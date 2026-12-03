# news-image-20261203: a front page for Thursday 3 December 2026.
# Pure Python 3.13 standard library: hand-rolled PNG encoder (zlib +
# struct), a 5x7 bitmap font authored in this file, and code-drawn
# shapes only. No Pillow, no system fonts, no network, no randomness:
# two runs write byte-identical PNGs.
import math
import os
import struct
import zlib
from binascii import crc32

W = 1024
H = 1024
PAPER = (245, 239, 224)
INK = (20, 20, 20)
RED = (176, 30, 36)
NAVY = (31, 58, 95)
GOLD = (201, 162, 39)
GREEN = (46, 107, 52)
BLUE = (43, 94, 167)
GREY = (120, 116, 104)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(xx, yy, c)


def hline(x, y, w, c):
    rect(x, y, w, 1, c)


def vline(x, y, h, c):
    rect(x, y, 1, h, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                px(xx, yy, c)


def ring(cx, cy, r, c, t=3):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - t) ** 2 <= d <= (r + t) ** 2:
                px(xx, yy, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(cy - ry, cy + ry + 1):
        for xx in range(cx - rx, cx + rx + 1):
            if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                px(xx, yy, c)


def triangle(x0, y0, x1, y1, x2, y2, c):
    minx = min(x0, x1, x2)
    maxx = max(x0, x1, x2)
    miny = min(y0, y1, y2)
    maxy = max(y0, y1, y2)
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if den == 0:
        return
    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
            b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
            cc = 1 - a - b
            if a >= 0 and b >= 0 and cc >= 0:
                px(xx, yy, c)


# 5x7 bitmap font, one line per glyph: 7 rows of 5 bits each.
FONT_RAW = [
    "A:01110,10001,10001,11111,10001,10001,10001",
    "B:11110,10001,10001,11110,10001,10001,11110",
    "C:01110,10001,10000,10000,10000,10001,01110",
    "D:11110,10001,10001,10001,10001,10001,11110",
    "E:11111,10000,10000,11110,10000,10000,11111",
    "F:11111,10000,10000,11110,10000,10000,10000",
    "G:01110,10001,10000,10111,10001,10001,01111",
    "H:10001,10001,10001,11111,10001,10001,10001",
    "I:01110,00100,00100,00100,00100,00100,01110",
    "J:00111,00010,00010,00010,00010,10010,01100",
    "K:10001,10010,10100,11000,10100,10010,10001",
    "L:10000,10000,10000,10000,10000,10000,11111",
    "M:10001,11011,10101,10101,10001,10001,10001",
    "N:10001,11001,10101,10011,10001,10001,10001",
    "O:01110,10001,10001,10001,10001,10001,01110",
    "P:11110,10001,10001,11110,10000,10000,10000",
]
FONT_RAW += [
    "Q:01110,10001,10001,10001,10101,10010,01101",
    "R:11110,10001,10001,11110,10100,10010,10001",
    "S:01111,10000,10000,01110,00001,00001,11110",
    "T:11111,00100,00100,00100,00100,00100,00100",
    "U:10001,10001,10001,10001,10001,10001,01110",
    "V:10001,10001,10001,10001,10001,01010,00100",
    "W:10001,10001,10001,10101,10101,11011,10001",
    "X:10001,10001,01010,00100,01010,10001,10001",
    "Y:10001,10001,01010,00100,00100,00100,00100",
    "Z:11111,00001,00010,00100,01000,10000,11111",
    "0:01110,10001,10011,10101,11001,10001,01110",
    "1:00100,01100,00100,00100,00100,00100,01110",
    "2:01110,10001,00001,00110,01000,10000,11111",
    "3:11111,00010,00100,00010,00001,10001,01110",
    "4:00010,00110,01010,10010,11111,00010,00010",
    "5:11111,10000,11110,00001,00001,10001,01110",
]
FONT_RAW += [
    "6:00110,01000,10000,11110,10001,10001,01110",
    "7:11111,00001,00010,00100,01000,01000,01000",
    "8:01110,10001,10001,01110,10001,10001,01110",
    "9:01110,10001,10001,01111,00001,00010,01100",
    " :00000,00000,00000,00000,00000,00000,00000",
    ".:00000,00000,00000,00000,00000,01100,01100",
    ",:00000,00000,00000,00000,01100,00100,01000",
    "::00000,01100,01100,00000,01100,01100,00000",
    "':00100,00100,01000,00000,00000,00000,00000",
    "-:00000,00000,00000,01110,00000,00000,00000",
    "!:00100,00100,00100,00100,00100,00000,00100",
    "&:01100,10010,10100,01000,10101,10010,01101",
    "(:00010,00100,01000,01000,01000,00100,00010",
    "):01000,00100,00010,00010,00010,00100,01000",
    "/:00001,00010,00010,00100,01000,01000,10000",
    "%:11001,11010,00010,00100,01000,01011,10011",
    "$:00100,01111,10100,01110,00101,11110,00100",
]


def build_font():
    font = {}
    for entry in FONT_RAW:
        ch, rows = entry.split(":", 1)
        font[ch] = rows.split(",")
    return font


FONT = build_font()


def draw_char(ch, x, y, s, c):
    glyph = FONT.get(ch)
    if glyph is None:
        return
    for row in range(7):
        bits = glyph[row]
        for col in range(5):
            if bits[col] == "1":
                rect(x + col * s, y + row * s, s, s, c)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def text(s, x, y, scale, c):
    cx = x
    for ch in s:
        draw_char(ch, cx, y, scale, c)
        cx += 6 * scale


def text_center(s, cx, y, scale, c):
    text(s, cx - text_width(s, scale) // 2, y, scale, c)


def png_chunk(kind, data):
    out = struct.pack(">I", len(data))
    out += kind
    out += data
    out += struct.pack(">I", crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)
    data = b"\x89PNG\r\n\x1a\n"
    data += png_chunk(b"IHDR", ihdr)
    data += png_chunk(b"IDAT", comp)
    data += png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def panel(x, y, w, h):
    rect(x, y, w, h, WHITE)
    rect(x, y, w, 3, INK)
    rect(x, y, 3, h, INK)
    rect(x + w - 3, y, 3, h, INK)
    rect(x, y + h - 3, w, 3, INK)


def rule(x, y, w, c=INK):
    hline(x, y, w, c)
    hline(x, y + 3, w, c)


def draw_chart(x, y, w, h):
    # Rising bars + trend line with an arrowhead.
    bars = [0.35, 0.5, 0.45, 0.65, 0.6, 0.85, 1.0]
    bw = w // len(bars)
    for i, f in enumerate(bars):
        bh = int(h * f)
        rect(x + i * bw + 3, y + h - bh, bw - 6, bh, NAVY)
    pts = []
    for i, f in enumerate(bars):
        pts.append((x + i * bw + bw // 2, y + h - int(h * f) - 8))
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED)
        line(pts[i][0] + 1, pts[i][1], pts[i + 1][0] + 1, pts[i + 1][1], RED)
    tip = pts[-1]
    triangle(tip[0], tip[1] - 12, tip[0] - 10, tip[1] + 2,
             tip[0] + 12, tip[1] - 2, RED)


def draw_figure(x, y, s):
    # A suited figure: head, shoulders, tie. s = overall height.
    head_r = s // 6
    cx = x + s // 2
    circle(cx, y + head_r + 6, head_r, INK)
    triangle(cx - s // 2, y + s, cx + s // 2, y + s,
             cx - s // 5, y + s // 2, INK)
    triangle(cx - s // 2, y + s, cx + s // 2, y + s,
             cx + s // 5, y + s // 2, INK)
    triangle(cx - 7, y + s // 2 + 4, cx + 7, y + s // 2 + 4,
             cx, y + s - 6, RED)


def draw_train(x, y, w, h):
    body_h = h * 2 // 3
    rect(x, y, w, body_h, GREEN)
    rect(x + w // 8, y + body_h // 5, w // 4, body_h // 3, WHITE)
    rect(x + w // 2, y + body_h // 5, w // 4, body_h // 3, WHITE)
    circle(x + w // 5, y + body_h + 10, 12, INK)
    circle(x + w // 2, y + body_h + 10, 12, INK)
    circle(x + w * 4 // 5, y + body_h + 10, 12, INK)
    hline(x - 10, y + body_h + 24, w + 20, INK)
    hline(x - 10, y + body_h + 30, w + 20, INK)
    rect(x + w // 2 - 2, y - 26, 4, 26, INK)
    triangle(x + w // 2 + 2, y - 26, x + w // 2 + 2, y - 6,
             x + w // 2 + 30, y - 16, RED)


def draw_camera(x, y, w, h):
    # Two film reels on top, body below, big centred lens.
    reel_r = h // 5
    cy = y + reel_r
    circle(x + w // 6, cy, reel_r, INK)
    circle(x + w // 6, cy, reel_r // 2, WHITE)
    circle(x + w * 5 // 6, cy, reel_r, INK)
    circle(x + w * 5 // 6, cy, reel_r // 2, WHITE)
    rect(x, y + reel_r, w, h - reel_r, INK)
    rect(x + w // 4, y + reel_r + 6, w // 2, 8, RED)
    lens_cy = y + reel_r + (h - reel_r) // 2 + 6
    circle(x + w // 2, lens_cy, h // 4, WHITE)
    circle(x + w // 2, lens_cy, h // 6, NAVY)
    circle(x + w // 2, lens_cy, h // 12, WHITE)


def ellipse_ring(cx, cy, rx, ry, c):
    for a in range(360):
        ox = int(cx + rx * math.cos(math.radians(a)))
        oy = int(cy + ry * math.sin(math.radians(a)))
        px(ox, oy, c)
        px(ox + 1, oy, c)


def draw_satellite(x, y, w, h):
    cy = y + h // 2
    cx = x + w // 2
    ellipse_ring(cx, cy, w // 2 - 8, h // 2 - 4, GREY)
    rect(x, cy - 18, w // 4 + 20, 36, BLUE)
    rect(x + w * 3 // 4 - 20, cy - 18, w // 4 + 20, 36, BLUE)
    rect(cx - 40, cy - 26, 80, 52, GOLD)
    rect(cx - 40, cy - 26, 80, 8, INK)
    circle(cx, cy, 9, RED)
    circle(x + w // 8, y + 8, 3, GOLD)
    circle(x + w * 7 // 8, y + h - 12, 3, GOLD)


def draw_clinic(x, y, w, h):
    # A small clinic: modest gable roof, big red cross on the wall.
    rect(x + w // 6, y + h // 3, w * 2 // 3, h * 2 // 3, (232, 226, 210))
    triangle(x + w // 6 - 8, y + h // 3, x + w * 5 // 6 + 8, y + h // 3,
             x + w // 2, y + h // 12, INK)
    cx = x + w // 2
    cy = y + h // 3 + h // 5
    rect(cx - 12, cy - 28, 24, 56, RED)
    rect(cx - 40, cy - 12, 80, 24, RED)
    rect(cx - 14, y + h - 16, 28, 16, INK)


def draw_vs(x, y, w, h):
    cy = y + h // 2
    # Chat bubble on the left (OpenAI side).
    bx, by, bw, bh = x, y + h // 4, w // 3, h // 2
    rect(bx, by, bw, bh, NAVY)
    triangle(bx + bw // 4, by + bh, bx + bw // 2, by + bh,
             bx + bw // 4, by + bh + 16, NAVY)
    circle(bx + bw // 4, by + bh // 2, 5, WHITE)
    circle(bx + bw // 2, by + bh // 2, 5, WHITE)
    circle(bx + bw * 3 // 4, by + bh // 2, 5, WHITE)
    text_center("VS", x + w // 2, cy - 21, 3, RED)
    # Apple on the right.
    ax = x + w * 2 // 3 + w // 12
    circle(ax, cy, h // 4, RED)
    circle(ax + h // 6, cy - 4, h // 5, RED)
    line(ax + h // 12, cy - h // 4, ax + h // 6, cy - h // 3, GREEN)
    ellipse(ax + h // 4, cy - h // 3, 16, 7, GREEN)


def draw_tennis(x, y, w, h):
    rect(x, y, w, h, GREEN)
    rect(x + 6, y + 6, w - 12, h - 12, (46, 140, 60))
    hline(x + 6, y + h // 2, w - 12, WHITE)
    vline(x + w // 2, y + 6, h - 12, WHITE)
    circle(x + w // 4, y + h // 4, 16, (220, 230, 60))
    circle(x + w * 3 // 4, y + h * 3 // 4, 16, (220, 230, 60))
    ring(x + w // 2, y + h // 2, 12, WHITE)


def draw_masthead():
    rect(24, 24, 976, 126, INK)
    text_center("THE WORLD IN ONE IMAGE", 512, 42, 2, WHITE)
    text_center("THURSDAY 3 DECEMBER 2026", 512, 76, 5, WHITE)
    rule(24, 158, 976)


def draw_lead():
    panel(24, 172, 616, 388)
    text_center("BUFFETT DIES AT 96", 332, 190, 4, INK)
    text_center("ORACLE OF OMAHA", 332, 234, 2, RED)
    hline(64, 262, 536, RED)
    text("96", 64, 296, 11, NAVY)
    draw_chart(280, 300, 320, 180)
    text_center("BERKSHIRE HATHAWAY CONFIRMS", 332, 516, 2, INK)


def draw_right():
    panel(656, 172, 344, 188)
    text_center("KIM IN BEIJING", 828, 186, 3, INK)
    text_center("STATE VISIT TO CHINA", 828, 216, 2, RED)
    draw_train(686, 268, 284, 56)
    panel(656, 372, 344, 188)
    text_center("CAINE DIES AT 93", 828, 386, 3, INK)
    text_center("160 FILMS, TWO OSCARS", 828, 416, 2, RED)
    draw_camera(716, 448, 224, 80)


def draw_bottom():
    panel(24, 576, 480, 184)
    text_center("CHINA SPACE WEAPON", 264, 590, 3, INK)
    text_center("PENTAGON CONFIRMS TEST", 264, 618, 2, RED)
    draw_satellite(64, 644, 400, 96)
    panel(520, 576, 480, 184)
    text_center("MSF STAFF KILLED", 760, 590, 3, INK)
    text_center("GAZA CLINIC STRIKE", 760, 618, 2, RED)
    draw_clinic(560, 644, 400, 96)
    panel(24, 776, 480, 184)
    text_center("OPENAI SUES APPLE", 264, 790, 3, INK)
    text_center("TRADE SECRETS CASE", 264, 818, 2, RED)
    draw_vs(64, 844, 400, 96)
    panel(520, 776, 480, 184)
    text_center("SINNER KNEE SURGERY", 760, 790, 3, INK)
    text_center("AUSTRALIAN OPEN IN DOUBT", 760, 818, 2, RED)
    draw_tennis(560, 844, 400, 96)


def draw_footer():
    rule(24, 968, 976)
    text("PANTONE AQUA SPLASH", 24, 982, 2, INK)
    text("CLOUD ONE HACKED", 280, 982, 2, INK)
    text("INDIA BILL PASSES", 540, 982, 2, INK)
    text("BRENT ABOVE $96", 800, 982, 2, INK)


def main():
    rect(0, 0, W, H, PAPER)
    rect(8, 8, 1008, 6, INK)
    rect(8, 1010, 1008, 6, INK)
    rect(8, 8, 6, 1008, INK)
    rect(1010, 8, 6, 1008, INK)
    draw_masthead()
    draw_lead()
    draw_right()
    draw_bottom()
    draw_footer()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    size = write_png(path)
    print("wrote", path, size, "bytes")


if __name__ == "__main__":
    main()
