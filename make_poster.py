#!/usr/bin/env python3
"""Doppio poster for the make.fun Doppio poster bounty (final entry version).
Renders the official Doppio logo faithfully from the brief's SVG geometry
(circles + clip + Outfit 700 text, second 'p' in #F0664A) with PIL.
Facts used are only those allowed in the brief.
The final poster.png shipped in this repository was rendered by running this
script in a session that started after the bounty opened.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")

PURPLE = (0x3B, 0x2C, 0x56)
ORANGE = (0xF0, 0x66, 0x4A)
PEACH = (0xF4, 0xA4, 0x7E)
CREAM = (0xF3, 0xEE, 0xE9)
WHITE = (0xFF, 0xFF, 0xFF)
INK_SOFT = (0x5A, 0x4E, 0x74)  # soft purple-grey for body text


def load_font(name, size):
    """Load one of the bundled Outfit faces at the given pixel size."""
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def render_logo(height_px):
    """Render the official logo from the brief's SVG (viewBox 0 0 330 100).

    The mark is three overlapping discs: purple at (42, 46) r=26, orange at
    (62, 58) r=22, and peach on the same centre as the orange, clipped to the
    purple disc. The wordmark follows in Outfit 700 with the second 'p' orange.
    Everything is drawn supersampled and shrunk with LANCZOS at the end.
    """
    S = 8  # supersample factor inside the logo render
    W, H = 330 * S, 100 * S
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def disc(cx, cy, r, colour, target=None):
        canvas = ImageDraw.Draw(target if target is not None else img)
        box = [(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S]
        canvas.ellipse(box, fill=colour + (255,))

    disc(42, 46, 26, PURPLE)   # back disc
    disc(62, 58, 22, ORANGE)   # front disc
    # peach disc, same centre as the orange one, clipped by the purple disc
    peach_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    disc(62, 58, 22, PEACH, target=peach_layer)
    clip = Image.new("L", (W, H), 0)
    ImageDraw.Draw(clip).ellipse(
        [(42 - 26) * S, (46 - 26) * S, (42 + 26) * S, (46 + 26) * S], fill=255)
    blank = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    img.paste(peach_layer, (0, 0), Image.composite(peach_layer, blank, clip))

    # wordmark: "Doppio" in Outfit 700 at size 50, baseline y=68 starting at
    # x=100, drawn in three runs so the second 'p' can be orange
    wordmark = load_font("Outfit-Bold.ttf", 50 * S)
    pen = ImageDraw.Draw(img)
    cursor_x = 100 * S
    baseline_y = 68 * S
    for run_text, run_colour in [("Dop", PURPLE), ("p", ORANGE), ("io", PURPLE)]:
        pen.text((cursor_x, baseline_y), run_text, font=wordmark,
                 fill=run_colour + (255,), anchor="ls")
        cursor_x += pen.textlength(run_text, font=wordmark)
    target_w = int(330 * height_px / 100)
    return img.resize((target_w, height_px), Image.LANCZOS)


def wrap_text(draw, text, fnt, max_w):
    """Greedy word wrap: split text into lines no wider than max_w."""
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def main():
    SS = 2  # supersample whole poster
    W, H = 1600 * SS, 900 * SS
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img, "RGBA")

    def sc(v):
        return int(v * SS)

    # decorative soft circles in the corners (brand colours, low alpha)
    corner_discs = [
        ((1330, -190, 1790, 270), PEACH + (70,)),
        ((1420, -120, 1700, 160), ORANGE + (45,)),
        ((-170, 700, 130, 1000), PEACH + (55,)),
    ]
    for (x0, y0, x1, y1), colour in corner_discs:
        d.ellipse([sc(x0), sc(y0), sc(x1), sc(y1)], fill=colour)

    # logo, top-left
    logo = render_logo(sc(96))
    img.paste(logo, (sc(84), sc(58)), logo)

    # eyebrow line above the headline
    d.text((sc(88), sc(218)), "AI NOTE TAKER  •  MEETINGS, CLASSES & CALLS",
           font=load_font("Outfit-SemiBold.ttf", sc(25)), fill=ORANGE)

    # headline, two lines: purple, then orange
    headline_font = load_font("Outfit-ExtraBold.ttf", sc(96))
    d.text((sc(84), sc(262)), "Every meeting,", font=headline_font, fill=PURPLE)
    d.text((sc(84), sc(376)), "perfectly noted.", font=headline_font, fill=ORANGE)

    # subline paragraph, wrapped to the text column (facts from the brief only)
    sub_font = load_font("Outfit-Regular.ttf", sc(31))
    sub = ("Doppio transcribes and summarises in 60+ languages — even when people "
           "switch languages mid-sentence, like Bangla + English. No bot joins, "
           "and your audio is never stored.")
    line_y = sc(512)
    for line in wrap_text(d, sub, sub_font, sc(1420)):
        d.text((sc(88), line_y), line, font=sub_font, fill=INK_SOFT)
        line_y += sc(44)

    # feature chips (2 rows x 3)
    chips = [
        "No bot joins your meeting",
        "Audio is never stored",
        "Summary + action items, right after",
        "Speaker labels",
        "Ask Doppio — timestamped answers",
        "Free: 2 hours/month, no card",
    ]
    chip_font = load_font("Outfit-Medium.ttf", sc(25))
    chip_outline = (0xDD, 0xD3, 0xE4, 255)
    column_x = [88, 520, 1042]  # left edge of each of the three chip columns
    for index, chip in enumerate(chips):
        row, col = divmod(index, 3)
        cx, cy = column_x[col], 664 + row * 66
        # each chip is only as wide as its text plus padding
        chip_w = d.textlength(chip, font=chip_font) + sc(58)
        d.rounded_rectangle([sc(cx), sc(cy), sc(cx) + chip_w, sc(cy + 50)],
                            radius=sc(25), fill=WHITE, outline=chip_outline, width=sc(2))
        d.ellipse([sc(cx + 18), sc(cy + 19), sc(cx + 30), sc(cy + 31)], fill=ORANGE)
        d.text((sc(cx + 42), sc(cy + 10)), chip, font=chip_font, fill=PURPLE)

    # CTA bar along the bottom, with the Pro-only MCP note beside it
    d.rounded_rectangle([sc(84), sc(806), sc(1080), sc(872)], radius=sc(33), fill=PURPLE)
    d.text((sc(118), sc(822)), "Try Doppio free  →  heydoppio.com",
           font=load_font("Outfit-Bold.ttf", sc(30)), fill=WHITE)
    d.text((sc(1112), sc(824)), "MCP for Claude, ChatGPT & Gemini on Pro and up",
           font=load_font("Outfit-Regular.ttf", sc(21)), fill=INK_SOFT)

    img = img.resize((1600, 900), Image.LANCZOS)
    out = os.path.join(HERE, "poster.png")
    img.save(out)
    print("saved", out, img.size)


if __name__ == "__main__":
    main()
