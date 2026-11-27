#!/usr/bin/env python3
"""Draw the 26 November 2026 world-news summary image.

A dotted world map on a deep-navy field. Six numbered gold markers are
pinned where the day's stories happened, and leader lines join each
marker to its story card. Everything is drawn from data in this file:
no external assets, no network, and the output is deterministic.
"""

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")

NAVY_TOP = (5, 10, 28)
NAVY_BOTTOM = (11, 23, 54)
CARD_FILL = (13, 26, 56)
CARD_EDGE = (42, 63, 110)
MAP_FILL = (8, 17, 40)
MAP_EDGE = (32, 52, 98)
GOLD = (233, 184, 77)
GOLD_DARK = (12, 20, 44)
PAPER = (240, 244, 252)
MIST = (169, 186, 218)
FAINT = (103, 122, 158)
LAND_DOT = (126, 167, 222)
SEA_DOT = (23, 41, 80)


def bold(size):
    return ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), size)


def regular(size):
    return ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), size)


def wrap(draw, text, font, width):
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def centered(draw, cx, y, text, font, fill):
    draw.text((cx - draw.textlength(text, font=font) / 2, y), text, font=font, fill=fill)


CHIP_FILL = (20, 36, 72)


def _pen(cx, cy, s):
    def p(x, y):
        return (cx + (x - 12) * s, cy + (y - 12) * s)

    return p


def icon_tag(d, cx, cy, s):
    p = _pen(cx, cy, s)
    d.polygon([p(4, 4), p(13, 4), p(20, 11), p(11, 20), p(4, 13)], fill=GOLD)
    hx, hy = p(8.5, 8.5)
    r = 1.9 * s
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=CHIP_FILL)


def icon_flame(d, cx, cy, s):
    p = _pen(cx, cy, s)
    outline = [
        (12, 1.5), (14.8, 5.5), (17.5, 8.5), (19, 12.5), (17.8, 17.5),
        (14.5, 21), (10.5, 22), (6.8, 20.5), (4.8, 16.5), (5.2, 12),
        (7, 8), (9.3, 5.8), (10.6, 9), (11.6, 11.5), (12.6, 9.5), (12.2, 5.5),
    ]
    d.polygon([p(x, y) for x, y in outline], fill=GOLD)
    inner = [(12, 13), (14, 16.5), (13.4, 19.5), (12, 20.5), (10.6, 19.5), (10, 16.5)]
    d.polygon([p(x, y) for x, y in inner], fill=CHIP_FILL)


def icon_factory(d, cx, cy, s):
    p = _pen(cx, cy, s)
    d.rectangle([p(5, 9), p(8, 20.5)], fill=GOLD)
    d.rectangle([p(10, 5.5), p(13, 20.5)], fill=GOLD)
    d.polygon(
        [p(13, 20.5), p(13, 12.5), p(16.5, 15), p(16.5, 12.5), p(20, 15), p(20, 20.5)],
        fill=GOLD,
    )
    sx, sy = p(11.5, 3.2)
    r = 1.1 * s
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=GOLD)


def icon_jet(d, cx, cy, s):
    p = _pen(cx, cy, s)
    d.ellipse([p(10.6, 2), p(13.4, 8)], fill=GOLD)
    d.rectangle([p(10.6, 5), p(13.4, 17.5)], fill=GOLD)
    d.polygon([p(13.2, 10.5), p(19.5, 16.5), p(13.2, 15.5)], fill=GOLD)
    d.polygon([p(10.8, 10.5), p(4.5, 16.5), p(10.8, 15.5)], fill=GOLD)
    d.polygon([p(13.2, 16), p(16.2, 19.8), p(13.2, 18.6)], fill=GOLD)
    d.polygon([p(10.8, 16), p(7.8, 19.8), p(10.8, 18.6)], fill=GOLD)


def icon_rocket(d, cx, cy, s):
    p = _pen(cx, cy, s)
    d.ellipse([p(9, 2), p(15, 10)], fill=GOLD)
    d.rectangle([p(9, 6), p(15, 17.8)], fill=GOLD)
    d.polygon([p(9, 12.5), p(4.8, 18.5), p(9, 17.5)], fill=GOLD)
    d.polygon([p(15, 12.5), p(19.2, 18.5), p(15, 17.5)], fill=GOLD)
    d.polygon([p(10.2, 18), p(12, 22.2), p(13.8, 18)], fill=GOLD)
    wx, wy = p(12, 9)
    r = 1.8 * s
    d.ellipse([wx - r, wy - r, wx + r, wy + r], fill=CHIP_FILL)


