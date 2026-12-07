#!/usr/bin/env python3
"""Generate the OG image for Verb Conjugator.

Icons (favicon.ico/.svg, favicon-16/32/48.png, apple-touch-icon.png,
icon-192/512.png) are rendered from the hand-drawn mark in /logo.svg
(also /favicon.svg) with the fleet logo-programme renderer:
  python3 ~/workspace/product-hunt-launch/logo-programme/render_icons.py logo.svg .
This script only rebuilds assets/og.png from icon-512.png.
Hard colour #006064."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLOUR = (0, 96, 100)  # #006064
WHITE = (255, 255, 255)


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


# OG image 1200x630: colour field, new mark + name + tagline
og = Image.new("RGB", (1200, 630), COLOUR)
mark = Image.open(os.path.join(ROOT, "icon-512.png")).convert("RGBA")
mark = mark.resize((380, 380), Image.LANCZOS)
og.paste(mark, (70, 125), mark)
d = ImageDraw.Draw(og)


def fit(text, max_w, size):
    while size > 10 and d.textlength(text, font=font(size)) > max_w:
        size -= 2
    return font(size)


d.text((495, 215), "Verb Conjugator", font=fit("Verb Conjugator", 665, 84), fill=WHITE)
d.text((499, 330), "Spanish · French · Portuguese",
       font=fit("Spanish · French · Portuguese", 661, 48), fill=WHITE)
d.text((499, 405), "Every tense. One page. No sign-up.",
       font=fit("Every tense. One page. No sign-up.", 661, 44), fill=WHITE)
os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
og.save(os.path.join(ROOT, "assets", "og.png"))
print("wrote assets/og.png", og.size)
