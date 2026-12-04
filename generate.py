#!/usr/bin/env python3
"""Draw 'THE WORLD TODAY' — a front-page summary of the world news of
Friday 4 December 2026. Deterministic: fixed layout, fixed strings, no
network, no timestamps, no randomness. Writes entry.png (1024x1024)."""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/noto"

PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (19, 41, 75)
NAVY_LIGHT = (31, 58, 102)
GOLD = (201, 162, 39)
RED = (178, 34, 24)
TEAL = (14, 124, 123)
BLUE = (30, 90, 168)
ORANGE = (196, 90, 18)
GREEN = (34, 120, 60)
PURPLE = (106, 62, 158)
GREY = (96, 96, 96)
CARD = (255, 255, 255)
LINE = (214, 205, 188)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_BLACK = "NotoSerif-Black.ttf"
SERIF_BOLD = "NotoSerif-Bold.ttf"
SANS_BOLD = "NotoSans-Bold.ttf"
SANS = "NotoSans-Regular.ttf"
SANS_SEMI = "NotoSans-SemiBold.ttf"


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def letterspaced(draw, text, fnt, cx, y, fill, tracking=6):
    """Draw text centred on cx with extra tracking between letters."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, wch in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += wch + tracking


# ---------------------------------------------------------------- icons
def icon_sun(d, cx, cy, r, colour):
    for i in range(12):
        a = math.radians(i * 30)
        x1 = cx + math.cos(a) * (r + 6)
        y1 = cy + math.sin(a) * (r + 6)
        x2 = cx + math.cos(a) * (r + 20)
        y2 = cy + math.sin(a) * (r + 20)
        d.line([x1, y1, x2, y2], fill=colour, width=6)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    for k, yy in enumerate((cy + r + 26, cy + r + 38)):
        d.arc([cx - r - 6, yy - 8, cx + r + 6, yy + 8], 0, 180, fill=colour, width=5)


def icon_chip(d, cx, cy, s, colour):
    d.rounded_rectangle([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2],
                        radius=8, outline=colour, width=6)
    d.rounded_rectangle([cx - s // 4, cy - s // 4, cx + s // 4, cy + s // 4],
                        radius=4, fill=colour)
    for i in (-1, 0, 1):
        off = i * s // 3
        d.line([cx + off, cy - s // 2 - 10, cx + off, cy - s // 2], fill=colour, width=4)
        d.line([cx + off, cy + s // 2, cx + off, cy + s // 2 + 10], fill=colour, width=4)
        d.line([cx - s // 2 - 10, cy + off, cx - s // 2, cy + off], fill=colour, width=4)
        d.line([cx + s // 2, cy + off, cx + s // 2 + 10, cy + off], fill=colour, width=4)


def icon_burst(d, cx, cy, r, colour):
    pts = []
    for i in range(16):
        ang = math.radians(i * 22.5)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    d.polygon(pts, fill=colour)


def icon_leaf(d, cx, cy, s, colour):
    # Stylised maple leaf from a symmetric polygon.
    pts = [(0, -1.0), (0.22, -0.55), (0.55, -0.72), (0.42, -0.28),
           (0.85, -0.30), (0.5, 0.05), (0.62, 0.45), (0.25, 0.32),
           (0.28, 0.85), (0, 0.55), (-0.28, 0.85), (-0.25, 0.32),
           (-0.62, 0.45), (-0.5, 0.05), (-0.85, -0.30), (-0.42, -0.28),
           (-0.55, -0.72), (-0.22, -0.55)]
    d.polygon([(cx + px * s, cy + py * s) for px, py in pts], fill=colour)
    d.line([cx, cy + s * 0.55, cx, cy + s * 1.05], fill=colour, width=5)


def icon_parliament(d, cx, cy, s, colour):
    d.polygon([(cx - s, cy - s * 0.35), (cx + s, cy - s * 0.35),
               (cx, cy - s)], fill=colour)
    for i in (-1, 0, 1):
        x = cx + i * s * 0.55
        d.rectangle([x - 5, cy - s * 0.3, x + 5, cy + s * 0.75], fill=colour)
    d.rectangle([cx - s, cy + s * 0.75, cx + s, cy + s * 0.95], fill=colour)


def icon_globe(d, cx, cy, r, colour):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=colour, width=5)
    d.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r], outline=colour, width=3)
    d.line([cx - r, cy, cx + r, cy], fill=colour, width=3)
    d.arc([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], 0, 360, fill=colour, width=3)
    d.ellipse([cx - r * 0.55, cy - r * 0.55, cx + r * 0.1, cy + r * 0.1], fill=colour)
    d.ellipse([cx - r * 0.05, cy + r * 0.25, cx + r * 0.6, cy + r * 0.7], fill=colour)


def icon_bitcoin(d, cx, cy, r, colour):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    fnt = font(SANS_BOLD, int(r * 1.25))
    d.text((cx, cy - r * 0.02), "B", font=fnt, fill=(255, 255, 255), anchor="mm")
    d.line([cx - r * 0.22, cy - r * 0.5, cx - r * 0.22, cy + r * 0.5],
           fill=(255, 255, 255), width=3)
    d.line([cx + r * 0.22, cy - r * 0.5, cx + r * 0.22, cy + r * 0.5],
           fill=(255, 255, 255), width=3)


def icon_pawn(d, cx, cy, s, colour):
    d.ellipse([cx - s * 0.32, cy - s * 0.95, cx + s * 0.32, cy - s * 0.35], fill=colour)
    d.polygon([(cx - s * 0.18, cy - s * 0.4), (cx + s * 0.18, cy - s * 0.4),
               (cx + s * 0.55, cy + s * 0.7), (cx - s * 0.55, cy + s * 0.7)],
              fill=colour)
    d.rectangle([cx - s * 0.62, cy + s * 0.7, cx + s * 0.62, cy + s * 0.92], fill=colour)


ICONS = {
    "sun": icon_sun,
    "chip": icon_chip,
    "burst": icon_burst,
    "leaf": icon_leaf,
    "parliament": icon_parliament,
    "globe": icon_globe,
    "bitcoin": icon_bitcoin,
    "pawn": icon_pawn,
}


# ---------------------------------------------------------------- stories
LEAD = {
    "tag": "CLIMATE  ·  LEAD STORY",
    "headline": "Strongest El Niño on record, UN warns",
    "body": ("The WMO says the 2026–27 El Niño is the strongest since 1950 and "
             "will peak in December–January. November was the first month ever "
             "more than 2°C above pre-industrial levels."),
    "icon": "sun",
    "colour": RED,
}

STORIES = [
    {
        "tag": "TECH · USA", "colour": BLUE, "icon": "chip",
        "headline": "Nvidia chief grilled over chips reaching China",
        "body": ("Nvidia CEO Jensen Huang told the US Senate he believes AI "
                 "chips are being smuggled into China."),
    },
    {
        "tag": "WAR · UKRAINE", "colour": RED, "icon": "burst",
        "headline": "Russian strike hits Kyiv shopping mall",
        "body": ("Four killed as a missile hit the Oasis mall in Kyiv, on the "
                 "third straight day of daytime strikes."),
    },
    {
        "tag": "CANADA", "colour": RED, "icon": "leaf",
        "headline": "Carney drops Canada's 2030 climate target",
        "body": ("PM Mark Carney admitted Canada will miss its 2030 goal as "
                 "Bill C-39 passed the House 169–153."),
    },
    {
        "tag": "INDIA", "colour": ORANGE, "icon": "parliament",
        "headline": "India passes women's reservation bills",
        "body": ("Parliament cleared the Constitution (132nd) Amendment; the "
                 "Rajya Sabha backed it 177–65."),
    },
    {
        "tag": "AFRICA", "colour": TEAL, "icon": "globe",
        "headline": "UAE quits Sudan peace group; UN seeks $2.8bn",
        "body": ("The UAE left the Sudan Quad; the UN appealed for $2.8bn to "
                 "fight hunger in the Horn of Africa."),
    },
    {
        "tag": "MARKETS", "colour": GREEN, "icon": "bitcoin",
        "headline": "Bitcoin plunges 14% on encryption warning",
        "body": ("Bitcoin fell to about $51,000, its lowest in two years, after "
                 "warnings that AI threatens encryption."),
    },
    {
        "tag": "SPORT", "colour": PURPLE, "icon": "pawn",
        "headline": "Gukesh draws game seven in Geneva",
        "body": ("D Gukesh drew with Javokhir Sindarov in game seven of the "
                 "World Chess Championship."),
    },
]

NUMBERS = [
    ("-14%", "BITCOIN IN A DAY"),
    ("+2.05°C", "NOVEMBER ABOVE PRE-INDUSTRIAL"),
    ("+3.7°C", "PACIFIC SEAS ABOVE NORMAL"),
    ("169-153", "BILL C-39 PASSES THE HOUSE"),
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 148], fill=NAVY)
    d.rectangle([0, 148, W, 152], fill=GOLD)
    d.text((W // 2, 18), "THE WORLD TODAY", font=font(SERIF_BLACK, 62),
           fill=(255, 255, 255), anchor="ma")
    letterspaced(d, "FRIDAY  ·  4 DECEMBER 2026", font(SANS_BOLD, 26),
                 W // 2, 100, GOLD, tracking=8)

    # ---- lead story ----------------------------------------------------
    lx, ly, lw, lh = 34, 168, W - 68, 210
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=10, fill=CARD,
                        outline=LINE, width=2)
    d.rectangle([lx, ly + 10, lx + 8, ly + lh - 10], fill=RED)
    tx = lx + 28
    d.text((tx, ly + 16), LEAD["tag"], font=font(SANS_BOLD, 20), fill=RED)
    head_lines = wrap(d, LEAD["headline"], font(SERIF_BOLD, 34), lw - 220)
    y = ly + 48
    y = draw_lines(d, head_lines, tx, y, font(SERIF_BOLD, 34), INK, 42)
    body_lines = wrap(d, LEAD["body"], font(SANS, 21), lw - 220)
    draw_lines(d, body_lines, tx, y + 8, font(SANS, 21), (58, 58, 58), 27)
    ICONS[LEAD["icon"]](d, lx + lw - 108, ly + 88, 50, RED)

    # ---- story grid ----------------------------------------------------
    gx, gy = 34, 390
    cw, ch, gap = 462, 140, 12
    grid = STORIES[:6]
    for i, s in enumerate(grid):
        col, row = i % 2, i // 2
        x = gx + col * (cw + gap)
        y = gy + row * (ch + gap)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=10, fill=CARD,
                            outline=LINE, width=2)
        # tag chip
        tag_fnt = font(SANS_BOLD, 16)
        tw = text_w(d, s["tag"], tag_fnt) + 18
        d.rounded_rectangle([x + 16, y + 14, x + 16 + tw, y + 40], radius=12,
                            fill=s["colour"])
        d.text((x + 25, y + 18), s["tag"], font=tag_fnt, fill=(255, 255, 255))
        # icon top-right
        ICONS[s["icon"]](d, x + cw - 34, y + 34, 20, s["colour"])
        # headline + body
        hl = wrap(d, s["headline"], font(SANS_BOLD, 22), cw - 32)
        yy = draw_lines(d, hl[:2], x + 16, y + 48, font(SANS_BOLD, 22), INK, 25)
        bl = wrap(d, s["body"], font(SANS, 16), cw - 32)
        draw_lines(d, bl[:2], x + 16, yy + 2, font(SANS, 16), (58, 58, 58), 20)

    # ---- seventh story: full-width strip --------------------------------
    # Grid rows end at 390 + 3*140 + 2*12 = 834; strip sits below them.
    sx, sy, sw, sh = 34, 846, W - 68, 62
    s = STORIES[6]
    d.rounded_rectangle([sx, sy, sx + sw, sy + 62], radius=10, fill=CARD,
                        outline=LINE, width=2)
    tag_fnt = font(SANS_BOLD, 16)
    tw = text_w(d, s["tag"], tag_fnt) + 18
    d.rounded_rectangle([sx + 16, sy + 17, sx + 16 + tw, sy + 45], radius=12,
                        fill=s["colour"])
    d.text((sx + 25, sy + 21), s["tag"], font=tag_fnt, fill=(255, 255, 255))
    d.text((sx + 16 + tw + 16, sy + 13), s["headline"],
           font=font(SANS_BOLD, 24), fill=INK)
    sport_body = wrap(d, s["body"], font(SANS, 16), sw - tw - 110)
    draw_lines(d, sport_body[:1], sx + 16 + tw + 16, sy + 40,
               font(SANS, 16), (58, 58, 58), 20)
    ICONS[s["icon"]](d, sx + sw - 32, sy + 31, 18, s["colour"])

    # ---- numbers strip --------------------------------------------------
    nx, ny, nw, nh = 34, 920, W - 68, 66
    d.rounded_rectangle([nx, ny, nx + nw, ny + nh], radius=10, fill=NAVY)
    col_w = nw / 4
    for i, (num, label) in enumerate(NUMBERS):
        cx = nx + col_w * i + col_w / 2
        d.text((cx, ny + 8), num, font=font(SANS_BOLD, 26),
               fill=GOLD, anchor="ma")
        d.text((cx, ny + 40), label, font=font(SANS_BOLD, 12),
               fill=(255, 255, 255), anchor="ma")
        if i:
            d.line([nx + col_w * i, ny + 10, nx + col_w * i, ny + nh - 10],
                   fill=NAVY_LIGHT, width=2)

    # ---- footer ----------------------------------------------------------
    d.text((W // 2, 996), "Sources: Reuters · AP · WMO · BBC · CNN — all stories reported 4 December 2026",
           font=font(SANS, 15), fill=GREY, anchor="ma")

    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = build()
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