def icon_radiation(d, cx, cy, s):
    r_out = 10 * s
    for start in (240, 0, 120):
        d.pieslice([cx - r_out, cy - r_out, cx + r_out, cy + r_out], start, start + 60, fill=GOLD)
    r_mid = 3.6 * s
    d.ellipse([cx - r_mid, cy - r_mid, cx + r_mid, cy + r_mid], fill=CHIP_FILL)
    r_in = 1.9 * s
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill=GOLD)


ICONS = {
    1: icon_tag,
    2: icon_flame,
    3: icon_factory,
    4: icon_jet,
    5: icon_rocket,
    6: icon_radiation,
}


# Land as column spans on a 96 x 40 dot grid (lon -180..180, lat 83..-59).
LAND = {
    0: [(20, 25), (36, 40), (62, 70), (82, 88)],
    1: [(10, 14), (18, 26), (34, 42), (50, 50), (58, 66), (74, 90)],
    2: [(2, 8), (12, 30), (35, 43), (56, 72), (78, 92)],
    3: [(2, 10), (12, 32), (36, 42), (50, 54), (56, 93)],
    4: [(3, 11), (13, 33), (38, 41), (49, 55), (57, 93)],
    5: [(4, 10), (14, 34), (44, 44), (49, 52), (57, 92)],
    6: [(5, 10), (15, 35), (46, 47), (50, 54), (56, 90)],
    7: [(16, 36), (46, 47), (49, 88)],
    8: [(17, 35), (47, 56), (57, 86)],
    9: [(18, 26), (29, 34), (47, 57), (58, 84), (87, 88)],
    10: [(17, 33), (46, 56), (58, 84), (86, 88)],
    11: [(16, 32), (46, 54), (56, 62), (63, 85), (87, 87)],
    12: [(15, 31), (46, 51), (54, 58), (60, 85), (86, 87)],
    13: [(15, 30), (46, 58), (59, 66), (68, 74), (76, 84)],
    14: [(14, 29), (46, 60), (59, 64), (68, 73), (77, 83)],
    15: [(14, 27), (45, 61), (59, 63), (68, 72), (75, 79)],
    16: [(15, 25), (45, 61), (60, 62), (68, 71), (75, 78), (82, 82)],
    17: [(16, 22), (45, 60), (69, 70), (75, 77), (81, 83)],
    18: [(17, 21), (45, 59), (70, 70), (75, 76), (82, 82)],
    19: [(27, 31), (46, 58), (72, 74), (75, 75)],
    20: [(27, 33), (46, 57), (71, 73), (75, 77), (79, 80)],
    21: [(27, 35), (47, 56), (72, 74), (77, 79), (81, 84), (86, 88)],
    22: [(28, 36), (47, 55), (74, 76), (78, 80), (81, 82), (86, 89)],
    23: [(28, 37), (48, 55)],
    24: [(29, 37), (48, 56)],
    25: [(29, 38), (48, 56)],
    26: [(30, 38), (49, 56)],
    27: [(30, 38), (49, 56), (57, 57), (79, 89)],
    28: [(30, 37), (49, 55), (57, 58), (78, 90)],
    29: [(30, 37), (49, 55), (57, 57), (78, 90)],
    30: [(30, 36), (49, 54), (57, 57), (79, 89)],
    31: [(30, 36), (50, 54), (57, 57), (80, 88)],
    32: [(30, 35), (50, 53), (81, 87), (92, 93)],
    33: [(30, 34), (50, 52), (82, 86), (92, 93)],
    34: [(30, 33)],
    35: [(30, 32)],
    36: [(30, 31)],
    37: [(30, 31)],
    38: [(30, 30)],
    39: [(30, 30)],
}

