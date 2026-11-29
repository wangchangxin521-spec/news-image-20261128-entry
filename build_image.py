#!/usr/bin/env python3
"""Build entry.png: a front-page summary of the world news of
Saturday 28 November 2026.

Reproducible: given the five panel images in panels/, this script
always writes the same bytes to entry.png (fixed layout, fixed
fonts, PNG saved with a fixed compression level and no metadata).
Run:  python3 build_image.py
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PANELS_DIR = os.path.join(HERE, "panels")
OUT_PATH = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (20, 20, 20)
RULE = (20, 20, 20)
KICKER_RED = (178, 34, 34)
MUTED = (70, 70, 70)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap measured in pixels; returns list of lines."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, color, max_width, line_spacing=4):
    lines = wrap(draw, text, fnt, max_width)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=color)
        y += fnt.size + line_spacing
    return y


def crop_to(img, tw, th):
    """Centre-crop an image to the target aspect, then resize."""
    sw, sh = img.size
    target = tw / th
    src = sw / sh
    if src > target:  # too wide: trim sides
        nw = int(sh * target)
        x0 = (sw - nw) // 2
        img = img.crop((x0, 0, x0 + nw, sh))
    else:  # too tall: trim top/bottom
        nh = int(sw / target)
        y0 = (sh - nh) // 2
        img = img.crop((0, y0, sw, y0 + nh))
    return img.resize((tw, th), Image.LANCZOS)


# The five stories of Saturday 28 November 2026, in display order.
STORIES = [
    {
        "panel": "panel1.webp",
        "kicker": "UKRAINE",
        "headline": "Nine killed as drones rain down on Ukraine",
        "caption": (
            "Russian strikes killed at least nine civilians on "
            "Saturday, seven of them in Nizhyn. Russia said it "
            "shot down 1,246 Ukrainian drones overnight, near "
            "a record."
        ),
    },
    {
        "panel": "panel2.webp",
        "kicker": "TAIWAN",
        "headline": "Taiwan votes, and the ruling party gains",
        "caption": (
            "The KMT held Taipei as Chiang Wan-an won re-election, "
            "but the DPP doubled its tally, winning 10 of 22 "
            "mayoral and county races."
        ),
    },
    {
        "panel": "panel3.webp",
        "kicker": "YEMEN",
        "headline": "Airstrikes wound 15 in Sanaa",
        "caption": (
            "Strikes hit a residential district in Yemen's capital "
            "early on Saturday and set a power plant ablaze in "
            "the Red Sea port of Mokha."
        ),
    },
    {
        "panel": "panel4.webp",
        "kicker": "SPAIN",
        "headline": "Migrant boat death toll rises to 14",
        "caption": (
            "The toll from a boat rescued off El Hierro was "
            "confirmed on Saturday, a day before Spain's general "
            "election, dominated by immigration."
        ),
    },
    {
        "panel": "panel5.webp",
        "kicker": "UNITED STATES",
        "headline": "Parade gets its do-over",
        "caption": (
            "Macy's 100th Thanksgiving parade stepped off on "
            "Saturday morning, two days late, with 100 balloons "
            "and 1,000 clowns."
        ),
    },
]


def build():
    page = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(page)

    # ---- Masthead ----
    draw.line([(24, 16), (1000, 16)], fill=RULE, width=3)
    title_font = font(SERIF_BOLD, 54)
    title = "THE WORLD TODAY"
    tw = draw.textlength(title, font=title_font)
    draw.text(((W - tw) / 2, 24), title, font=title_font, fill=INK)
    date_font = font(SANS_BOLD, 27)
    date = "Saturday 28 November 2026"
    dw = draw.textlength(date, font=date_font)
    draw.text(((W - dw) / 2, 88), date, font=date_font, fill=KICKER_RED)
    draw.line([(24, 126), (1000, 126)], fill=RULE, width=2)

    # ---- Lead story (Ukraine): image left, text right ----
    lead = STORIES[0]
    img = Image.open(os.path.join(PANELS_DIR, lead["panel"])).convert("RGB")
    page.paste(crop_to(img, 596, 296), (24, 142))
    tx = 644
    twidth = 1000 - tx
    y = 142
    kicker_font = font(SANS_BOLD, 17)
    draw.text((tx, y), lead["kicker"], font=kicker_font, fill=KICKER_RED)
    y += 26
    y = draw_wrapped(draw, tx, y, lead["headline"],
                     font(SANS_BOLD, 29), INK, twidth, line_spacing=5)
    y += 8
    draw_wrapped(draw, tx, y, lead["caption"],
                 font(SANS, 17), MUTED, twidth, line_spacing=5)

    # ---- Two rows of two stories each ----
    row_tops = [460, 730]
    col_xs = [24, 522]
    col_w = 478
    for idx, story in enumerate(STORIES[1:]):
        row = idx // 2
        col = idx % 2
        x = col_xs[col]
        y = row_tops[row]
        img = Image.open(os.path.join(PANELS_DIR, story["panel"])).convert("RGB")
        page.paste(crop_to(img, col_w, 140), (x, y))
        y += 140 + 8
        kicker_font = font(SANS_BOLD, 14)
        draw.text((x, y), story["kicker"], font=kicker_font, fill=KICKER_RED)
        y += 20
        y = draw_wrapped(draw, x, y, story["headline"],
                         font(SANS_BOLD, 20), INK, col_w, line_spacing=3)
        y += 4
        draw_wrapped(draw, x, y, story["caption"],
                     font(SANS, 14), MUTED, col_w, line_spacing=3)

    # ---- Footer ----
    draw.line([(24, 1002), (1000, 1002)], fill=RULE, width=1)
    foot_font = font(SANS, 12)
    foot = "Sources: Associated Press  |  Reuters  |  AFP  —  28 November 2026"
    fw = draw.textlength(foot, font=foot_font)
    draw.text(((W - fw) / 2, 1008), foot, font=foot_font, fill=MUTED)

    page.save(OUT_PATH, format="PNG", optimize=True, compress_level=9)
    print("wrote", OUT_PATH)


if __name__ == "__main__":
    build()
