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


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def render_logo(height_px):
    """Render official logo from SVG viewBox 0 0 330 100 at given height."""
    S = 8  # supersample within logo render
    W, H = 330 * S, 100 * S
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def circle(cx, cy, r, fill, target=None):
        dr = ImageDraw.Draw(target or img)
        dr.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=fill + (255,))

    # circle 1: purple
    circle(42, 46, 26, PURPLE)
    # circle 2: orange
    circle(62, 58, 22, ORANGE)
    # circle 3: peach, clipped by circle 1
    peach = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    circle(62, 58, 22, PEACH, target=peach)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([(42 - 26) * S, (46 - 26) * S, (42 + 26) * S, (46 + 26) * S], fill=255)
    img.paste(peach, (0, 0), Image.composite(peach, Image.new("RGBA", (W, H), (0, 0, 0, 0)), mask))

    # wordmark: "Doppio", Outfit 700, size 50, baseline y=68, x=100; 2nd 'p' orange
    f = font("Outfit-Bold.ttf", 50 * S)
    d = ImageDraw.Draw(img)
    x = 100 * S
    y = 68 * S
    for seg, col in [("Dop", PURPLE), ("p", ORANGE), ("io", PURPLE)]:
        d.text((x, y), seg, font=f, fill=col + (255,), anchor="ls")
        x += d.textlength(seg, font=f)
    img = img.resize((int(330 * height_px / 100), height_px), Image.LANCZOS)
    return img


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    SS = 2  # supersample whole poster
    W, H = 1600 * SS, 900 * SS
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img, "RGBA")

    def sc(v):
        return int(v * SS)

    # decorative soft circles top-right / bottom-left (brand colours, subtle)
    d.ellipse([sc(1330), sc(-190), sc(1790), sc(270)], fill=PEACH + (70,))
    d.ellipse([sc(1420), sc(-120), sc(1700), sc(160)], fill=ORANGE + (45,))
    d.ellipse([sc(-170), sc(700), sc(130), sc(1000)], fill=PEACH + (55,))

    # logo top-left
    logo = render_logo(sc(96))
    img.paste(logo, (sc(84), sc(58)), logo)

    # eyebrow
    d.text((sc(88), sc(218)), "AI NOTE TAKER  •  MEETINGS, CLASSES & CALLS",
           font=font("Outfit-SemiBold.ttf", sc(25)), fill=ORANGE)

    # headline
    hf = font("Outfit-ExtraBold.ttf", sc(96))
    d.text((sc(84), sc(262)), "Every meeting,", font=hf, fill=PURPLE)
    d.text((sc(84), sc(376)), "perfectly noted.", font=hf, fill=ORANGE)

    # subline
    sf = font("Outfit-Regular.ttf", sc(31))
    sub = ("Doppio transcribes and summarises in 60+ languages — even when people "
           "switch languages mid-sentence, like Bangla + English. No bot joins, "
           "and your audio is never stored.")
    y = sc(512)
    for line in wrap(d, sub, sf, sc(1420)):
        d.text((sc(88), y), line, font=sf, fill=INK_SOFT)
        y += sc(44)

    # feature chips (2 rows x 3)
    chips = [
        "No bot joins your meeting",
        "Audio is never stored",
        "Summary + action items, right after",
        "Speaker labels",
        "Ask Doppio — timestamped answers",
        "Free: 2 hours/month, no card",
    ]
    cf = font("Outfit-Medium.ttf", sc(25))
    positions = [(88, 668), (560, 668), (1010, 668), (88, 736), (560, 736), (1010, 736)]
    # variable widths: measure each chip
    xy = []
    col_x = [88, 520, 1042]
    for i, chip in enumerate(chips):
        row, col = divmod(i, 3)
        xy.append((col_x[col], 664 + row * 66))
    for (cx, cy), chip in zip(xy, chips):
        tw = d.textlength(chip, font=cf)
        w = tw + sc(58)
        d.rounded_rectangle([sc(cx), sc(cy), sc(cx) + w, sc(cy + 50)],
                            radius=sc(25), fill=WHITE, outline=(0xDD, 0xD3, 0xE4, 255), width=sc(2))
        d.ellipse([sc(cx + 18), sc(cy + 19), sc(cx + 30), sc(cy + 31)], fill=ORANGE)
        d.text((sc(cx + 42), sc(cy + 10)), chip, font=cf, fill=PURPLE)

    # CTA bar
    d.rounded_rectangle([sc(84), sc(806), sc(1080), sc(872)], radius=sc(33), fill=PURPLE)
    d.text((sc(118), sc(822)), "Try Doppio free  →  heydoppio.com",
           font=font("Outfit-Bold.ttf", sc(30)), fill=WHITE)
    d.text((sc(1112), sc(824)), "MCP for Claude, ChatGPT & Gemini on Pro and up",
           font=font("Outfit-Regular.ttf", sc(21)), fill=INK_SOFT)

    img = img.resize((1600, 900), Image.LANCZOS)
    out = os.path.join(HERE, "poster.png")
    img.save(out)
    print("saved", out, img.size)


if __name__ == "__main__":
    main()