STORIES = [
    {
        "num": 1, "slot": "top",
        "city": "WASHINGTON, USA",
        "head": "US proposes new tariffs on 14 partners",
        "sub": "Targets China, the EU, Japan and India",
        "lon": -77.0, "lat": 38.9,
    },
    {
        "num": 2, "slot": "bottom",
        "city": "CAIRO, EGYPT",
        "head": "Tanker fire on ring road kills 31",
        "sub": "A fuel tanker overturned and burned in Warraq; 27 vehicles were destroyed and the driver has been detained",
        "lon": 31.2, "lat": 30.0,
    },
    {
        "num": 3, "slot": "bottom",
        "city": "RAS TANURA, SAUDI ARABIA",
        "head": "Houthis claim refinery attack",
        "sub": "Black smoke seen in satellite images; the coalition says four drones were intercepted",
        "lon": 50.2, "lat": 26.6,
    },
    {
        "num": 4, "slot": "top",
        "city": "SAVASLEYKA, RUSSIA",
        "head": "Ukraine says five jets hit at air base",
        "sub": "Kyiv claims three MiG-31s and two Su-34s damaged; Moscow has not confirmed",
        "lon": 42.3, "lat": 55.5,
    },
    {
        "num": 5, "slot": "top",
        "city": "TIANGONG · CHINA",
        "head": "First foreign astronaut aboard Tiangong",
        "sub": "Pakistan's Muhammad Zeeshan Ali, 40, docked on Shenzhou-24",
        "lon": 100.3, "lat": 41.0,
    },
    {
        "num": 6, "slot": "top",
        "city": "PYONGYANG, N. KOREA",
        "head": "Kim orders wider tactical-nuke deployment",
        "sub": "KCNA: nuclear capability is 'now a reality'",
        "lon": 125.8, "lat": 39.0,
    },
]

TICKER = (
    "Kuwait strike kills two Italians · US storms: 800,000+ lose power · "
    "Spain's de Cos to lead the ECB · HIV jab reaches Africa"
)

MAP_BOX = (24, 312, 1000, 688)
PLOT = (40, 330, 984, 670)
TOP_Y, TOP_H = 126, 168
BOT_Y, BOT_H = 706, 168


def pin_xy(lon, lat):
    x0, y0, x1, y1 = PLOT
    return (
        x0 + (lon + 180.0) / 360.0 * (x1 - x0),
        y0 + (83.0 - lat) / 142.0 * (y1 - y0),
    )


def background():
    strip = Image.new("RGB", (1, SIZE))
    px = strip.load()
    for y in range(SIZE):
        t = y / (SIZE - 1)
        px[0, y] = tuple(
            round(NAVY_TOP[i] + (NAVY_BOTTOM[i] - NAVY_TOP[i]) * t) for i in range(3)
        )
    img = strip.resize((SIZE, SIZE))
    draw = ImageDraw.Draw(img)
    rng = random.Random(20261126)
    for _ in range(170):
        x, y = rng.uniform(0, SIZE), rng.uniform(0, SIZE)
        r = rng.choice([1, 1, 1, 2])
        shade = rng.randint(46, 118)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(shade, shade + 8, shade + 26))
    return img


def draw_map(draw):
    draw.rounded_rectangle(MAP_BOX, radius=10, fill=MAP_FILL, outline=MAP_EDGE, width=2)
    x0, y0, x1, y1 = PLOT
    cell_w = (x1 - x0) / 96
    cell_h = (y1 - y0) / 40
    for row in range(40):
        spans = LAND.get(row, [])
        for col in range(96):
            cx = x0 + (col + 0.5) * cell_w
            cy = y0 + (row + 0.5) * cell_h
            if any(a <= col <= b for a, b in spans):
                r = 2.6
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LAND_DOT)
            else:
                r = 1.1
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SEA_DOT)


def card_geometry(story, top_xs, bot_xs):
    if story["slot"] == "top":
        idx = [s for s in STORIES if s["slot"] == "top"].index(story)
        return top_xs[idx], TOP_Y, 235, TOP_H
    idx = [s for s in STORIES if s["slot"] == "bottom"].index(story)
    return bot_xs[idx], BOT_Y, 482, BOT_H


