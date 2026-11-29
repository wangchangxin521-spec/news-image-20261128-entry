#!/usr/bin/env python3
"""Compose the 28 November 2026 front page: THE WORLD TODAY.

Reads five panel photos from ./panels, lays them out as a newspaper
front page (masthead, dateline, one lead story, four stories in a
two-by-two grid, source footer) and writes entry.png (1024x1024).
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PANEL_DIR = HERE / "panels"
OUT_PATH = HERE / "entry.png"

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 36
CONTENT_W = PAGE_W - 2 * MARGIN
GUTTER = 24

INK = (18, 18, 18)
RED = (178, 24, 24)
GREY = (90, 90, 90)
RULE = (150, 150, 150)
PAPER = (252, 250, 244)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

MASTHEAD = "THE WORLD TODAY"
DATELINE = "Saturday 28 November 2026"
FOOTER = "Sources: Associated Press | Reuters | AFP \u2014 28 November 2026"

# (kicker, headline, caption, panel file)
STORIES = [
    (
        "UKRAINE",
        "Nine killed as drones rain down on Ukraine",
        "Russian strikes killed at least nine civilians on Saturday, "
        "seven of them in Nizhyn. Russia said it shot down 1,246 "
        "Ukrainian drones overnight, near a record.",
        "panel1.webp",
    ),
    (
        "TAIWAN",
        "Taiwan votes, and the ruling party gains",
        "The KMT held Taipei as Chiang Wan-an won re-election, but the "
        "DPP doubled its tally, winning 10 of 22 mayoral and county races.",
        "panel2.webp",
    ),
    (
        "YEMEN",
        "Airstrikes wound 15 in Sanaa",
        "Strikes hit a residential district in Yemen's capital early on "
        "Saturday and set a power plant ablaze in the Red Sea port of Mokha.",
        "panel3.webp",
    ),
    (
        "SPAIN",
        "Migrant boat death toll rises to 14",
        "The toll from a boat rescued off El Hierro was confirmed on "
        "Saturday, a day before Spain's general election, dominated by "
        "immigration.",
        "panel4.webp",
    ),
    (
        "UNITED STATES",
        "Parade gets its do-over",
        "Macy's 100th Thanksgiving parade stepped off on Saturday "
        "morning, two days late, with 100 balloons and 1,000 clowns.",
        "panel5.webp",
    ),
]


def load_font(path, size):
    return ImageFont.truetype(path, size)


def crop_to(photo, width, height):
    """Centre-crop a photo to the target aspect, then resize to it."""
    src_w, src_h = photo.size
    target_ratio = width / height
    src_ratio = src_w / src_h
    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        box = (left, 0, left + new_w, src_h)
    else:
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        box = (0, top, src_w, top + new_h)
    return photo.crop(box).resize((width, height), Image.LANCZOS)


def wrap_text(draw, text, face, max_width):
    """Greedy word wrap using the real rendered widths."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=face) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def place_photo(page, panel_name, x, y, width, height):
    photo = Image.open(PANEL_DIR / panel_name).convert("RGB")
    page.paste(crop_to(photo, width, height), (x, y))


def draw_story(draw, x, y, width, story, img_h,
               kicker_face, head_face, body_face):
    """Draw one story's text under its photo; return y below caption."""
    kicker, headline, caption, _panel = story
    y += img_h + 10
    draw.text((x, y), kicker, font=kicker_face, fill=RED)
    y += kicker_face.size + 6
    for line in wrap_text(draw, headline, head_face, width):
        draw.text((x, y), line, font=head_face, fill=INK)
        y += head_face.size + 4
    y += 2
    for line in wrap_text(draw, caption, body_face, width):
        draw.text((x, y), line, font=body_face, fill=INK)
        y += body_face.size + 5
    return y


def build_page():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)

    masthead_face = load_font(SERIF_BOLD, 60)
    date_face = load_font(SANS_BOLD, 21)
    lead_kicker_face = load_font(SANS_BOLD, 19)
    lead_head_face = load_font(SERIF_BOLD, 30)
    lead_body_face = load_font(SANS, 17)
    grid_kicker_face = load_font(SANS_BOLD, 16)
    grid_head_face = load_font(SERIF_BOLD, 19)
    grid_body_face = load_font(SANS, 14)
    footer_face = load_font(SANS, 14)

    # ---- Masthead ----
    title_w = draw.textlength(MASTHEAD, font=masthead_face)
    draw.text(((PAGE_W - title_w) / 2, 24), MASTHEAD,
              font=masthead_face, fill=INK)

    # ---- Dateline, centred, in red ----
    date_w = draw.textlength(DATELINE, font=date_face)
    draw.text(((PAGE_W - date_w) / 2, 100), DATELINE,
              font=date_face, fill=RED)

    draw.line([(MARGIN, 138), (PAGE_W - MARGIN, 138)], fill=RULE, width=2)

    # ---- Lead story (full width) ----
    lead_top = 152
    lead_img_h = 180
    place_photo(page, STORIES[0][3], MARGIN, lead_top, CONTENT_W, lead_img_h)
    lead_bottom = draw_story(draw, MARGIN, lead_top, CONTENT_W, STORIES[0],
                             lead_img_h, lead_kicker_face, lead_head_face,
                             lead_body_face)

    draw.line([(MARGIN, lead_bottom + 8), (PAGE_W - MARGIN, lead_bottom + 8)],
              fill=RULE, width=1)

    # ---- Grid: remaining four stories, two columns ----
    # Row two starts below the tallest story of row one, so nothing
    # can run off the bottom of the page.
    col_w = (CONTENT_W - GUTTER) // 2
    row_y = lead_bottom + 22
    for row in range(2):
        row_bottom = row_y
        for col in range(2):
            story = STORIES[1 + row * 2 + col]
            x = MARGIN + col * (col_w + GUTTER)
            place_photo(page, story[3], x, row_y, col_w, 140)
            bottom = draw_story(draw, x, row_y, col_w, story, 140,
                                grid_kicker_face, grid_head_face,
                                grid_body_face)
            row_bottom = max(row_bottom, bottom)
        row_y = row_bottom + 14

    # ---- Footer ----
    foot_w = draw.textlength(FOOTER, font=footer_face)
    draw.line([(MARGIN, 992), (PAGE_W - MARGIN, 992)], fill=RULE, width=1)
    draw.text(((PAGE_W - foot_w) / 2, 999), FOOTER,
              font=footer_face, fill=GREY)

    page.save(OUT_PATH, optimize=True)
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    build_page()