def draw_card(draw, story, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=CARD_FILL, outline=CARD_EDGE, width=2)
    badge_cx, badge_cy, br = x + 24, y + 24, 12
    draw.ellipse([badge_cx - br, badge_cy - br, badge_cx + br, badge_cy + br], fill=GOLD)
    num = str(story["num"])
    nf = bold(15)
    draw.text(
        (badge_cx - draw.textlength(num, font=nf) / 2, badge_cy - 10),
        num, font=nf, fill=GOLD_DARK,
    )
    city_size = 14
    while city_size > 10 and draw.textlength(story["city"], font=bold(city_size)) > w - 104:
        city_size -= 1
    draw.text((x + 44, y + 13), story["city"], font=bold(city_size), fill=GOLD)
    chip_cx, chip_cy, chip_r = x + w - 27, y + 24, 17
    draw.ellipse(
        [chip_cx - chip_r, chip_cy - chip_r, chip_cx + chip_r, chip_cy + chip_r],
        fill=CHIP_FILL, outline=GOLD, width=2,
    )
    ICONS[story["num"]](draw, chip_cx, chip_cy, 1.3)
    wide = w > 300
    head_font = bold(20 if wide else 19)
    head_lines = wrap(draw, story["head"], head_font, w - 28)
    ly = y + 42
    for line in head_lines[:3]:
        draw.text((x + 14, ly), line, font=head_font, fill=PAPER)
        ly += 25 if wide else 24
    sub_font = regular(15 if wide else 14)
    ly += 4
    for line in wrap(draw, story["sub"], sub_font, w - 28)[:3]:
        draw.text((x + 14, ly), line, font=sub_font, fill=MIST)
        ly += 20 if wide else 19


def render():
    img = background()
    draw = ImageDraw.Draw(img)

    centered(draw, SIZE / 2, 24, "THURSDAY · 26 NOVEMBER 2026", bold(19), GOLD)
    centered(draw, SIZE / 2, 52, "WORLD NEWS IN ONE IMAGE", bold(43), PAPER)
    draw.line([24, 117, 1000, 117], fill=CARD_EDGE, width=1)
    draw.line([412, 116, 612, 116], fill=GOLD, width=3)

    draw_map(draw)

    top_order = [s for s in STORIES if s["slot"] == "top"]
    top_order.sort(key=lambda s: pin_xy(s["lon"], s["lat"])[0])
    top_xs = [24 + i * (235 + 12) for i in range(4)]
    bot_xs = [24, 518]
    slot_x = {}
    for i, s in enumerate(top_order):
        slot_x[s["num"]] = top_xs[i]
    for i, s in enumerate([s for s in STORIES if s["slot"] == "bottom"]):
        slot_x[s["num"]] = bot_xs[i]

    for story in STORIES:
        w = 235 if story["slot"] == "top" else 482
        cx = slot_x[story["num"]] + w / 2
        anchor_y = TOP_Y + TOP_H if story["slot"] == "top" else BOT_Y
        px, py = pin_xy(story["lon"], story["lat"])
        draw.line([cx, anchor_y, px, py], fill=GOLD, width=2)

    for story in STORIES:
        w = 235 if story["slot"] == "top" else 482
        x = slot_x[story["num"]]
        y = TOP_Y if story["slot"] == "top" else BOT_Y
        h = TOP_H if story["slot"] == "top" else BOT_H
        draw_card(draw, story, x, y, w, h)

    for story in STORIES:
        px, py = pin_xy(story["lon"], story["lat"])
        r = 14
        draw.ellipse([px - r, py - r, px + r, py + r], fill=GOLD, outline=PAPER, width=2)
        num = str(story["num"])
        nf = bold(16)
        draw.text((px - draw.textlength(num, font=nf) / 2, py - 11), num, font=nf, fill=GOLD_DARK)

    draw.text((24, 894), "ALSO TODAY", font=bold(18), fill=GOLD)
    size = 17
    while size > 10 and draw.textlength(TICKER, font=regular(size)) > SIZE - 176 - 24:
        size -= 1
    draw.text((176, 895), TICKER, font=regular(size), fill=MIST)

    centered(draw, SIZE / 2, 950, "Sources: Reuters · AP · BBC · Al Jazeera · CNN", regular(15), FAINT)
    return img


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "image.png"
    render().save(out, format="PNG")
    print(f"wrote {out} ({out.stat().st_size} bytes)")
